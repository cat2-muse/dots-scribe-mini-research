# dots.scribe-mini 纯说话人分离研究报告

> 范围：cat哥原话「我只想测他的纯说话人，其他 ASR 我没兴趣」。本报告只研究
> speaker diarization（谁何时说、重叠、人数、label 稳定、成本），ASR 转写
> 准确率与语言转写质量按要求未测、不关心，仅在提取说话人段必需处提及。
> 方法：20 路 leaf subagent 并行深挖（research/01–20），18 号独占推理实测；
> 证据分级：官方宣称 / 论文 / 第三方 / 本地实测严格分开。日期 2026-12-25。
> 对象：studio-dots-ai/dots.scribe 的 mini 版，HF dots-studio/dots.scribe-mini，
> 基于 Qwen3-ASR-1.7B、蒸馏自 dots.scribe 30B，2,349,217,408 参数
> （音频塔 317.5M + 文本 LLM 2,031.7M，09 号逐张量核对），BF16 4.70GB。

## 结论先行

1. **它不是纯说话人分离器，是 SA-ASR 一体生成模型，没有关文本模式。**
   三条官方路径（Transformers / 离线 vLLM / speech.cpp GGUF）都强制每段
   生成非空 `text`；纯说话人只能全量生成后丢弃 text 取
   speaker/start/end（01/07/12 号，官方代码与文档核实）。约 55%–75% 的
   GPU 时间在生成不要的文本（08 号推算，假设写清）。
2. **官方分离数字强，但口径宽容且全是 GPU BF16 口径。**
   DER@0.25s 六双语 split 6.26%、NOTSOFAR-1 盲测 6.26%（两个 6.26 是
   不同口径撞数）；SOR@0.6s 81.42% / 93.02%，overlap F1 77.10% / 87.20%
   （官方 docs/MINI.md Results 表，协调复核原文）。含重叠、±250ms collar、
   六 split 带 final600 归一化；GGUF/CPU 路径 DER 官方明说未测。
3. **本沙箱 RTF 与本地 DER 小测本轮未跑出——被执行风险检查拦停，需 cat哥
   批准。** 18 号克隆 nemoramo/speech.cpp 分支后系统发出执行风险通知：
   未经明确批准不得构建/运行其内容。权重已下载校验、11 例带 gold 多人
   fixture 与串行 runner、19 号 DER 评分脚本均已就绪，批准后可直接开跑。
   不编 RTF。
4. **判定（20 号）：观望，不接生产主线。** 只保留离线对照 + 高价值重叠
   场景可选旁路资格。默认补位选 sherpa 分离管线（同栈、34–46MB、CPU
   RTF 第三方约 0.08–0.16）；mini 买的是重叠双出与语义归属的质量上限，
   不是速度，体积是 sherpa 模型集的 50–140 倍。

## 七问逐条

### 1. 能不能当纯说话人分离器用？文本浪费多大？

能用，但只能「生成后丢文本」：输出 `speaker_count + segments[{speaker,
start_s, end_s, text}]`，丢 text 即得 turns，官方 schema 内置 `to_rttm()`
直出 RTTM；speech.cpp 字段为 `start/end` 且须查 `untimed`（截断/校验失败
时段表整段丢弃，只回文本——纯说话人用途的全损失败模式，11 号）。
无 no-text prompt/参数；`--format rttm`、`--speakers` 只是导出/呈现层，
文本照样生成。改 grammar 逼空 text 是未验证设想，DER 是否崩零实测——
这是唯一可能改命的实验（算术上限省 55%–75% 延迟、RTF 改善 2.2–4 倍，
08 号）。文本占输出 token 约 60%–80%（中央 65%–75%）；GPU 单流 decode
占总延迟约 80%–95%，故纯说话人约 55%–75% 时间是文本税。跨录音身份
识别：否，label 录音内局部编号、不识人、每次调用重置（07 号）。
架构上 label 是纯生成式 token，无 speaker 分类头、无声纹 embedding 出口
（09 号权重逐张量核对），已生成 label 文本是唯一「注册表」。

### 2. 说话人指标官方口径

| 评估（官方，vLLM BF16+XGrammar+AntiRep） | mini DER@0.25s | 30B DER | mini SOR@0.6s | 30B SOR | mini ovF1 | 30B ovF1 |
|---|---:|---:|---:|---:|---:|---:|
| 六双语 split（AMI/AliMeeting/AISHELL-4 短+长，2,359 clips，宏平均，final600） | 6.26% | 6.28% | 81.42% | 84.57% | 77.10% | 76.00% |
| NOTSOFAR-1（160 场盲测单通道，pooled，官方参考） | 6.26% | 5.43% | 93.02% | 91.90% | 87.20% | 85.19% |

（来源 docs/MINI.md Results，协调 2026-12-25 复核原文；02/03 号「mini
NOTSOFAR ovF1 查不到」已被此表推翻——ovF1 含 precision 且 mini 高于
30B，故 93.02% 的 SOR 不能简单归为虚报灌水。）

口径要点（02/03/06 号）：±250ms collar 对边界极宽容，collar=0 数字未
公布，与社区严格口径不可直比；final600 对 30B 是 6.01%→6.28%（对自己
不利，非刷分），但阈值敏感性大；SOR 是自创纯召回指标，只计 ≥600ms、
覆盖 ≥50% 的持续重叠，<0.6s 短抢话/附和不在分母内，是证据最薄处；
mini 逐 split DER/SOR、DER 分解（Miss/FA/Conf）、exact 人数准确率官方
查不到（30B NOTSOFAR exact-count 83.12%，约 1/6 场数错）；人数证据仅
31–40 分钟 12 场 11 场数对（n=12，无 DER）。人数宣称：mini 本身无人数
范围宣称，「2–8 人、外推 12+」是 30B 论文原话，公开评测实际 1–7 人，
8+ 空白（04 号）。长会议 label 漂移官方自认，推荐 20 分钟段；40 分钟
仅 vLLM GPU 路径且评估未完成；chunk 切分必重置 label，跨段对齐 mini
无官方方案（05 号）。边界精度：TM2S（每 2 秒整数秒锚点）证明抗漂移
不证明细精度，输出 0.01s 只是格式分辨率，论文自承紧边界粗于帧级
diarizer（06 号）。

### 3. 本沙箱纯说话人 RTF：未测（拦停证据）

| 档位 | 线程 | case | RTF | 实时倍数 | 峰值 RSS |
|---|---|---|---|---|---|
| GGUF Q8_0（2.33GiB） | 1/2/4 | 11 例多人 fixture | 未测 | — | — |
| GGUF Q4_K（未验证档） | 1/2/4 | 同上 | 未测 | — | — |
| BF16/FP32 CPU 短探针 | — | 1 例 | 未测 | — | — |

未测原因（18 号）：① 克隆 nemoramo/speech.cpp `dots-scribe-mini-tm2s`
分支（commit a25de98）后系统执行风险通知拦停构建/运行，须 cat哥 明确
批准；② 当时 20 路并行占满内存，MemAvailable 仅 0.23–0.79GiB。
已知量级（非本机实测，勿当 RTF）：官方 Transformers CPU 强制 FP32，
仅权重约 9.4GB，超沙箱 7.8GiB，沙箱不可行（12 号）；第三方 Core Ultra 9
185H 自研重构 CPU 跑 17 分钟会议需 36 分钟（RTF≈2.12，非官方路径，
17 号）；08 号推算 mini GPU RTF 约 0.03–0.10（情景推算，官方无数字）。
就绪资产：权重已下完校验（SHA-256 与模型卡一致；注意转换脚本钉的
revision 与所下 main 须先核一致）、11 例带 gold 多人 fixture（双人轮流/
重叠 2.0s/4 人/0.9s 短抢话/8s 长静音/人数增长/中英交替与重叠等，gold
精确到毫秒）、串行 runner（丢首轮取中位、线程 1/2/4、峰值 RSS）。

### 4. 独立小测说话人质量：脚本与 gold 就绪，分数待实测

19 号 `bench/der_score.py` 已交付并自检 7 例全 PASS：DER 双 collar
（0 / 0.25s，Miss/FA/Conf 分量）、归属正确率、人数是否数对、重叠召回/
精确与逐段双出、边界偏差；文本字段忽略。18 号 gold 段表在
`results/18-gold.json/.rttm`。因推理被拦停，本轮无本地 DER 分数，不编。
证据等级定位：合成拼接 gold 精确但声学非真实会议，只能作受控探针；
小样本不可与官方 6.26% 直接比（分母量级、合成分布、collar/final600、
BF16 vs GGUF 路径四重原因，19 号）。

### 5. 与纯说话人方案对比（只比 diarization，口径不可直排）

| 方案 | 体积 | DER（注明口径） | 重叠 | 人数 | RTF 量级 | 许可 |
|---|---|---|---|---|---|---|
| dots.scribe-mini | BF16 4.70GB / Q8 2.33GiB | 6.26% @collar0.25+final600（GPU BF16） | 双段显式输出，SOR 81–93%（recall-only） | 无硬上限，8+ 未测，label 漂移 | CPU 未测；GPU 推算 0.03–0.10 | Apache-2.0 |
| sherpa-onnx 分离（pyannote seg + embedding 聚类） | 34–46MB | 官方未发布；第三方合成小样本 0–25.4% | 窗内≤3 人、帧内≤2 人同说，可吐重叠段 | 自动定数阈值脆弱，宜给先验 | CPU 第三方约 0.08–0.16 | Apache-2.0/MIT 组合 |
| pyannote community-1 | 神经组件约 31MB（背 PyTorch） | 无 collar：AISHELL-4 11.7 / AliMeeting 20.3 / AMI-IHM 17.0 | powerset 同上 | 聚类不限 | H100 37s/小时（官方）；CPU 无可信一手数 | CC-BY-4.0 gated |
| NeMo Streaming SortFormer | 约 117M 参数 | DIHARD III ≤4 人 13.32% @collar0；CALLHOME 10.79% @0.25s | 帧级活动概率 | 硬上限 4 人，5+ 人崩到 42.61% | GPU 约 0.093（1.04s 档），原生流式 | v2 CC-BY-4.0 |
| DiariZen | 主干 63.3M | collar0：AMI 13.9 / AliMeeting 10.8 / NOTSOFAR-1 16.7 | 本地≤4 人同时重叠 | VBx 全局不限 | 官方未给 | 权重 CC BY-NC 禁商用，出局 |
| Nemotron-3-Diarization（20 号补充） | 99.2M，Q8 106MB | AMI 9.23% @collar0（社区 GGUF） | 真·纯分离 | 至多 8 人 | M2 Pro CPU 约 59 倍实时（社区） | OpenMDW-1.1 可商用 |

（14/15/20 号；各行 DER 测试集/collar/参考归一化均不同，禁止跨口径
排名。唯一同名强信号：NOTSOFAR-1 mini 6.26%@0.25s vs DiariZen
16.7%@0s，差距值得同协议实测复核，现不能断言强 10pp。）

### 6. 语言对分离的敏感性（窄问题）

证据不足：论文定位普通话+英语、方言为未来工作，全文无粤语/code-switch；
README 宣称覆盖粤语与 code-switching 与论文不一致且无 DER 数字（10 号）。
中英混合/多人各说一种语言时 label 是否稳，无官方/社区实测；18 号已备
中英交替与中英重叠 fixture，待批准后实测。转写对错按要求不测。

### 7. 对 cat哥 的判定

**观望，不接生产主线**（20 号判定矩阵）：增量只有重叠双出与语义辅助
归属两项且未在自有流量验证；GPU 旁路成本量级约 $0.02–0.08/音频小时
（第三方牌价 × 推算 RTF，假设见 20 号），与 sherpa CPU 基线同量级，
但约 55%–75% 是文本税，真正的管线成本是 4.70GB 冷启、20 分钟切段
跨段对齐、复读/截断连带丢段。默认补位选 sherpa 分离；mini 只保留
离线对照 + 高价值重叠场景旁路资格。值得跟进触发：重叠占比高 + 同口径
DER 领先 ≥3pp + 长会议为主；放弃触发含重叠 <5%、Q8 CPU RTF >0.5 且
DER 劣化 >2pp、空文本崩 DER 等任一成立。许可干净：代码与权重均
Apache-2.0，基座/教师链同系，可商用；周边 WeSpeaker/pyannote 拼接
组件 CC-BY-4.0 需署名，训练数据许可未披露是最大残余风险（13 号）。

## B站宣称真伪（17 号，纯说话人角度）

| 宣称 | 判定 | 依据 |
|---|---|---|
| 抢话都能听清 | 夸大 | 重叠双出属实，SOR 93.02%/81.42%；但只计 ≥600ms 持续重叠，短抢话不在分母 |
| 轻量 | 夸大 | 相对 30B 属实；CPU FP32 权重约 9.4GB，GGUF Q8 2.33GiB 仍是未合入分支，无关文本模式 |
| 普通电脑离线能跑 | 夸大 | CPU/GGUF 路径存在，官方无 CPU RTF/DER；第三方 CPU RTF≈2.12（自研重构） |
| 40 分钟一次转完 | 误导 | 40 分钟仅 vLLM GPU 且评估未完成、官方推荐 20 分钟；普通电脑 GGUF 上限 20 分钟/次 |
| 开源 | 属实 | 代码+权重 Apache-2.0（13 号原文核实） |

## 执行状态与缺失项（明说）

- 20 路全部完成（首批 9 路因 20 并发推理限流 429 挂掉，已按纯说话人
  新分区逐路重派补齐；中途 cat哥 纠正范围，11 路在跑的逐个改向）。
- 唯一未完成：18 号沙箱 RTF 与本地 DER 小测——执行风险拦停，需 cat哥
  批准构建/运行 nemoramo/speech.cpp 分支（或改走官方 Transformers，
  但沙箱内存大概率不可行）。批准后按 research/18 号 §5 命令串行开跑，
  19 号脚本一条命令出 DER。
- 社区实证几乎为空：mini 2026-12-23 才发布，带实证的说话人 issue 全是
  30B 拼接语境，不能直接判 mini（16 号）。
- 训练披露是配方级非分布级：人数直方图、重叠率、语言比、mini 蒸馏
  细节全查不到（10 号缺口清单）。

## 分区索引

research/01 官方宣称与输出结构 · 02 DER/SOR 口径 · 03 NOTSOFAR 重叠 ·
04 人数上限 · 05 label 漂移长音频 · 06 边界/TM2S · 07 能否关文本 ·
08 文本成本占比 · 09 架构说话人来源 · 10 训练说话人分布 ·
11 speech.cpp 段输出 · 12 TF/vLLM 参数 · 13 许可简版 ·
14 sherpa/pyannote 对比 · 15 SortFormer 对比 · 16 社区实测 ·
17 B站抢话核查 · 18 沙箱 RTF（拦停） · 19 gold/DER 评分 ·
20 适配判定。bench/ 含评分、合成 gold、fixture、runner 脚本；
results/ 含 18 号 gold 段表。权重与音频不入仓。

## 结案决定（2026-12-25）

cat哥 决定沙箱 RTF/本地 DER 不跑了：沙箱持续可用约 1–1.5 核，
mini 本体虽是 2.35B（非 30B，30B 只是蒸馏教师、本就不打算跑），
Q8 GGUF 2.33GiB 在此算力下即便能跑也大概率慢于实时
（第三方 CPU 量级 RTF≈2.12，非官方路径），且纯说话人用途还要
为文本生成付 55%–75% 的时间——测出精确 RTF 不改变
「观望、不接生产主线」的判定。研究到此结案，fixture/runner/
评分脚本保留在仓内，将来有 GPU 或多核真机时可直接复用。
