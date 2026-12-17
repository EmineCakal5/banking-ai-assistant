"""Fetch pinned data files only. The API itself never downloads models."""

import hashlib
import shutil
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / ".runtime" / "models"
MODELS = {
    "e5": ("Xenova/multilingual-e5-small", "761b726dd34fb83930e26aab4e9ac3899aa1fa78",
           "4d24e2bc01a447951524466ef533e52944bf48509e6552810bcee1a2711cb02c",
           "0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39"),
    "smol": ("HuggingFaceTB/SmolLM2-135M-Instruct", "12fd25f77366fa6b3b4b768ec3050bf629380bac",
             "a7c33f9ef85d06734cc9d1f943f7e2ba57c77e769df727f4d3e217d9f672b0cc",
             "f922b1797f0c88e71addc8393787831f2477a4bd")
}


def matches(path, digest):
    if not path.exists():
        return False
    with path.open("rb") as handle:
        if len(digest) == 40:
            blob = f"blob {path.stat().st_size}\0".encode() + handle.read()
            return hashlib.sha1(blob).hexdigest() == digest
        return hashlib.file_digest(handle, "sha256").hexdigest() == digest


def fetch(name):
    repo, rev, model, tokenizer = MODELS[name]
    folder = ROOT / name
    folder.mkdir(exist_ok=True, parents=True)
    for remote, digest in [("tokenizer.json", tokenizer), ("onnx/model_int8.onnx", model)]:
        path = folder / Path(remote).name
        if matches(path, digest):
            continue
        tmp = path.with_suffix(".part")
        url = f"https://huggingface.co/{repo}/resolve/{rev}/{remote}"
        with urllib.request.urlopen(url, timeout=120) as src, tmp.open("wb") as out:
            shutil.copyfileobj(src, out)
        if not matches(tmp, digest):
            raise ValueError(f"Digest mismatch for {name}/{remote}")
        tmp.replace(path)
        print(name, path.name, "verified", flush=True)


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(fetch, MODELS))
