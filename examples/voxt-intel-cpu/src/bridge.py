"""Voxt Windows beta -> local OpenVINO Qwen3-ASR. No microphone or keyboard access."""

import argparse
import base64
import json
import os
import secrets
from local_key import load_key
import threading
import time
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

os.environ.setdefault("OPENVINO_TELEMETRY_DISABLED", "1")
os.environ.setdefault("DO_NOT_TRACK", "1")

import numpy as np
import openvino as ov
import openvino_genai as gen
from websockets.exceptions import ConnectionClosed
from websockets.sync.server import serve

HOST, PORT = "127.0.0.1", 16783
PATH = "/api-ws/v1/realtime"
SELECTOR = "qwen3-asr-flash-realtime"
EVENT = "conversation.item.input_audio_transcription."


def make_session(pipe, chunk, language):
    conf = gen.ASRStreamingConfig()
    conf.chunk_size_sec = chunk
    generation = pipe.get_generation_config()
    generation.max_new_tokens = 64
    if language != "auto":
        generation.language = language
    return gen.ASRStreamingSession(pipe, streaming_config=conf, generation_config=generation)


def transcribe(ws, pipe, args):
    def emit(kind, **details):
        ws.send(json.dumps({"type": kind, **details}, ensure_ascii=False))

    event = json.loads(ws.recv(timeout=10))
    meta = event.get("session", {})
    if (
        event.get("type") != "session.update"
        or meta.get("sample_rate") != 16000
        or meta.get("input_audio_format") != "pcm"
    ):
        raise ValueError("Expected Voxt session.update with mono 16 kHz PCM16")
    session = None
    emit("session.updated")
    samples = passes = 0
    busy = 0.0
    worst = 0.0
    first = None
    started = time.perf_counter()
    while True:
        msg = json.loads(ws.recv(timeout=60))
        kind = msg.get("type")
        if kind == "input_audio_buffer.append":
            raw = base64.b64decode(msg["audio"], validate=True)
            if len(raw) % 2:
                raise ValueError("Incomplete PCM16 frame")
            if not raw:
                continue
            # The Voxt connection test sends exactly one second of digital
            # silence. A recognizer can hallucinate on all-zero input.
            signed = np.frombuffer(raw, dtype="<i2")
            if session is None:
                if not signed.any():
                    continue
                session = make_session(pipe, args.chunk, args.language)
            if samples + len(signed) > 16000 * 120:
                raise ValueError("Short dictation is limited to 120 seconds")
            pcm = signed.astype(np.float32) / 32768.0
            samples += len(pcm)
            session.push(pcm.tolist())
        elif kind == "session.finish":
            if not samples:
                emit("session.finished")
                return
            session.end()
        else:
            raise ValueError("Unexpected event")
        # Voxt uses one item_id for all revisions of the same hypothesis.
        while True:
            before = time.perf_counter()
            result = session.read()
            if result is None:
                break
            now = time.perf_counter()
            spent = now - before
            busy += spent
            worst = max(worst, spent)
            passes += 1
            if result.is_final:
                emit(EVENT + "completed", item_id="1", transcript=result.committed_text)
                emit("session.finished")
                print(
                    f"audio={samples/16000:.2f}s passes={passes} first_preview={first} "
                    f"decode_RTF={busy * 16000 / samples:.3f} max_pass={worst:.3f}s "
                    f"last_pass={spent:.3f}s",
                    flush=True,
                )
                return
            if first is None and (result.committed_text or result.partial_text):
                first = f"{now - started:.3f}s"
            emit(EVENT + "text", item_id="1", text=result.committed_text, stash=result.partial_text)
        if kind == "session.finish":
            raise RuntimeError("ASR did not return a final result")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("model", type=Path, help="Local directory of a split OpenVINO Qwen3-ASR model")
    cli.add_argument("--device", choices=("CPU", "NPU"), default="CPU")
    cli.add_argument("--chunk", type=float, choices=(1.0, 2.0, 3.0), default=1.0)
    cli.add_argument("--language", choices=("Chinese", "English", "auto"), default="Chinese")
    cli.add_argument(
        "--probe", type=Path, help="Test with 16 kHz mono PCM16 WAV over localhost before serving"
    )
    cli.add_argument(
        "--self-test", action="store_true", help="Offline handshake, authentication and digital silence"
    )
    args = cli.parse_args()
    if args.self_test and args.probe:
        cli.error("Choose either --self-test or --probe")
    token = secrets.token_urlsafe(32) if args.probe or args.self_test else load_key()
    core = ov.Core()
    print("OpenVINO", ov.__version__)
    # Only query the selected device. CPU mode never prepares an NPU graph.
    if not hasattr(gen, "ASRStreamingSession"):
        cli.error("OpenVINO GenAI build lacks ASRStreamingSession. See README.")
    for component in ("audio_encoder_model", "text_embeddings_model", "language_model"):
        if not (args.model / f"openvino_{component}.xml").is_file():
            cli.error(f"Missing split export component: {component}")
    try:
        device_name = core.get_property(args.device, "FULL_DEVICE_NAME")
    except RuntimeError as error:
        if args.device == "NPU":
            cli.error(
                f"Intel NPU unavailable. Check the device and driver, or select Start.cmd for CPU. {error}"
            )
        raise
    print("Requested device:", args.device, device_name, flush=True)
    start = time.perf_counter()
    if args.device == "CPU":
        pipe = gen.ASRPipeline(str(args.model.resolve()), "CPU")
        print("Mode: CPU | audio encoder + text embeddings + decoder", flush=True)
    else:
        from convert_sym import prepare

        destination = prepare(args.model)
        cache = Path(os.environ["VOXT_NPU_CACHE"])
        cache.mkdir(parents=True, exist_ok=True)
        print("Compiling the NPU decoder. First launch may take a minute.", flush=True)
        pipe = gen.ASRPipeline(
            str(destination.resolve()),
            "NPU",
            MAX_PROMPT_LEN=1024,
            MIN_RESPONSE_LEN=128,
            GENERATE_HINT="BEST_PERF",
            NPU_TURBO=True,
            PREFILL_HINT="DYNAMIC",
            NPUW_LLM_PREFILL_CHUNK_SIZE=64,
            CACHE_DIR=str(cache),
        )
        print("Mode: NPU | CPU audio encoder + text embeddings, Intel NPU decoder", flush=True)
    print(f"Pipeline load: {time.perf_counter()-start:.2f}s", flush=True)
    lock = threading.Lock()

    def handle(ws):
        url = urlsplit(ws.request.path)
        auth = ws.request.headers.get_all("Authorization")
        if (
            url.path != PATH
            or parse_qs(url.query).get("model") != [SELECTOR]
            or len(auth) != 1
            or not secrets.compare_digest(auth[0].encode(), ("Bearer " + token).encode())
        ):
            ws.close(1008, "Check local URL, model selector and local key")
            return
        if not lock.acquire(blocking=False):
            ws.close(1013, "One dictation at a time")
            return
        try:
            transcribe(ws, pipe, args)
        except ConnectionClosed:
            pass
        except Exception as exc:
            print("Session failed:", type(exc).__name__, flush=True)
            if ws.close_code is None:
                ws.send(
                    json.dumps(
                        {
                            "type": "error",
                            "error": {"code": "local_asr", "message": "Check local bridge console"},
                        }
                    )
                )
        finally:
            lock.release()

    with serve(handle, HOST, PORT, origins=[None], max_size=256 * 1024, compression=None) as server:
        if args.probe or args.self_test:
            from probe import replay
            from smoke import run

            listener = threading.Thread(target=server.serve_forever, daemon=True)
            listener.start()
            try:
                url = f"ws://{HOST}:{PORT}{PATH}?model={SELECTOR}"
                if args.self_test:
                    run(url, token, args.device)
                else:
                    replay(args.probe, url, token)
            finally:
                server.shutdown()
                listener.join(timeout=5)
            return
        print(f"Voxt / Aliyun Bailian ASR / {SELECTOR}\nws://{HOST}:{PORT}{PATH}", flush=True)
        print(
            "Ready. Key stays local. Run Config.cmd separately if needed. Stop with Ctrl+C.", flush=True
        )
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            server.shutdown()


if __name__ == "__main__":
    try:
        main()
    except OSError as exc:
        if getattr(exc, "winerror", 0) in (10048, 10013):
            raise SystemExit(
                "127.0.0.1:16783 unavailable. Check for another bridge. No cloud fallback."
            ) from exc
        raise
