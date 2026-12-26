"""Fetch six pinned wheels via resumable HTTPS and check SHA-256."""

import os, subprocess, sys, hashlib, re, shutil, json
from pathlib import Path
from urllib.parse import urlsplit

root = Path(os.getenv("AI_ROOT", "D:/AI"))
folder = root / "cache" / "voice-wheels"
folder.mkdir(parents=True, exist_ok=True)


def match(p, digest):
    if not p.is_file():
        return False
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest() == digest


for row in json.loads(Path(__file__).with_name("pinned.json").read_bytes()):
    url = row["url"]
    sha = row["sha256"]
    if not url.startswith(
        (
            "https://storage.openvinotoolkit.org/wheels/nightly/",
            "https://files.pythonhosted.org/packages/",
        )
    ):
        raise ValueError("Unexpected package URL")
    name = urlsplit(url).path.rsplit("/", 1)[-1]
    if not re.fullmatch(r"[A-Za-z0-9_.+-]+\.whl", name):
        raise ValueError("Unexpected filename")
    print("Dependency:", name, flush=True)
    target = folder / name
    tmp = target.with_suffix(".whl.part")
    if match(target, sha):
        print("Verified", name)
        continue
    if target.exists():
        raise RuntimeError("Unexpected file preserved: " + str(target))
    if shutil.disk_usage(folder).free < 2**30:
        raise RuntimeError("Insufficient free space")
    for i in range(8):
        if match(tmp, sha):
            break
        rc = subprocess.run(
            [
                "curl.exe",
                "-q",
                "-fsSL",
                "--proto",
                "=https",
                "--proto-redir",
                "=https",
                "--connect-timeout",
                "18",
                "--max-time",
                "210",
                "--speed-limit",
                "8192",
                "--speed-time",
                "35",
                "-C",
                "-",
                "-o",
                str(tmp),
                url,
            ]
        ).returncode
        if rc == 0:
            break
    if not match(tmp, sha):
        raise RuntimeError("Download interrupted or SHA-256 mismatch: " + name)
    tmp.rename(target)
    print("Verified", name)
