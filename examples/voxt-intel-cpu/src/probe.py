"""Replay an existing WAV at capture speed through the local protocol. No audio playback."""

import base64
import json
import threading
import time
import wave

from websockets.sync.client import connect


def replay(path, url, token):
    with wave.open(str(path), "rb") as audio:
        if (audio.getnchannels(), audio.getsampwidth(), audio.getframerate()) != (1, 2, 16000):
            raise ValueError("Probe expects mono 16 kHz PCM16 WAV")
        pcm = audio.readframes(audio.getnframes())
    if not pcm:
        raise ValueError("No audio")
    with connect(url, proxy=None, additional_headers={"Authorization": "Bearer " + token}) as ws:
        ws.send(
            json.dumps(
                {
                    "type": "session.update",
                    "session": {"input_audio_format": "pcm", "sample_rate": 16000},
                }
            )
        )
        assert json.loads(ws.recv(timeout=15))["type"] == "session.updated"
        started = time.perf_counter()
        stop = []

        def send_audio():
            for offset in range(0, len(pcm), 3200):
                buf = pcm[offset : offset + 3200]
                due = started + (offset + len(buf)) / 32000
                time.sleep(max(0, due - time.perf_counter()))
                ws.send(
                    json.dumps(
                        {
                            "type": "input_audio_buffer.append",
                            "audio": base64.b64encode(buf).decode("ascii"),
                        }
                    )
                )
            stop.append(time.perf_counter())
            ws.send('{"type":"session.finish"}')

        sender = threading.Thread(target=send_audio, daemon=True)
        sender.start()
        first = None
        final = ""
        while True:
            event = json.loads(ws.recv(timeout=120))
            now = time.perf_counter()
            kind = event["type"]
            if kind.endswith(".text"):
                preview = event["text"] + event["stash"]
                if preview and not stop and first is None:
                    first = round(now - started, 3)
                print(f"[probe {now-started:.3f}s] {preview}", flush=True)
            elif kind.endswith(".completed"):
                final = event["transcript"]
            elif kind == "session.finished":
                if not stop or not final:
                    raise RuntimeError("Probe did not receive a final transcript")
                print(f"[probe] first_preview_s={first} stop_to_final_ms={(now-stop[0])*1000:.0f}")
                print(f"[probe final] {final}", flush=True)
                break
            elif kind == "error":
                raise RuntimeError(event["error"])
        sender.join(1)
