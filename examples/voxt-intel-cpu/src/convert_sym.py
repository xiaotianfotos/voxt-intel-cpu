"""Local OpenVINO IR conversion for Qwen3-ASR 0.6B on Intel NPU 3720.
Read the split export, make an independent model directory, keep all inputs intact.
"""

import hashlib
import xml.etree.ElementTree as ET
import json
import os
from pathlib import Path
import shutil
import tempfile

os.environ.setdefault("OPENVINO_TELEMETRY_DISABLED", "1")
os.environ.setdefault("DO_NOT_TRACK", "1")
import numpy as np
import openvino as ov

LM = "openvino_language_model"


def sha(path):
    with open(path, "rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def convert_linear(matmul):
    # The tested export uses u8 per-output-channel weights with a zero point.
    cast = matmul.input_value(1).get_node()
    mul = cast.input_value(0).get_node()
    sub = mul.input_value(0).get_node()
    if (cast.get_type_name(), mul.get_type_name(), sub.get_type_name()) != (
        "Convert",
        "Multiply",
        "Subtract",
    ):
        raise ValueError("Different dequantization path at " + matmul.friendly_name)
    w = sub.input_value(0).get_node().input_value(0).get_node().data
    zero = sub.input_value(1).get_node().input_value(0).get_node().data
    scale = mul.input_value(1).get_node().data
    if w.ndim != 2 or w.dtype != np.uint8 or zero.shape != (len(w), 1) or scale.shape != zero.shape:
        raise ValueError("Unexpected weight layout at " + matmul.friendly_name)
    centered = w.astype(np.float32) - zero.astype(np.float32)
    peak = np.maximum(np.abs(centered).max(axis=1, keepdims=True), 1)
    q = np.clip(np.round(centered * (127 / peak)), -127, 127).astype(np.int8)
    factor = (scale * (peak / 127)).astype(np.float16)
    op = ov.opset13
    result = op.multiply(op.convert(op.constant(q), ov.Type.f16), op.constant(factor))
    result.set_friendly_name(mul.get_friendly_name())
    cast.input(0).replace_source_output(result.output(0))


def build(src, destination):
    src, destination = src.resolve(), destination.resolve()
    if destination == src or src in destination.parents or destination.exists():
        raise ValueError("Use a new output folder outside of the original model")
    expected = json.loads(Path(__file__).with_name("model-manifest.json").read_bytes())
    for entry in expected:
        target = (src / entry["Path"]).resolve()
        if src not in target.parents or not target.is_file() or sha(target) != entry["Sha256"]:
            raise ValueError("Unexpected source file " + entry["Path"])
    compiled = ov.Core().read_model(src / (LM + ".xml"))
    n = 0
    for node in compiled.get_ordered_ops():
        if node.get_type_name() == "MatMul" and "rotary_emb" not in node.friendly_name:
            convert_linear(node)
            n += 1
    if n != 197:
        raise ValueError(f"Expected 197 linear maps, got {n}")
    compiled.validate_nodes_and_infer_types()
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        staging = Path(tmp) / "export"
        staging.mkdir()
        for entry in expected:
            item = Path(entry["Path"])
            if item.name.startswith(LM + "."):
                continue
            (staging / item).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src / item, staging / item)
        ov.serialize(compiled, str(staging / (LM + ".xml")), str(staging / (LM + ".bin")))
        # Avoid keeping a file mapping open across the directory rename on Windows.
        tree = ET.parse(staging / (LM + ".xml"))
        count = sum(
            d.get("element_type") == "i8" and "," in d.get("shape", "")
            for d in tree.findall("./layers/layer[@type='Const']/data")
        )
        if count != 197:
            raise ValueError(f"Unexpected number of signed matrices {count}")
        meta = dict(
            source=src.name,
            openvino=ov.__version__,
            linear_layers=count,
            method="per-channel signed INT8 reconstructed from asymmetric INT8",
            language_model_sha256=sha(staging / (LM + ".bin")),
        )
        (staging / "npu-lab.json").write_text(json.dumps(meta, indent=2), encoding="utf8")
        staging.rename(destination)
    print(json.dumps(meta))


def prepare(source):
    """Generate an isolated NPU model only when this mode is explicitly requested."""
    source = source.resolve()
    output = source.parent / "Qwen3-ASR-0.6B-voxt-video-v1-int8-sym"
    if not output.exists():
        if shutil.disk_usage(source.parent).free < 2 * 2**30:
            raise OSError("Allow at least 2 GiB extra for the NPU weights and compilation cache.")
        print("Creating a separate NPU model from the original local INT8 weights...", flush=True)
        build(source, output)
    else:
        meta = json.loads((output / "npu-lab.json").read_bytes())
        if (
            meta.get("source") != source.name
            or meta.get("linear_layers") != 197
            or meta.get("language_model_sha256") != sha(output / (LM + ".bin"))
        ):
            raise ValueError(
                "Unexpected local NPU weights. Keep the existing directory and use a fresh data root."
            )
        print("Reusing the converted NPU weights.", flush=True)
    return output
