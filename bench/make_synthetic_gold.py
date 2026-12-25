#!/usr/bin/env python3
"""合成双人/多人/重叠音频 + 精确 gold 段表 (ffmpeg 拼接, 不跑模型).

spec JSON 格式:
{
  "out_wav": "synth2.wav",
  "clips": [
    {"file": "/path/a.wav", "speaker": "A", "trim_start": 0,  "dur": 6,
     "offset": 0,  "gain_db": 0},
    {"file": "/path/b.wav", "speaker": "B", "trim_start": 10, "dur": 6,
     "offset": 4.5, "gain_db": -3}
  ]
}
offset=该段在合成音频中的起始秒; 两段 offset 区间相交即重叠, gold 自动双记.
trim_start/dur 从源文件截取; 源段内部必须全是该说话人语音且无长静音,
否则 gold 会把静音标成语音 (虚增 miss). 截取前先用 ffmpeg silencedetect 核.

用法:
  python3 make_synthetic_gold.py spec.json            # 只打印 ffmpeg 命令+gold
  python3 make_synthetic_gold.py spec.json --execute  # 真生成 wav + <out>.gold.json

硬规矩: 每位 speaker 必须来自可核实的不同真人录音. 同一人切两段冒充双人
= 无效 gold (模型合并成 1 人反而是对的). 本脚本无法核声纹, 责任在 spec 作者.
"""
import argparse, json, subprocess, sys

def build(spec):
    clips = spec["clips"]
    inputs, filters, gold = [], [], []
    for i, c in enumerate(clips):
        inputs += ["-i", c["file"]]
        delay_ms = int(round(c["offset"] * 1000))
        filters.append(
            f"[{i}:a]atrim=start={c.get('trim_start',0)}:duration={c['dur']},"
            f"asetpts=PTS-STARTPTS,aresample=16000,pan=mono|c0=c0,"
            f"volume={c.get('gain_db',0)}dB,adelay={delay_ms}:all=1[a{i}]")
        gold.append({"start": c["offset"], "end": c["offset"] + c["dur"],
                     "speaker": c["speaker"], "source": c["file"]})
    total = max(g["end"] for g in gold)
    mix = "".join(f"[a{i}]" for i in range(len(clips)))
    # amix normalize=0 保各段电平; alimiter 防重叠相加削波 (会轻微改电平, 记入方法)
    filters.append(f"{mix}amix=inputs={len(clips)}:normalize=0,"
                   f"alimiter=limit=0.95,atrim=0:{total}[out]")
    cmd = (["ffmpeg", "-y", "-v", "error"] + inputs +
           ["-filter_complex", ";".join(filters), "-map", "[out]",
            "-ar", "16000", "-ac", "1", spec["out_wav"]])
    return cmd, sorted(gold, key=lambda g: g["start"])

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("spec"); ap.add_argument("--execute", action="store_true")
    a = ap.parse_args()
    spec = json.load(open(a.spec, encoding="utf-8"))
    cmd, gold = build(spec)
    print("ffmpeg 命令:\n ", " ".join(cmd))
    print("gold 段表:\n", json.dumps(gold, ensure_ascii=False, indent=2))
    if a.execute:
        subprocess.run(cmd, check=True)
        gold_path = spec["out_wav"] + ".gold.json"
        json.dump(gold, open(gold_path, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=2)
        print(f"已写 {spec['out_wav']} 与 {gold_path}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
