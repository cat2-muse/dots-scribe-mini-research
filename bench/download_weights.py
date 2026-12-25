#!/usr/bin/env python3
"""Parallel-range download of dots.scribe-mini BF16 weights (data only).

Target dir is OUTSIDE the repo (weights never enter git).
Verifies size + SHA-256 of model.safetensors against the HF-linked etag
published on the model card (519dff27...).
"""
import concurrent.futures as cf
import hashlib
import os
import subprocess
import sys

BASE = "https://huggingface.co/dots-studio/dots.scribe-mini/resolve/main"
OUT = os.path.expanduser("~/workspace/dots18-work/model")
SIZE = 4698521600
SHA256 = "519dff27b7201d603511f6ff4b0147b9ada6efac99f99fed66ba0f10db73cb82"
SMALL = ["config.json", "generation_config.json", "preprocessor_config.json",
         "tokenizer.json", "tokenizer_config.json", "chat_template.json",
         "vocab.json", "merges.txt"]
NCHUNK = 8


def curl(args):
    subprocess.run(["curl", "-sL", "--fail", "--retry", "5",
                    "--retry-delay", "5"] + args, check=True)


def chunk(i, lo, hi):
    part = os.path.join(OUT, f"model.safetensors.part{i}")
    want = hi - lo + 1
    for attempt in range(30):
        got = os.path.getsize(part) if os.path.exists(part) else 0
        if got == want:
            print(f"chunk {i} complete", flush=True)
            return part
        if got > want:
            os.remove(part)
            got = 0
        # resume: append the missing tail of this chunk's byte range
        mode = "ab" if got else "wb"
        with open(part, mode) as fh:
            p = subprocess.run(
                ["curl", "-sL", "--fail", "-r", f"{lo + got}-{hi}",
                 f"{BASE}/model.safetensors"], stdout=fh)
        print(f"chunk {i} attempt {attempt} rc={p.returncode} "
              f"have={os.path.getsize(part)/1e6:.0f}/{want/1e6:.0f}MB",
              flush=True)
    raise RuntimeError(f"chunk {i} incomplete after retries")


def main():
    os.makedirs(OUT, exist_ok=True)
    for f in SMALL:
        p = os.path.join(OUT, f)
        if not os.path.exists(p) or os.path.getsize(p) == 0:
            curl(["-o", p, f"{BASE}/{f}"])
            print("small", f, os.path.getsize(p), flush=True)
    final = os.path.join(OUT, "model.safetensors")
    if not (os.path.exists(final) and os.path.getsize(final) == SIZE):
        bounds = [(SIZE * i // NCHUNK, SIZE * (i + 1) // NCHUNK - 1)
                  for i in range(NCHUNK)]
        with cf.ThreadPoolExecutor(NCHUNK) as ex:
            parts = list(ex.map(lambda t: chunk(t[0], *t[1]),
                                enumerate(bounds)))
        with open(final + ".tmp", "wb") as out:
            for p in parts:
                with open(p, "rb") as fh:
                    while True:
                        b = fh.read(1 << 22)
                        if not b:
                            break
                        out.write(b)
        os.replace(final + ".tmp", final)
        for p in parts:
            os.remove(p)
    h = hashlib.sha256()
    with open(final, "rb") as fh:
        while True:
            b = fh.read(1 << 22)
            if not b:
                break
            h.update(b)
    print("size", os.path.getsize(final), "sha256", h.hexdigest())
    print("SHA_MATCH" if h.hexdigest() == SHA256 else "SHA_MISMATCH")
    return 0 if h.hexdigest() == SHA256 else 1


if __name__ == "__main__":
    sys.exit(main())
