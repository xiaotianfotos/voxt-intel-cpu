"""Check actual oneDNN execution on a local WAV. Never print the transcript."""

import argparse
from collections import Counter
import os
from pathlib import Path
import subprocess
import sys
import wave


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("wav", type=Path, help="1-30 seconds, mono PCM16, 16000 Hz")
    opts = parser.parse_args()
    with wave.open(str(opts.wav), "rb") as f:
        if (f.getframerate(), f.getnchannels(), f.getsampwidth()) != (16000, 1, 2):
            raise SystemExit("Use 16 kHz mono PCM16 WAV.")
        if not 16000 <= f.getnframes() <= 480000:
            raise SystemExit("Use a WAV between 1 and 30 seconds long.")
        if not any(f.readframes(f.getnframes())):
            raise SystemExit("The WAV contains only digital silence. Try speech.")

    # Diagnostic mode is deliberately separate from normal dictation. It makes
    # inference slower and must never be used to benchmark response latency.
    env = dict(os.environ, ONEDNN_VERBOSE="1", DNNL_VERBOSE="1", PYTHONUTF8="1")
    command = [
        sys.executable,
        "-B",
        "-u",
        str(Path(__file__).with_name("bridge.py")),
        str(opts.model),
        "--device",
        "CPU",
        "--chunk",
        "1",
        "--language",
        "Chinese",
        "--probe",
        str(opts.wav.resolve()),
    ]
    totals = Counter()
    got_final = False
    device = ""
    with subprocess.Popen(
        command,
        env=env,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
    ) as proc:
        try:
            for line in proc.stdout:
                if line.startswith("Requested device: CPU "):
                    device = line.strip()
                    print(device, flush=True)
                elif line.startswith(("onednn_verbose,", "dnnl_verbose,")) and ",exec," in line:
                    fields = line.split(",exec,", 1)[1].split(",")
                    if len(fields) >= 2:
                        totals[fields[0], fields[1]] += 1
                elif line.startswith("[probe final] "):
                    got_final = bool(line.partition("] ")[2].strip())
        finally:
            if proc.poll() is None and not proc.stdout.closed:
                # On normal EOF the child is already exiting.
                try:
                    proc.wait(timeout=6)
                except subprocess.TimeoutExpired:
                    proc.terminate()
            code = proc.wait(timeout=8)
    for (kind, op), total in sorted(totals.items()):
        print(f"oneDNN {kind} {op}: {total}")
    if code or not got_final or not device:
        raise SystemExit(
            "INCONCLUSIVE: no complete speech result. Stop other bridges and check the WAV and model."
        )
    if any(kind != "cpu" for kind, _ in totals):
        raise SystemExit("INCONCLUSIVE: non-CPU operations found in the trace.")
    if not any(op in ("convolution", "matmul", "inner_product") for _, op in totals):
        raise SystemExit("INCONCLUSIVE: no oneDNN inference trace in this build.")
    print(f"PASS: non-empty dictation, {sum(totals.values())} oneDNN executions observed, all on CPU.")
    print("This counts oneDNN events, not all instructions or whole-system GPU utilization.")


if __name__ == "__main__":
    main()
