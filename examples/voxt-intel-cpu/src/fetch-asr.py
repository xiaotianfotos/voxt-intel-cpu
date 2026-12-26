"""Download exactly one public OpenVINO snapshot or verify an existing copy."""

import argparse, hashlib, json, pathlib, re, subprocess, urllib.parse, os, shutil
from pathlib import Path

args = argparse.ArgumentParser()
args.add_argument("--root", type=Path, default=Path("D:/AI"))
args.add_argument(
    "--download", action="store_true", help="explicitly download missing files from ModelScope"
)
a = args.parse_args()
manifest = json.loads(Path(__file__).with_name("model-manifest.json").read_bytes())
repo = "OpenVINO/Qwen3-ASR-0.6B-int8-ov"
folder = a.root / "models" / repo
cache = a.root / "cache/modelscope/asr"


def matches(p, r):
    if not p.is_file() or p.stat().st_size != r["Size"]:
        return False
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest() == r["Sha256"]


missing = 0
for r in manifest:
    rel = r["Path"]
    assert re.fullmatch(r"[A-Za-z0-9_./-]+", rel) and not rel.startswith("/") and ".." not in rel
    assert re.fullmatch(r"[a-f0-9]{64}", r["Sha256"]) and re.fullmatch(r"[a-f0-9]{40}", r["Revision"])
    dst = folder / rel
    if matches(dst, r):
        continue
    if dst.exists():
        raise RuntimeError("Existing file differs. Preserved: " + str(dst))
    print("ModelScope:", rel, round(r["Size"] / 1048576, 2), "MiB", flush=True)
    if not a.download:
        print("Missing:", rel)
        missing += 1
        continue
    cache.mkdir(exist_ok=True, parents=True)
    if shutil.disk_usage(cache).free < r["Size"] + 2**30:
        raise RuntimeError("Insufficient free space")
    tmp = cache / (r["Sha256"] + ".part")
    if not matches(tmp, r):
        url = (
            "https://www.modelscope.cn/api/v1/models/"
            + repo
            + "/repo?Revision="
            + r["Revision"]
            + "&FilePath="
            + urllib.parse.quote(rel, safe="")
        )
        subprocess.run(
            [
                "curl.exe",
                "-q",
                "-fsSL",
                "--retry",
                "3",
                "--proto",
                "=https",
                "--proto-redir",
                "=https",
                "-C",
                "-",
                "-o",
                str(tmp),
                url,
            ],
            check=True,
        )
    if not matches(tmp, r):
        raise RuntimeError("SHA-256 mismatch: " + rel)
    dst.parent.mkdir(exist_ok=True, parents=True)
    tmp.rename(dst)
if missing:
    raise SystemExit("Use --download after confirming destination and free space")
print("Verified:", len(manifest), "files", folder)
