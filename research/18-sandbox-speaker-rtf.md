# 18 沙箱纯说话人实测与 RTF（唯一推理路）

> 范围（cat哥纠正后）：只测纯说话人——提取 `speaker/start/end` 段表 + RTF，
> 文本对错不计分。模型无“关文本”开关（见 11 号），RTF 是说话人+文本总成本。
> 证据分级：实测 / 文档 / 推算严格分开；没跑出来的档位不编 RTF。

## 结论先行

1. **本轮没有跑出任何 RTF 数字——被执行风险检查拦停，不是模型跑不动。**
   克隆 `nemoramo/speech.cpp` 分支 `dots-scribe-mini-tm2s`
   （commit `a25de98e03b7a4e26e3b46c58c22d773dc350401`，2026-12-24）后，
   系统对该克隆内容发出执行风险通知：不得构建/运行/安装/导入其内容，
   须先经 cat哥 明确批准。转换脚本 `convert_tm2s.py`、构建、`speech quantize`、
   推理全在禁令内，故本路停在“权重下载 + fixture + runner 就绪”一步。
   **待 cat哥 一句话批准构建运行该分支（或改走官方 Transformers 路径），
   即可按 §5 命令串行开跑。**
2. **沙箱当前内存也不适合测 RTF**：2026-12-25 16:22–16:35 CST 多次采样，
   `MemTotal 7.8GiB` 但 `MemAvailable` 仅 **0.54–0.79GiB**（20 路并行占用，
   共享内存上限约 6GiB），swap 1.0GiB。Q8_0 GGUF 文件本身 2.33GiB、
   Q4_K 推算 ~1.2–1.4GiB，在此状态下只能靠 mmap 换页硬跑，RTF 必然被
   换页与邻居污染，不具参考价值。**应在其他路收工、MemAvailable 回到
   ≥4GiB 后再测**，且串行独占。
3. **已就绪、可直接开跑的资产**：BF16 权重已下载并 SHA-256 校验通过（§2）；11 例带
   gold 时间轴的多人 fixture（163.3s，§3，gold 在 `results/18-gold.json`
   + `.rttm`，供 19 号 `bench/der_score.py` 打分）；串行 runner
   `bench/run_speaker_rtf.py`（丢首轮取中位、线程 1/2/4、峰值 RSS、
   段表提取，§5）。音频与权重在仓外 `~/workspace/dots18-work/`，不入仓。
4. 背景复核（文档级）：HF `dots-studio/dots.scribe-mini` 约 2.35B 参数、
   BF16 4.70GB、Apache-2.0、普通话+英语；speech.cpp 分支可 CPU 跑 GGUF、
   单次上限 20 分钟（1200s/22000 输出 token）；官方只验证 Q8_0（2.33GiB）
   与 F16（4.38GiB），Q4_K 机制上可转但说话人精度零验证（11 号）。
   本沙箱：AMD EPYC 9D25（Zen5）、nproc=4、持续上限约 1.5 核、磁盘余 136G。

## 1. RTF 表（实测）

| 量化档 | 线程 | case | 音频 s | wall ms（中位） | RTF | 实时倍数 | 峰值 RSS | 输出 token | 段数/人数 |
|---|---|---|---|---|---|---|---|---|---|
| Q8_0 | 1/2/4 | 全部 11 例 | — | **未测** | — | — | — | — | — |
| Q4_K | 1/2/4 | 全部 11 例 | — | **未测** | — | — | — | — | — |
| F16 / BF16 | — | 短探针 | — | **未测** | — | — | — | — | — |

未测原因见结论 1、2 与 §6。禁止用文档数字冒充本机 RTF：分支文档里
qwen3-asr-1.7b 在 Apple M5 的 RTFx=14（Q8_0）是**别的模型、别的机器**，
不进本表。

## 2. 权重下载（实测）

- 来源：`https://huggingface.co/dots-studio/dots.scribe-mini`（main，
  API 查得 sha `425a46947aa727bf9234daed0e4b4e8b45267dbf`）。
- `model.safetensors` 4,698,521,600 B；模型卡公布 SHA-256
  `519dff27b7201d603511f6ff4b0147b9ada6efac99f99fed66ba0f10db73cb82`，
  与 HF `X-Linked-ETag` 一致。下载方式：8 路并行 HTTP Range + 断点续传
  （`bench/download_weights.py`，单连接实测约 2–7MB/s 波动；中途 8 路
  连接同时断开一次，续传后完成），落仓外 `~/workspace/dots18-work/model/`，
  含 config/tokenizer 等小文件。**2026-12-25 16:57 CST 下载完成，
  本地计算 SHA-256 与公布值一致（SHA_MATCH）。**
- 注意版本刺（11 号 + 分支文档）：转换脚本钉的是 HF revision
  `4bff64777bedc9154346bfe188262676272f6906` 并校验每个输入文件 SHA；
  本路下的是 main（更新版权重）。批准后若转换器拒收 main，
  需按钉住 revision 重下或核对两版 `model.safetensors` SHA 是否相同
  ——此点未核实，列为开跑第一步检查。
- 转换链（文档级，未执行）：BF16 → `convert_tm2s.py`（需
  `studio-dots-ai/dots.scribe` 的 prompts 目录 + uv 锁定环境
  torch 2.10/transformers 5.18）→ F32 GGUF（推算 ~9.4GB）→
  `speech quantize --type q8_0|q4_k|f16`。磁盘峰值推算 ≥17GB，
  余量 136G 够。F32 中间文件转完即删。

## 3. 多人 fixture 与 gold 段表（已构造，实测文件）

构造脚本 `bench/make_fixtures.py`；音频在仓外
`~/workspace/dots18-work/audio/*.wav`（16kHz 单声道），
gold 在 `results/18-gold.json` / `results/18-gold.rttm`。

源（只读借用，每位说话人来自可核实的不同录音，回应 19 号的 gold 有效性要求）：

| key | 来源 | 语言 |
|---|---|---|
| zh | `tstt-bench/sensevoice/test_wavs/zh.wav`（修剪后 5.18s） | 普通话 |
| clip30 | `tstt-bench/clip30.wav`（29.88s） | 英语 |
| L121/L1221/L1320/L1580/L237 | `~/workspace/tmp/ood/wav/<id>-*_noise0.wav`（LibriSpeech，id 不同即不同真人） | 英语 |

方法：ffmpeg 解码 16k 单声道 → 能量修剪首尾静音（20ms 帧、-45dBFS、
留 60ms pad）→ 每段峰值归一到 -3dBFS（防音量定胜负）→ 在静音画布上
按样本精确定点放置，重叠段样本级相加（峰值 >0.98 时整混音等比缩放，
缩放因子记入 gold JSON）。gold = 修剪后片段的放置区间；源片段内部
停顿仍在 gold 内，DER 评分请用 collar=0.25s（19 号脚本默认双档）。

| case | 时长 s | gold 人数 | 重叠 s | 构造 |
|---|---|---|---|---|
| 01_single_zh | 5.8 | 1 | 0 | 单人对照（误报人数） |
| 02_single_en | 8.6 | 1 | 0 | 单人对照 |
| 03_duo_turn_en | 14.3 | 2 | 0 | 双人轮流 4 轮、A 回场（末轮 0.55s 短轮） |
| 04_duo_overlap | 13.7 | 2 | 2.0 | B 压 A 尾 2.0s，A 再回场 |
| 05_quad_turn | 21.6 | 4 | 0 | 4 人轮流 + A 回场 |
| 06_interject_short | 12.9 | 2 | 0.9 | B 0.9s 短抢话压 A 尾，A 继续 |
| 07_long_silence | 27.6 | 2 | 0 | 轮间 8s 长静音 ×2 |
| 08_count_grows | 22.6 | 4 | 0 | 前半 2 人、后半新增 2 人 |
| 09_zh_en_alternate | 17.0 | 2 | 0 | 中/英说话人交替（只看 label 稳不稳） |
| 10_zh_en_overlap | 8.3 | 2 | 1.5 | 中文压英文尾 1.5s 重叠 |
| 11_triple_overlap | 11.0 | 3 | 3.0 | 三人接力重叠（B 压 A 1.5s、C 压 B 1.5s） |

合计 163.3s。局限（如实标注）：① 拼接/混音是受控探针，不是真实会议
声学（无混响、串音、远场），DER 不能与官方会议 DER 6.26% 直接比（19 号）；
② 同一人中英 code-switch 无法诚实构造（无同一真人双语源），只测了
“多人各说一种语言”；③ zh 与 clip30/L* 的身份互异性靠来源不同保证，
未做声纹核验；④ 03/08 末轮 0.55s 是源片段余量所致，属短轮探针，
gold 已精确标注。

gold 段表全文见 `results/18-gold.json`（含每段 speaker/start_s/end_s、
混音缩放、源路径）。预测段表：**无**（未跑推理），不编造。

## 4. 沙箱资源实测（开跑前置条件）

2026-12-25 16:22–16:35 CST，`df/free/nproc/cpuinfo` 实测：

- CPU：AMD EPYC 9D25 126-Core（Zen5），nproc=4，持续上限约 1.5 核。
- 磁盘：136G 可用。`/tmp` 是 512M tmpfs，权重/GGUF 不能放 /tmp。
- 内存：MemTotal 7.8GiB，**MemAvailable 0.23–0.79GiB**（16:22–16:58
  多次采样，16:58 仍仅 0.57GiB、swap 已用 392MiB）。
  `/usr/bin/time` 不存在，峰值 RSS 改用
  `wait4` rusage `ru_maxrss`（runner 已实现）。
- 判读：当前状态跑 Q8_0（2.33GiB 文件）必换页、跑 Q4_K（推算
  1.2–1.4GiB）也大概率换页；且 19 路邻居的 CPU 占用会污染 wall time。
  公平测速须等并行路收工后串行独占，并记录每 run 前 MemAvailable
  （runner 已记录）。

## 5. 批准后的一键开跑顺序（runner 已就绪）

```bash
# 0) 前置：cat哥 批准构建/运行 nemoramo/speech.cpp 分支；其他路收工，
#    free 看 MemAvailable >= 4GiB
# 1) 构建（CPU 后端）+ 转换（先核 main vs 钉住 revision 的 SHA）
#    speech quantize F32.gguf Q8_0.gguf --type q8_0
#    speech quantize F32.gguf Q4_K.gguf --type q4_k   # 探索档
# 2) 冒烟：单例短音频确认 segments 非空、无 untimed
python3 bench/run_speaker_rtf.py --bin <speech> \
  --gguf ~/workspace/dots18-work/dots.scribe-mini-Q8_0.gguf \
  --quant Q8_0 --threads 2 --reps 1 --cases 01
# 3) 正式：串行、丢首轮、取中位；先 Q8_0 t2 全例，再 t1/t4 子集，
#    再 Q4_K 同口径；F16/BF16 只做 01 例短探针，OOM 即停并记录
python3 bench/run_speaker_rtf.py --bin <speech> --gguf <Q8_0.gguf> \
  --quant Q8_0 --threads 1,2,4 --reps 3
python3 bench/run_speaker_rtf.py --bin <speech> --gguf <Q4_K.gguf> \
  --quant Q4_K --threads 1,2,4 --reps 3
# 4) DER（19 号脚本，文本不计分）
python3 bench/der_score.py --help   # 按其接口喂 results/18-runs-*.jsonl 段表
```

runner 记录字段：quant/GGUF 字节数/CPU/线程/case/rep/音频时长/wall s/
RTF/实时倍数/峰值 RSS（子进程 ru_maxrss 上限口径）/run 前内存/
预测人数与 speaker 集合/完整段表（原文附录在 `results/18-raw/`）/
输出字符数；输出 token 数 CLI JSON 若不报则记 null，不估算冒充。

测速口径提醒：每 rep 是独立进程，wall 含模型加载（mmap 懒加载下
加载与推理难分离）；报告时须注明“进程级 wall（含加载）”，
与 SenseVoice 的纯 infer 口径不可直接比。若 CLI stderr 给出阶段
计时，另列 infer-only 一栏。

## 6. 未测档位与证据清单

| 档位/项 | 状态 | 证据 |
|---|---|---|
| Q8_0 RTF/段表 | 未测 | 执行风险通知拦停构建/转换/推理（§结论1） |
| Q4_K RTF/段表 | 未测 | 同上；且该档官方零验证（11 号） |
| F16/BF16 短探针 | 未测 | 同上；BF16 4.70GB 在当前可用内存下必 OOM/换页，未硬跑 |
| 转换链（convert_tm2s.py） | 未执行 | 属克隆内容执行，禁令内；main vs 钉住 revision SHA 未核 |
| 权重下载 | **已完成** | 4,698,521,600 B，SHA-256 与模型卡一致（§2） |
| fixture+gold | 已完成 | `results/18-gold.json/.rttm`，11 例 163.3s |
| 内存/CPU/磁盘 | 已实测 | §4，MemAvailable 0.54–0.79GiB 为当前硬约束 |

## 附录：原始结果文件

- `results/18-gold.json` / `results/18-gold.rttm` — gold 段表（本轮产出）
- `bench/download_weights.py` / `bench/make_fixtures.py` /
  `bench/run_speaker_rtf.py` — 本轮脚本
- `results/18-runs-<quant>.jsonl` + `results/18-raw/` — 待批准后产出
- 仓外：`~/workspace/dots18-work/model/`（权重）、
  `~/workspace/dots18-work/audio/`（fixture 音频）、
  `/tmp/dots18/speech.cpp`（被拦停的克隆，未构建未运行，勿直接使用）
