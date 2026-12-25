#!/usr/bin/env python3
"""Serial speaker-only RTF bench for dots.scribe-mini via speech.cpp GGUF.

Route 18. Text accuracy is NOT scored: only speaker/start/end segments,
speaker count, wall time, RTF, peak RSS. Serial only, drop first rep,
median of the rest. Peak RSS from wait4 rusage (ru_maxrss, KiB on Linux)
because /usr/bin/time is absent in this sandbox.

Usage (after speech.cpp build is approved & done):
  python3 bench/run_speaker_rtf.py --bin /path/speech \
      --gguf ~/workspace/dots18-work/dots.scribe-mini-Q8_0.gguf \
      --quant Q8_0 --threads 1,2,4 --reps 3 [--cases 03,04] [--timeout 1800]
Writes results/18-runs-<quant>.jsonl (append) + raw stdout per run under
results/18-raw/. Re-running appends; summarise with bench/summarize_18.py.
"""
import argparse
import json
import os
import resource
import statistics
import subprocess
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GOLD = os.path.join(ROOT, "results", "18-gold.json")


def meminfo():
    d = {}
    for line in open("/proc/meminfo"):
        k, _, v = line.partition(":")
        if k in ("MemTotal", "MemAvailable", "SwapFree"):
            d[k + "_kB"] = int(v.split()[0])
    return d


def parse_segments(stdout):
    """Find the JSON object in stdout; return (segments, speaker_count, raw)."""
    i = stdout.find("{")
    while i >= 0:
        try:
            obj, _ = json.JSONDecoder().raw_decode(stdout[i:])
            break
        except json.JSONDecodeError:
            i = stdout.find("{", i + 1)
    else:
        return None, None, None
    segs = obj.get("segments") or obj.get("diarized_segments") or []
    out = []
    for s in segs:
        out.append({
            "speaker": s.get("speaker", s.get("speaker_id")),
            "start_s": s.get("start_s", s.get("start")),
            "end_s": s.get("end_s", s.get("end")),
            "text": s.get("text", ""),
        })
    return out, obj.get("speaker_count"), obj


def one_run(binpath, gguf, wav, threads, timeout):
    cmd = [binpath, "asr", gguf, "--device", "cpu", "--threads",
           str(threads), "--speakers", "--timestamps", "--format", "json",
           wav]
    env = dict(os.environ, SPEECH_NO_UPDATE_CHECK="1")
    before = meminfo()
    t0 = time.perf_counter()
    try:
        p = subprocess.run(cmd, capture_output=True, text=True,
                           timeout=timeout, env=env)
        rc, out, err = p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired as e:
        rc, out, err = "timeout", (e.stdout or b"").decode("utf-8", "replace") \
            if isinstance(e.stdout, bytes) else (e.stdout or ""), ""
    wall = time.perf_counter() - t0
    rss_kb = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    return {"cmd": cmd, "rc": rc, "wall_s": round(wall, 3),
            "peak_rss_mb_children_max": round(rss_kb / 1024, 1),
            "mem_before": before, "stdout": out, "stderr_tail": err[-4000:]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bin", required=True)
    ap.add_argument("--gguf", required=True)
    ap.add_argument("--quant", required=True)
    ap.add_argument("--threads", default="2")
    ap.add_argument("--reps", type=int, default=3,
                    help="total reps incl. dropped first")
    ap.add_argument("--cases", default="",
                    help="comma prefixes, default all")
    ap.add_argument("--timeout", type=int, default=1800)
    a = ap.parse_args()
    gguf = os.path.expanduser(a.gguf)
    cases = json.load(open(GOLD))["cases"]
    if a.cases:
        pref = tuple(a.cases.split(","))
        cases = [c for c in cases if c["case"].startswith(pref)]
    rawdir = os.path.join(ROOT, "results", "18-raw")
    os.makedirs(rawdir, exist_ok=True)
    outpath = os.path.join(ROOT, "results", f"18-runs-{a.quant}.jsonl")
    cpu = [l for l in open("/proc/cpuinfo") if "model name" in l][0]
    cpu = cpu.split(":", 1)[1].strip()
    with open(outpath, "a") as fh:
        for threads in [int(t) for t in a.threads.split(",")]:
            for c in cases:
                walls = []
                for rep in range(a.reps):
                    r = one_run(a.bin, gguf, c["wav"], threads, a.timeout)
                    segs, spk_count, _ = parse_segments(r.pop("stdout"))
                    raw = os.path.join(
                        rawdir, f"{a.quant}-t{threads}-{c['case']}-r{rep}.json")
                    with open(raw, "w") as rf:
                        json.dump({"segments": segs,
                                   "speaker_count": spk_count,
                                   "stderr_tail": r["stderr_tail"]}, rf,
                                  ensure_ascii=False, indent=1)
                    rec = {"quant": a.quant, "gguf": gguf,
                           "gguf_bytes": os.path.getsize(gguf),
                           "cpu": cpu, "threads": threads,
                           "case": c["case"], "rep": rep,
                           "audio_s": c["duration_s"],
                           "gold_speakers": c["n_speakers_gold"],
                           "pred_speaker_count": spk_count,
                           "pred_speakers": sorted(
                               {str(s["speaker"]) for s in segs})
                           if segs else None,
                           "segments": segs,
                           "output_chars": sum(len(s["text"]) for s in segs)
                           if segs else None,
                           "output_tokens": None,  # CLI json: fill if reported
                           **r}
                    rec["rtf"] = round(rec["wall_s"] / c["duration_s"], 4)
                    rec["x_realtime"] = round(c["duration_s"] / rec["wall_s"], 3)
                    fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    fh.flush()
                    walls.append(rec["wall_s"])
                    print(a.quant, f"t{threads}", c["case"], f"rep{rep}",
                          f"wall={rec['wall_s']}s rtf={rec['rtf']}",
                          f"rc={rec['rc']}",
                          f"spk={rec['pred_speakers']}", flush=True)
                kept = walls[1:] or walls
                print("  median(kept)", round(statistics.median(kept), 3),
                      "rtf", round(statistics.median(kept)
                                   / c["duration_s"], 4), flush=True)


if __name__ == "__main__":
    main()
