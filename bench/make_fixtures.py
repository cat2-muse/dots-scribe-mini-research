#!/usr/bin/env python3
"""Construct multi-speaker fixtures with exact gold timelines (route 18).

Sources (read-only borrow):
  zh      ~/workspace/tstt-bench/sensevoice/test_wavs/zh.wav   (Mandarin, 1 spk)
  en      ~/workspace/tstt-bench/sensevoice/test_wavs/en.wav   (English, 1 spk)
  clip30  ~/workspace/tstt-bench/clip30.wav                    (English TTS, 1 spk)
  L<id>   ~/workspace/tmp/ood/wav/<id>-..._noise0.wav          (LibriSpeech,
          distinct speaker per leading id, English; clean variant)

Method: decode to 16k mono float via ffmpeg; trim leading/trailing silence
(20ms frames, RMS < -45 dBFS) keeping 60ms pad; peak-normalize each source
segment to -3 dBFS so no speaker wins by level; place segments on a silent
canvas at exact sample offsets (overlap = sample-wise sum, then soft-clip
guard: if peak > 0.98 scale whole mix). Gold = placed interval of the
trimmed segment (internal pauses inside a source clip remain inside gold;
DER scoring should use a collar, e.g. 0.25s, and/or skip internal pauses).
Audio goes OUTSIDE the repo (~/workspace/dots18-work/audio); only the gold
JSON/RTTM land in results/.
"""
import json
import os
import subprocess
import sys

import numpy as np

SR = 16000
AUDIO_OUT = os.path.expanduser("~/workspace/dots18-work/audio")
RESULTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results")

SOURCES = {
    "zh": "~/workspace/tstt-bench/sensevoice/test_wavs/zh.wav",
    "en": "~/workspace/tstt-bench/sensevoice/test_wavs/en.wav",
    "clip30": "~/workspace/tstt-bench/clip30.wav",
    "L121": "~/workspace/tmp/ood/wav/121-127105-0000_noise0.wav",
    "L1221": "~/workspace/tmp/ood/wav/1221-135766-0014_noise0.wav",
    "L1320": "~/workspace/tmp/ood/wav/1320-122617-0005_noise0.wav",
    "L1580": "~/workspace/tmp/ood/wav/1580-141083-0033_noise0.wav",
    "L1089": "~/workspace/tmp/ood/wav/1089-134686-0004_noise0.wav",
    "L1995": "~/workspace/tmp/ood/wav/1995-1837-0010_noise0.wav",
    "L237": "~/workspace/tmp/ood/wav/237-134500-0029_noise0.wav",
}
_cache = {}


def load(name):
    if name in _cache:
        return _cache[name]
    path = os.path.expanduser(SOURCES[name])
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR),
         "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.float32).copy()
    # trim silence: 20ms frames, -45 dBFS RMS
    fr = SR // 50
    n = len(x) // fr
    rms = np.sqrt((x[:n * fr].reshape(n, fr) ** 2).mean(axis=1) + 1e-12)
    act = np.where(rms > 10 ** (-45 / 20))[0]
    pad = int(0.06 * SR)
    lo = max(0, act[0] * fr - pad)
    hi = min(len(x), (act[-1] + 1) * fr + pad)
    x = x[lo:hi]
    peak = np.abs(x).max()
    if peak > 0:
        x = x * (10 ** (-3 / 20) / peak)
    _cache[name] = x
    print(f"source {name}: trimmed {len(x)/SR:.2f}s (from {path})")
    return x


def seg(name, start_s, dur_s=None, offset_s=0.0):
    """(speaker_key, start_s, audio) ; dur/offset cut a sub-span of source."""
    x = load(name)
    a = int(offset_s * SR)
    b = len(x) if dur_s is None else min(len(x), a + int(dur_s * SR))
    return (name, start_s, x[a:b])


# Each case: list of placements; speaker label = source key (gold identity).
# Starts chosen from trimmed lengths at build time via explicit gaps below;
# we instead specify (source, gap_after_prev_end OR absolute start, dur, off)
# using helper `seq` for turn-taking and raw placements for overlap.
def seq(items, gap=0.4, t0=0.3):
    """items: [(source, dur_or_None, offset)] laid end-to-end with gap."""
    out, t = [], t0
    for name, dur, off in items:
        s = seg(name, t, dur, off)
        out.append(s)
        t += len(s[2]) / SR + gap
    return out


CASES = {}


def build_cases():
    # 1 single-speaker control (false speaker-count check)
    CASES["01_single_zh"] = seq([("zh", None, 0)])
    CASES["02_single_en"] = seq([("L121", 8.0, 0)])
    # 3 duo turn-taking, same language (en/en), 4 turns, A returns
    CASES["03_duo_turn_en"] = seq([
        ("L121", 4.0, 0), ("L1221", 4.0, 0), ("L121", 4.0, 4.2),
        ("L1221", None, 4.2)])
    # 4 duo overlap: B starts 2.0s before A ends, A resumes after B
    a = seg("L121", 0.3, 6.0, 0)
    b = seg("L1580", 0.3 + 6.0 - 2.0, 5.0, 0)
    c = seg("L121", 0.3 + 6.0 - 2.0 + 5.0 + 0.4, None, 6.2)
    CASES["04_duo_overlap"] = [a, b, c]
    # 5 four speakers turn-taking
    CASES["05_quad_turn"] = seq([
        ("L121", 4.0, 0), ("L1221", 4.0, 0), ("L1320", None, 0),
        ("L1580", 4.0, 0), ("L121", 3.0, 4.2)])
    # 6 short interjection: B cuts in 0.9s over A's tail, A continues
    a = seg("clip30", 0.3, 7.0, 0)
    b = seg("L237", 0.3 + 7.0 - 0.9, 0.9, 0)   # ~0.9s抢话, overlaps A tail
    c = seg("clip30", 0.3 + 7.0 + 0.3, 5.0, 7.2)
    CASES["06_interject_short"] = [a, b, c]
    # 7 long silence gaps (8s) between turns
    CASES["07_long_silence"] = seq([
        ("L121", 4.0, 0), ("L1221", 4.0, 0), ("L121", 3.0, 4.2)], gap=8.0)
    # 8 speaker count grows: 2 speakers first half, +2 new in second half
    CASES["08_count_grows"] = seq([
        ("L121", 4.0, 0), ("L1221", 4.0, 0), ("L121", 3.0, 4.2),
        ("L1320", None, 0), ("L1580", 4.0, 0), ("L1221", None, 4.2)])
    # 9 zh/en alternating speakers (label stability across languages)
    CASES["09_zh_en_alternate"] = seq([
        ("zh", None, 0), ("L121", 4.0, 0), ("zh", 3.0, 0),
        ("L121", 3.0, 4.2)])
    # 10 zh + en overlap
    a = seg("zh", 0.3, None, 0)
    b = seg("L1580", 0.3 + len(a[2]) / SR - 1.5, 4.0, 0)
    CASES["10_zh_en_overlap"] = [a, b]
    # 11 three-way overlap pile-up (stress): B overlaps A tail 1.5s,
    #    C overlaps B tail 1.5s
    a = seg("L121", 0.3, 5.0, 0)
    b = seg("L1221", 0.3 + 5.0 - 1.5, 4.0, 0)
    c = seg("L1320", 0.3 + 5.0 - 1.5 + 4.0 - 1.5, None, 0)
    CASES["11_triple_overlap"] = [a, b, c]


def render(name, placements):
    total = max(s + len(x) / SR for _, s, x in placements) + 0.3
    canvas = np.zeros(int(total * SR) + SR // 2, dtype=np.float32)
    gold = []
    for spk, start, x in placements:
        i = int(round(start * SR))
        canvas[i:i + len(x)] += x
        gold.append({"speaker": spk, "start_s": round(i / SR, 3),
                     "end_s": round((i + len(x)) / SR, 3)})
    peak = np.abs(canvas).max()
    scale = 1.0
    if peak > 0.98:
        scale = 0.98 / peak
        canvas *= scale
    dur = len(canvas) / SR
    # trim trailing pad to last gold end + 0.3s
    keep = int((max(g["end_s"] for g in gold) + 0.3) * SR)
    canvas = canvas[:keep]
    dur = len(canvas) / SR
    os.makedirs(AUDIO_OUT, exist_ok=True)
    wav = os.path.join(AUDIO_OUT, name + ".wav")
    pcm = (np.clip(canvas, -1, 1) * 32767).astype(np.int16)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar",
                    str(SR), "-ac", "1", "-i", "-", wav],
                   input=pcm.tobytes(), check=True)
    nspk = len({g["speaker"] for g in gold})
    overlap = 0.0
    ev = sorted([(g["start_s"], 1) for g in gold] +
                [(g["end_s"], -1) for g in gold])
    cur, prev = 0, None
    for t, d in ev:
        if prev is not None and cur >= 2:
            overlap += t - prev
        cur += d
        prev = t
    return {"case": name, "wav": wav, "duration_s": round(dur, 3),
            "n_speakers_gold": nspk, "overlap_s": round(overlap, 3),
            "mix_scale": round(float(scale), 4), "gold": gold}


def main():
    build_cases()
    os.makedirs(RESULTS, exist_ok=True)
    manifest = [render(n, p) for n, p in CASES.items()]
    with open(os.path.join(RESULTS, "18-gold.json"), "w") as f:
        json.dump({"sr": SR, "method": __doc__.strip().splitlines()[2],
                   "sources": SOURCES, "cases": manifest}, f,
                  ensure_ascii=False, indent=1)
    with open(os.path.join(RESULTS, "18-gold.rttm"), "w") as f:
        for c in manifest:
            for g in c["gold"]:
                f.write(f"SPEAKER {c['case']} 1 {g['start_s']:.3f} "
                        f"{g['end_s']-g['start_s']:.3f} <NA> <NA> "
                        f"{g['speaker']} <NA> <NA>\n")
    for c in manifest:
        print(c["case"], f"{c['duration_s']:.1f}s",
              f"spk={c['n_speakers_gold']}", f"overlap={c['overlap_s']}s",
              [(g["speaker"], g["start_s"], g["end_s"]) for g in c["gold"]])
    print("total audio s:", round(sum(c["duration_s"] for c in manifest), 1))


if __name__ == "__main__":
    sys.exit(main())
