"""Offline protocol checks. Does not read or record speech."""

import base64
import json
from websockets.sync.client import connect
from websockets.exceptions import ConnectionClosed


def run(url, token, device="CPU"):
    def dial(address, key):
        return connect(
            address,
            proxy=None,
            open_timeout=5,
            close_timeout=3,
            additional_headers={"Authorization": "Bearer " + key},
        )

    for bad, key in ((url, "intentional-wrong-key"), (url.split("?")[0] + "?model=wrong-model", token)):
        with dial(bad, key) as ws:
            try:
                ws.recv(timeout=5)
            except ConnectionClosed as ex:
                if ex.rcvd is None or ex.rcvd.code != 1008:
                    raise
            else:
                raise RuntimeError("Unexpectedly accepted invalid settings")
    for count in (0, 10):
        with dial(url, token) as ws:
            ws.send(
                json.dumps(
                    {
                        "type": "session.update",
                        "session": {"sample_rate": 16000, "input_audio_format": "pcm"},
                    }
                )
            )
            if json.loads(ws.recv(timeout=5))["type"] != "session.updated":
                raise RuntimeError("Missing handshake")
            for _ in range(count):
                ws.send(
                    json.dumps(
                        {
                            "type": "input_audio_buffer.append",
                            "audio": base64.b64encode(bytes(3200)).decode("ascii"),
                        }
                    )
                )
            ws.send('{"type":"session.finish"}')
            if json.loads(ws.recv(timeout=5))["type"] != "session.finished":
                raise RuntimeError("Digital silence produced text")
    print(
        f"PASS: {device} model loaded, bad key and model rejected, empty and digital silence produced no text."
    )
    print("Use an actual WAV or Voxt for a speech test.")
