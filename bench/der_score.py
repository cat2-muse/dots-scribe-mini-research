#!/usr/bin/env python3
"""纯说话人 (diarization) 评分: DER / 归属正确率 / 人数 / 重叠双出 / 边界偏差.

不看文本: 输入段表里的 text 字段一律忽略.

输入格式 (gold 与 hyp 同):
  - JSON: [{"start":0.0,"end":2.5,"speaker":"A", ...}, ...]
          或 {"segments":[...]} ; 字段别名 start_time/begin, end_time/stop,
          speaker_id/spk/label 均可. 时间单位秒.
  - JSONL: 每行一个上述对象.
  - RTTM: 标准 SPEAKER 行.
  - CSV/TSV: 带表头, 含 start,end,speaker 三列 (别名同上).

用法:
  python3 der_score.py --gold gold.json --hyp hyp.json
  python3 der_score.py --gold gold.rttm --hyp hyp.csv --collar 0.25 \
      --out ../results/19-der-score.json --md ../results/19-der-score.md
  python3 der_score.py --selftest     # 玩具段表自检, 不是模型分数

DER 口径 (与 NIST/标准 DER 的关系):
  DER = (漏检 miss + 虚警 false_alarm + 混淆 confusion) / 参考说话人总时长.
  参考说话人总时长按人计: 两人重叠 1s 计 2s (标准口径).
  说话人标签先做全局最优一对一映射 (<=8 人全排列精确求解, >8 人贪心),
  映射目标是最小化混淆时长, 等价于最大化正确归属时长.
  与标准工具 (md-eval / pyannote.metrics) 的差异:
    1) 10ms 帧离散化 (标准工具多为连续时间或同量级离散), 误差 <1 帧/边界.
    2) collar: 参考段边界两侧各 collar 秒不计分 (默认同时报 0 与 0.25 两档);
       实现为逐帧排除, 与 md-eval 的 collar 语义一致到帧精度.
    3) 无 UEM 时计分区间 = [0, max(参考,假设 末端)]; 给 --uem 时只算 UEM 内.
    4) 不做参考段合并/短段过滤; gold 里写什么算什么.
"""
import argparse, csv, itertools, json, statistics, sys
from collections import defaultdict

FRAME = 0.01  # 10ms

ALIASES = {
    "start": ("start", "start_s", "start_time", "begin", "onset", "start_sec"),
    "end": ("end", "end_s", "end_time", "stop", "offset", "end_sec"),
    "speaker": ("speaker", "speaker_id", "spk", "label", "speaker_label"),
}

def _pick(d, key):
    for a in ALIASES[key]:
        if a in d and d[a] not in (None, ""):
            return d[a]
    raise ValueError(f"段缺字段 {key}: {d!r}")

def load_segments(path):
    text = open(path, encoding="utf-8").read().strip()
    segs = []
    if not text:
        return segs
    first = text.splitlines()[0]
    if first.startswith("SPEAKER") or "\t" in first and first.split("\t")[0] == "SPEAKER":
        for line in text.splitlines():
            p = line.split()
            if len(p) >= 8 and p[0] == "SPEAKER":
                start, dur = float(p[3]), float(p[4])
                segs.append({"start": start, "end": start + dur, "speaker": p[7]})
    elif text[0] in "[{":
        try:
            data = json.loads(text)
            rows = data["segments"] if isinstance(data, dict) else data
        except json.JSONDecodeError:  # JSONL
            rows = [json.loads(l) for l in text.splitlines() if l.strip()]
        for r in rows:
            segs.append({"start": float(_pick(r, "start")),
                         "end": float(_pick(r, "end")),
                         "speaker": str(_pick(r, "speaker"))})
    else:  # CSV/TSV
        delim = "\t" if "\t" in first else ","
        for r in csv.DictReader(text.splitlines(), delimiter=delim):
            segs.append({"start": float(_pick(r, "start")),
                         "end": float(_pick(r, "end")),
                         "speaker": str(_pick(r, "speaker"))})
    segs = [s for s in segs if s["end"] > s["start"]]
    return sorted(segs, key=lambda s: (s["start"], s["end"], s["speaker"]))

def frames(segs, t_end):
    """每帧的说话人集合. 返回 list[frozenset]."""
    n = max(1, int(round(t_end / FRAME)))
    out = [set() for _ in range(n)]
    for s in segs:
        a = max(0, int(round(s["start"] / FRAME)))
        b = min(n, int(round(s["end"] / FRAME)))
        for i in range(a, b):
            out[i].add(s["speaker"])
    return out

def optimal_mapping(ref_fr, hyp_fr, scored):
    """hyp 标签 -> ref 标签, 最大化正确归属帧数 (一人一映射)."""
    refs = sorted({s for f in ref_fr for s in f})
    hyps = sorted({s for f in hyp_fr for s in f})
    gain = defaultdict(int)  # (hyp, ref) -> 同帧共现帧数
    for i in scored:
        for h in hyp_fr[i]:
            for r in ref_fr[i]:
                gain[(h, r)] += 1
    if len(hyps) <= 8 and len(refs) <= 8:
        best, best_map = -1, {}
        # 给每个 hyp 分配一个 ref 或 None, ref 不重复
        choices = refs + [None] * max(0, len(hyps) - len(refs))
        for perm in set(itertools.permutations(choices, len(hyps))):
            val = sum(gain[(h, r)] for h, r in zip(hyps, perm) if r)
            if val > best:
                best, best_map = val, {h: r for h, r in zip(hyps, perm) if r}
        return best_map
    best_map, used = {}, set()  # >8 人贪心兜底, 报告里会标注
    for (h, r), v in sorted(gain.items(), key=lambda kv: -kv[1]):
        if h not in best_map and r not in used:
            best_map[h], used = r, used | {r}
    return best_map

def score(ref, hyp, collar=0.0, uem=None):
    t_end = max([s["end"] for s in ref + hyp] or [0.0])
    ref_fr, hyp_fr = frames(ref, t_end), frames(hyp, t_end)
    n = len(ref_fr)
    scored = set(range(n))
    if uem:  # [(a,b),...]
        scored = {i for i in scored
                  if any(a <= i * FRAME < b for a, b in uem)}
    if collar > 0:
        c = int(round(collar / FRAME))
        for s in ref:
            for t in (s["start"], s["end"]):
                k = int(round(t / FRAME))
                scored -= set(range(max(0, k - c), min(n, k + c)))
    mapping = optimal_mapping(ref_fr, hyp_fr, scored)
    miss = fa = conf = correct = ref_total = 0
    ref_speech = hyp_speech = both_speech = 0
    ref_ov = hyp_ov = ov_both = 0
    for i in scored:
        R, H = ref_fr[i], {mapping.get(h, "\0" + h) for h in hyp_fr[i]}
        n_correct = len(R & H)
        correct += n_correct
        ref_total += len(R)
        miss += max(0, len(R) - len(H))
        fa += max(0, len(H) - len(R))
        conf += min(len(R), len(H)) - n_correct
        ref_speech += bool(R); hyp_speech += bool(H)
        both_speech += bool(R and H)
        ref_ov += len(R) >= 2; hyp_ov += len(H) >= 2
        ov_both += len(R) >= 2 and len(H) >= 2
    f = FRAME
    der = (miss + fa + conf) / ref_total if ref_total else None
    # 重叠段逐段双出: 参考重叠区间内假设是否也 >=2 人
    ov_segs = overlap_intervals(ref)
    ov_detail = []
    for a, b in ov_segs:
        idx = range(int(round(a / f)), int(round(b / f)))
        dbl = sum(1 for i in idx if i < n and len(hyp_fr[i]) >= 2)
        ov_detail.append({"start": round(a, 3), "end": round(b, 3),
                          "hyp_double_frac": round(dbl / max(1, len(idx)), 3),
                          "double_out": dbl > 0})
    return {
        "collar_sec": collar,
        "der": None if der is None else round(der, 4),
        "der_components_sec": {"miss": round(miss * f, 3),
                               "false_alarm": round(fa * f, 3),
                               "confusion": round(conf * f, 3),
                               "ref_speaker_time": round(ref_total * f, 3)},
        "der_components_frac_of_ref": {
            k: (round(v / ref_total, 4) if ref_total else None)
            for k, v in (("miss", miss), ("false_alarm", fa), ("confusion", conf))},
        # 归属正确率: 正确归属说话人时长 / 参考说话人总时长 (=1-miss-conf 占比)
        "attribution_acc_of_ref_time":
            round(correct / ref_total, 4) if ref_total else None,
        # 条件归属正确率: 参考与假设都有语音的帧里, 说话人对的比例 (按人计)
        "attribution_acc_when_both_speech":
            round(correct / sum(min(len(ref_fr[i]), len(hyp_fr[i]))
                                for i in scored), 4)
            if any(ref_fr[i] and hyp_fr[i] for i in scored) else None,
        "speech_time_sec": {"ref": round(ref_speech * f, 3),
                            "hyp": round(hyp_speech * f, 3)},
        "speaker_count": {"ref": len({s["speaker"] for s in ref}),
                          "hyp": len({s["speaker"] for s in hyp}),
                          "exact_match": len({s["speaker"] for s in ref})
                                         == len({s["speaker"] for s in hyp})},
        "label_mapping_hyp_to_ref": mapping,
        "overlap": {
            "ref_overlap_sec": round(ref_ov * f, 3),
            "hyp_overlap_sec": round(hyp_ov * f, 3),
            "overlap_recall": round(ov_both / ref_ov, 4) if ref_ov else None,
            "overlap_precision": round(ov_both / hyp_ov, 4) if hyp_ov else None,
            "ref_overlap_segments": ov_detail,
            "all_overlap_segments_double_out":
                all(d["double_out"] for d in ov_detail) if ov_detail else None,
            # SOR-like: >=0.6s 的参考重叠段中, 假设双出覆盖>=50% 的段占比.
            # 定义据本仓 07/17 号对官方 SOR@0.6s 的转述, 未独立核官方原文,
            # 故只称 SOR-like, 不冒充官方 SOR.
            "sor_like_0.6s": (
                round(sum(1 for d in ov_detail
                          if d["end"] - d["start"] >= 0.6
                          and d["hyp_double_frac"] >= 0.5)
                      / sum(1 for d in ov_detail
                            if d["end"] - d["start"] >= 0.6), 4)
                if any(d["end"] - d["start"] >= 0.6 for d in ov_detail)
                else None)},
        "boundary": boundary_stats(ref, hyp, mapping),
    }

def overlap_intervals(segs):
    pts = sorted({s["start"] for s in segs} | {s["end"] for s in segs})
    out = []
    for a, b in zip(pts, pts[1:]):
        if sum(1 for s in segs if s["start"] <= a < s["end"]) >= 2:
            if out and abs(out[-1][1] - a) < 1e-9:
                out[-1] = (out[-1][0], b)
            else:
                out.append((a, b))
    return out

def boundary_stats(ref, hyp, mapping, window=2.0):
    """参考每段起/止, 在映射后同说话人的假设边界里找最近者 (<=window 秒)."""
    inv = {v: k for k, v in mapping.items()}
    res = {}
    for kind in ("start", "end"):
        devs, total = [], 0
        for s in ref:
            total += 1
            hspk = inv.get(s["speaker"])
            cands = [h[kind] for h in hyp if h["speaker"] == hspk]
            if cands:
                d = min(cands, key=lambda t: abs(t - s[kind]))
                if abs(d - s[kind]) <= window:
                    devs.append(d - s[kind])  # 带符号: 正=假设偏晚
        res[kind] = {
            "n_ref": total, "n_matched_within_2s": len(devs),
            "matched_frac": round(len(devs) / total, 3) if total else None,
            "median_abs_dev_sec": round(statistics.median(
                [abs(d) for d in devs]), 3) if devs else None,
            "mean_abs_dev_sec": round(statistics.mean(
                [abs(d) for d in devs]), 3) if devs else None,
            "median_signed_dev_sec": round(statistics.median(devs), 3)
            if devs else None}
    return res

def to_md(r0, r25, gold_path, hyp_path):
    def pct(x): return "—" if x is None else f"{x*100:.2f}%"
    c = r0["der_components_sec"]
    lines = [
        "# 纯说话人评分 (19 号脚本产出, 文本不计分)", "",
        f"- gold: `{gold_path}`  hyp: `{hyp_path}`",
        f"- 人数: 参考 {r0['speaker_count']['ref']} / 假设 "
        f"{r0['speaker_count']['hyp']} / 数对={r0['speaker_count']['exact_match']}",
        f"- DER (collar=0): **{pct(r0['der'])}**  "
        f"(miss {c['miss']}s + 虚警 {c['false_alarm']}s + 混淆 "
        f"{c['confusion']}s) / 参考说话人时长 {c['ref_speaker_time']}s",
        f"- DER (collar=0.25s): **{pct(r25['der'])}**",
        f"- 归属正确率 (占参考时长): {pct(r0['attribution_acc_of_ref_time'])}; "
        f"双方都有语音时: {pct(r0['attribution_acc_when_both_speech'])}",
        f"- 重叠: 参考 {r0['overlap']['ref_overlap_sec']}s / 假设 "
        f"{r0['overlap']['hyp_overlap_sec']}s / 召回 "
        f"{pct(r0['overlap']['overlap_recall'])} / 精确 "
        f"{pct(r0['overlap']['overlap_precision'])} / 每段都双出="
        f"{r0['overlap']['all_overlap_segments_double_out']}",
        f"- 边界偏差中位 (起/止): "
        f"{r0['boundary']['start']['median_abs_dev_sec']}s / "
        f"{r0['boundary']['end']['median_abs_dev_sec']}s "
        f"(匹配率 {r0['boundary']['start']['matched_frac']} / "
        f"{r0['boundary']['end']['matched_frac']}, 窗口 2s)",
        f"- 标签映射 hyp->ref: {r0['label_mapping_hyp_to_ref']}", ""]
    return "\n".join(lines)

def selftest():
    S = lambda a, b, s: {"start": a, "end": b, "speaker": s}
    cases = []
    gold = [S(0, 4, "A"), S(4, 8, "B")]
    cases.append(("完美", gold, gold, 0.0))
    cases.append(("标签互换(映射后应为0)", gold,
                  [S(0, 4, "X"), S(4, 8, "Y")], 0.0))
    cases.append(("只出1人(混淆4s/8s)", gold, [S(0, 8, "X")], 0.5))
    cases.append(("漏掉B(漏检4s/8s)", gold, [S(0, 4, "X")], 0.5))
    cases.append(("多报虚警2s", gold, gold + [S(8, 10, "A")], 0.25))
    ov_gold = [S(0, 6, "A"), S(4, 10, "B")]  # 重叠4-6, 参考时长12s
    cases.append(("重叠只出1人(miss2/12)", ov_gold,
                  [S(0, 6, "X"), S(6, 10, "Y")], round(2 / 12, 4)))
    cases.append(("重叠双出完美", ov_gold,
                  [S(0, 6, "X"), S(4, 10, "Y")], 0.0))
    ok = True
    for name, g, h, expect in cases:
        r = score(g, h)
        good = abs(r["der"] - expect) < 0.001
        ok &= good
        print(f"[{'PASS' if good else 'FAIL'}] {name}: DER={r['der']} "
              f"期望={expect} 人数={r['speaker_count']} "
              f"重叠召回={r['overlap']['overlap_recall']}")
    r = score(gold, [S(0.3, 4.3, "X"), S(4.3, 8.3, "Y")])
    print(f"边界整体晚0.3s: DER={r['der']} 起点中位偏差="
          f"{r['boundary']['start']['median_abs_dev_sec']}s (期望0.3) "
          f"collar0.25后DER={score(gold,[S(0.3,4.3,'X'),S(4.3,8.3,'Y')],0.25)['der']}")
    ok &= abs(r["boundary"]["start"]["median_abs_dev_sec"] - 0.3) < 0.011
    print("SELFTEST", "ALL PASS" if ok else "FAILED")
    return 0 if ok else 1

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--gold"); ap.add_argument("--hyp")
    ap.add_argument("--out", help="JSON 结果路径")
    ap.add_argument("--md", help="Markdown 摘要路径")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not (a.gold and a.hyp):
        ap.error("--gold 与 --hyp 必填 (或 --selftest)")
    ref, hyp = load_segments(a.gold), load_segments(a.hyp)
    r0, r25 = score(ref, hyp, 0.0), score(ref, hyp, 0.25)
    result = {"gold": a.gold, "hyp": a.hyp,
              "n_segments": {"ref": len(ref), "hyp": len(hyp)},
              "collar_0": r0, "collar_0.25": r25}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if a.out:
        open(a.out, "w", encoding="utf-8").write(
            json.dumps(result, ensure_ascii=False, indent=2))
    if a.md:
        open(a.md, "w", encoding="utf-8").write(to_md(r0, r25, a.gold, a.hyp))
    return 0

if __name__ == "__main__":
    sys.exit(main())
