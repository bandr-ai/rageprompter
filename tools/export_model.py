"""Export the model with its full-strength LoRA folded into the pinned VoxCPM2 base.

Run with the installed environment, passing a new output directory.
Keeps adapted matrices in float32 for Apple Silicon. No reference assets.
"""
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile

from huggingface_hub import snapshot_download
from safetensors.torch import load_file, save_file
import torch
from torch.nn.functional import linear

REV = "7936080b41163874f38610f46f438e2c0757f9fd"
SHA = "f817d0809f8219d9e0e2682268ca6460a404e6e4b91dbdca6fec7bd26a38e57e"


def export(out):
    if out.exists():
        raise FileExistsError(out)
    adapter = Path(__file__).resolve().parents[1] / "voice/adapter"
    config = json.loads((adapter / "lora_config.json").read_text())["lora_config"]
    path = adapter / "lora_weights.safetensors"
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected the step 1000 adapter")
    scale = config["alpha"] / config["r"]
    if scale != 1:
        raise ValueError("Unexpected adapter scale")
    base = Path(snapshot_download("openbmb/VoxCPM2", revision=REV, ignore_patterns=["*.md"]))
    weights = load_file(base / "model.safetensors")
    delta = load_file(path)
    names = sorted(k.removesuffix(".lora_A") for k in delta if k.endswith(".lora_A"))
    if len(names) != 192 or len(delta) != 384:
        raise ValueError("Incomplete adapter")
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        stage = Path(tmp)
        for name in names:
            key = name + ".weight"
            a, b = delta[name + ".lora_A"], delta[name + ".lora_B"]
            weights[key] = weights[key].float().addmm(b, a, alpha=scale)
        save_file(weights, stage / "model.safetensors")
        del weights
        for f in ("audiovae.pth", "config.json", "special_tokens_map.json",
                  "tokenization_voxcpm2.py", "tokenizer.json", "tokenizer_config.json"):
            shutil.copyfile(base / f, stage / f)
        original = load_file(base / "model.safetensors")
        merged = load_file(stage / "model.safetensors")
        rng = torch.Generator().manual_seed(1037)
        worst = 0.0
        for name in names:
            key = name + ".weight"
            x = torch.randn(8, original[key].shape[1], generator=rng)
            y = linear(x, original[key].float())
            y += linear(linear(x, delta[name + ".lora_A"]), delta[name + ".lora_B"]) * scale
            z = linear(x, merged[key])
            torch.testing.assert_close(y, z, atol=1e-4, rtol=1e-4)
            worst = max(worst, (y-z).abs().max().item())
        print(f"{len(names)} layers verified, maximum absolute error {worst:.7g}")
        stage.rename(out)


if __name__ == "__main__":
    export(Path(sys.argv[1]))
