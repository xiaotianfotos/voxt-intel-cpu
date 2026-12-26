"""Protect a random per-user local token with Windows DPAPI (current user)."""

import ctypes as C
from ctypes import wintypes as W
import os
from pathlib import Path
import re
import secrets
import sys
import tempfile


class Blob(C.Structure):
    _fields_ = [("size", W.DWORD), ("data", C.c_void_p)]


def dpapi(raw: bytes, *, protect: bool) -> bytes:
    if sys.platform != "win32":
        raise RuntimeError("Windows x64 is required.")
    api = C.WinDLL("crypt32.dll", use_last_error=True)
    mem = C.WinDLL("kernel32.dll", use_last_error=True)
    fn = api.CryptProtectData if protect else api.CryptUnprotectData
    fn.argtypes = [
        C.POINTER(Blob),
        C.c_void_p,
        C.c_void_p,
        C.c_void_p,
        C.c_void_p,
        W.DWORD,
        C.POINTER(Blob),
    ]
    fn.restype = W.BOOL
    mem.LocalFree.argtypes = [C.c_void_p]
    mem.LocalFree.restype = C.c_void_p
    buf = C.create_string_buffer(raw)
    src = Blob(len(raw), C.cast(buf, C.c_void_p))
    dst = Blob()
    # CRYPTPROTECT_UI_FORBIDDEN only. Never use machine scope.
    if not fn(C.byref(src), None, None, None, None, 1, C.byref(dst)):
        raise C.WinError(C.get_last_error())
    try:
        return C.string_at(dst.data, dst.size)
    finally:
        if dst.data:
            C.memset(dst.data, 0, dst.size)
            mem.LocalFree(dst.data)


def key_path() -> Path:
    default = Path(os.environ["LOCALAPPDATA"]) / "VoxtCPUBridge"
    return Path(os.environ.get("VOXT_STATE_DIR") or default) / "local-key.dpapi"


def load_key(*, create=False, rotate=False) -> str:
    path = key_path()
    if rotate or (create and not path.exists()):
        path.parent.mkdir(parents=True, exist_ok=True)
        new = secrets.token_urlsafe(32).encode("ascii")
        protected = dpapi(new, protect=True)
        if dpapi(protected, protect=False) != new:
            raise RuntimeError("Could not verify Windows protected storage.")
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
            tmp = Path(out.name)
            out.write(protected)
        try:
            if rotate:
                os.replace(tmp, path)
            else:
                try:
                    tmp.rename(path)  # Windows rename fails if the destination exists.
                except FileExistsError:
                    pass
        finally:
            tmp.unlink(missing_ok=True)
    if not path.is_file():
        raise SystemExit("Run Config.cmd once in this Windows account before starting.")
    try:
        raw = dpapi(path.read_bytes(), protect=False)
        if not re.fullmatch(rb"[A-Za-z0-9_-]{43}", raw):
            raise ValueError()
    except (OSError, ValueError) as e:
        raise SystemExit(
            "Key unavailable for this user. Stop the service before rotating the key."
        ) from e
    return raw.decode("ascii")


if __name__ == "__main__":
    if sys.argv[1:] == ["--init"]:
        load_key(create=True)
        raise SystemExit(0)
    if sys.argv[1:] not in ([], ["--rotate"]):
        raise SystemExit("Usage: python local_key.py [--rotate]")
    print("Local use only. Do not share or record this window.")
    print("Aliyun Bailian ASR    qwen3-asr-flash-realtime")
    print("ws://127.0.0.1:16783/api-ws/v1/realtime")
    print("Local API key:", load_key(create=True, rotate="--rotate" in sys.argv))
