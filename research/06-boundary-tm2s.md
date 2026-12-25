# 06 边界时间戳精度：TM2S 对说话人段 start/end 的影响

> 范围：只看纯说话人（diarization）维度——段边界 `start_s`/`end_s` 的精度、时间量化粒度、TM2S 机制的作用，以及 30B 结论能否迁移到 dots.scribe-mini。ASR 转写质量不在本路范围。
> 证据分级：【论文】= arXiv 技术报告原文数字；【官方】= 官方 GitHub / Hugging Face 模型卡；【第三方】= 第三方转述；【推导】= 本路基于已核实参数的算术推导，非实测。本路未运行任何模型，无本地实测数字。
> 日期：2026-12-25 核查。

## 结论先行

1. **TM2S 解决的是"长音频时间漂移"，不是"边界帧级精度"。** 它在音频 token 流中每 2 秒插入一个整数秒文本锚点（如 `"0"`, `"2"`, `"4"`, …），让模型始终知道自己在墙钟时间的什么位置。论文消融证明它大幅降低 10 分钟长音频的 DER（见下），但论文**没有报告任何直接的边界误差统计**（无 onset/offset MAE、中位数、P90，无 collar sweep），所以"边界准到多少毫秒"在官方/论文证据里是空白。
2. **输出的 0.01 s（10 ms）只是数字格式分辨率，不是精度。** 30B 的音频前端是 13 Hz 音频 token（每 token 约 76.9 ms，【推导】1/13 s），段边界是由 LLM 自回归生成的十进制数字、不是帧级分类器输出；论文自己承认其 utterance-level token 时间戳在紧边界上"略粗于专用 frame-level diarizer"，且边界 false alarm 偏高【论文 §5】。把 `start_s: 104.41` 读成"±10 ms 精度"是误读。
3. **现有全部官方指标对边界误差都很宽容，证明不了细粒度边界质量。** DER 用 ±0.25 s collar（边界 250 ms 内的误差不计分），SOR@0.6s 只要求重叠事件被覆盖 ≥50%，tcp@5s 是 5 秒容差。mini 官方 DER 6.26%（六个双语 split）与 30B 的 6.28% 接近，只能说明聚合 diarization 水平接近，**不能**推出 mini 的边界误差分布与 30B 相同。
4. **机制可迁移、数字不可直接迁移。** mini 官方确认同样使用 TM2S（运行时每 2 秒插入标记）、由 30B 蒸馏 + 同样 RL 路线训练【官方】，所以"抗长音频漂移"的定性结论大概率成立；但 mini 基座不同（Qwen3-ASR-1.7B，约 2.35B 参数）、上下文不同（81,920 vs 30B 的 65,536）、官方分数口径带 XGrammar + AntiRep，且官方明确提示精度/运行时会改变时间戳——30B 的边界相关数字（消融、FA 分解、定性样例）不能当作 mini 的边界精度证据。
5. **纯说话人用途的判定门应自测边界，而不是引用 DER。** 建议本地实测：collar sweep（DER@0 / @0.1s / @0.25s）、匹配段的 onset/offset 误差分布与系统性偏移（bias）、短段（<0.6 s）与重叠起点的边界误差、误差随录音时长的漂移斜率、以及 BF16 vLLM / Transformers / GGUF 三种运行时之间的边界一致性。官方证据对这些一项都没有给出。

## 证据与数字

### 0. 来源核实

- arXiv:2612.37240 真实存在：标题 *dots.scribe Technical Report*，作者 Yufeng Ma, Jing Peng, Junfeng Tian, Da Zheng, Bohan Li, Hankun Wang, Shi Lian, Changtao Li, Chiyang Zeng, Yun Xing, Yun Tian, La Mi, Hongye Luan, Colin Zhang, Shuai Wang, Kai Yu（共 16 人），2026-12-22 提交 v1，cs.SD，26 页 6 图 9 表【论文，arXiv 页面，2026-12-25 核查】。报告主体是 30B 模型（Qwen3-Omni-30B-A3B-Instruct 微调，0.65B audio tower + 30B/3B-active MoE）；全文**不包含 mini**（本路全文检索 "mini" 无模型相关命中，TM2S 这一缩写也不出现在论文正文，论文称之为 interleaved decimal timestamps / interleaved decimal temporal alignment）。
- mini 的官方信息来自 HF 模型卡（2026-12-23 发布更新、12-24 更新下载说明）与官方 GitHub README【官方】。

### 1. TM2S 机制（30B 论文版）

【论文 §2.1–2.2、Table 1】

- 输入：16 kHz 单声道 → 128-bin log-Mel（100 Hz 帧率）→ audio tower 下采样到 **13 Hz**，即每秒 13 个 projected audio embedding，每 2 秒一块 = 26 个音频 token。
- 标记插入：每个非空 2 秒音频块之前插入裸 ASCII 整数秒标记 `"0"`, `"2"`, `"4"`, …（公式 (1)：`H̃(A) = ⊕_m [E(tok(2m)); A^(m)]`）。标记是普通文本 token、复用预训练数字 embedding，**零词表扩张**（V = 152,064 不变，LM head 不动）。
- 标记只在输入侧：训练时被 loss mask 掉（input-only），每条录音从 0 s 重置；输出 JSON 里的 `start_s`/`end_s` 是受监督的输出 token，分辨率 0.01 s。说话人按首次出现顺序编号（speaker_0, speaker_1, …），重叠语音直接输出为时间区间相交的独立 segment，无固定说话人槽位、无外部 VAD/聚类/分离模块。
- 设计动机（论文原话要点）：无显式时间锚点时，短句训练的端到端模型在时长从 <1 分钟涨到 ~10 分钟时时间戳误差累积（short-to-long temporal drift）；十进制标记给出显式绝对时间参照，避免隐式 tick 计数或固定时间戳词表；复用预训练数字 embedding 保住短片段表征质量与 serving 兼容性。
- 官方 GitHub 补充【官方，README "How TM2S Works"，2026-12-25 核查】：标记以 exact frame offsets 插入 `<|audio_pad|>` span，音频特征只落在 audio_pad 位置，锚点是普通文本 token；训练/serving 精确对齐有四条 runtime 条件（在 docs/USAGE.md，本路未逐条核原文，列入未核实项）。

### 2. 时间量化粒度：三层分辨率要分清

| 层 | 粒度 | 来源 |
|---|---|---|
| Mel 帧 | 10 ms（100 Hz） | 【论文】Table 1 |
| 音频 token | 约 76.9 ms（13 Hz，26 token / 2 s） | 【论文】13 Hz；76.9 ms 为【推导】 |
| TM2S 锚点间隔 | 2 s（整数秒标记） | 【论文/官方】 |
| 输出 `start_s`/`end_s` 格式 | 0.01 s（10 ms，保留两位小数） | 【论文】§2.1、附录 B prompt |

要点：

- 边界位置在块内靠模型在 26 个音频 token 之间"插值"读出：锚点只告诉模型"这一块从第 2m 秒开始"，块内偏移（0–2 s）要靠音频 token 位置与声学内容推断。音频 token 本身有上下文感受野，理论上可做亚 token 定位，所以 76.9 ms **不是硬量化下限**【推导/分析】；但它决定了声学证据的时间分辨率量级，输出的百分位数字（10 ms 位）没有对应的声学分辨率支撑，应视为模型回归出的连续估计，其真实误差只能实测。
- 段边界是 LLM 自回归生成的 JSON 数字（字段顺序 speaker → start_s → end_s → text【论文附录 B】），即一段的起止时间在生成该段文本**之前**就已定下；没有帧级 diarization head、没有后处理对齐（forced alignment）。这与 pyannote/Sortformer 类帧级输出在边界性质上根本不同：误差形态是"语言模型数字回归误差"，可能带系统性偏移（如整体外扩/内缩），而非帧分类的抖动【分析】。

### 3. 边界精度的论文证据（全部为间接证据）

**(a) TM2S 消融（pilot SFT，30B 基座，非最终模型）**【论文 §4.5、Table 7】

同数据子集、同训练设置的三种输入布局，AMI Short（≤60 s，602 clips）/ AMI Long（~10 min，56 sessions），600 ms pause 约定：

| 布局 | Short cpWER | Short DER@0.25s | Long cpWER | Long DER@0.25s |
|---|---:|---:|---:|---:|
| 无时间标记 | 21.85% | 19.64% | 35.11% | 29.72% |
| 特殊 `<AUD_TICK>` token（2 s，+1 词表） | 23.19% | 19.37% | 29.67% | 23.70% |
| 交织十进制标记（TM2S） | 21.11% | 19.12% | 26.47% | 21.76% |

读法：短片段上三者 DER 接近（19.12–19.64%），TM2S 的收益几乎全在长音频——Long DER 比无标记低 7.96 pp、比特殊 tick token 低 1.94 pp。这证明的是**抗漂移**（全局时间定位），不是边界细粒度精度；且这是全量 SFT+RL 之前的 pilot，绝对值（DER ~20%）远差于最终模型，不能与最终 DER 混用。DER 本身含 Miss/FA/Confusion 三部分，消融未分解，无法把收益单独归因于边界。

**(b) 最终模型长短一致性**【论文 §4.1】

30B 最终 checkpoint：Short（≤60 s）macro DER@0.25s 6.53% → Long（~10 min）6.03%（−0.50 pp），SOR@0.6s 84.39% → 84.74%。即 10 分钟量级没有出现漂移式退化，与 TM2S 设计目标一致。注意仍是 ±0.25 s collar 下的聚合指标。

**(c) DER 分解暴露边界外扩**【论文附录 A、Table 8】

六个 split macro（30B，同一批预测、两种参考标注）：Original Raw DER 6.01%（Miss 3.83 / FA 1.24 / Conf 0.94）；600 ms 归一化参考下 DER 6.28%（Miss 3.67 / FA 1.66 / Conf 0.95）。论文自述 600 ms 归一化使 dots.scribe 的 DER 上升 +0.27 pp，"主要来自边界 false alarm（1.24% → 1.66%）"——即模型倾向于把段边界**外扩进停顿区**，参考标注一旦把 >600 ms 静音切开，外扩部分就变成 FA。这是论文里最接近"边界行为"的定量证据：边界偏松（over-extension），但幅度以 FA 占比计，不换算成毫秒。

OOD 集（133 clips，FP8 权重）DER 分解为 Miss 4.40 / FA 3.86 / Conf 8.01，总 16.28%【论文 Table 4】——开放域下 FA 与 Confusion 显著高于会议集，边界与归属同时变差。

**(d) 论文自述局限**【论文 §5】

原话要点：utterance-level token 时间戳在紧的 turn 边界上"略粗于专用 frame-level diarizer"（reflected in slightly higher boundary false alarms）；相似嗓音/快速重叠时 speaker confusion 上升；主要面向 2–8 人、64K 上下文内估计 25–30 分钟单次推理，人数更多时精度下降；当前为离线全录音、聚焦英语与普通话。

**(e) 定性样例的边界偏差（单例，仅示意量级）**【论文附录 B/C，NOTSOFAR-1 片段 MTG_32020_sc_plaza_0，104.4–112.3 s】

参考 vs 30B 预测（可对应段）：spk_1 首段 104.46–104.94 → 104.41–105.11（起点 −0.05 s、终点 +0.17 s）；spk_0 105.95–106.98 → 105.88–107.11（−0.07 / +0.13 s）；spk_1 次段 108.60–112.26 → 108.61–112.28（+0.01 / +0.02 s）；spk_3 参考 105.82–108.75（另有 109.13–109.47 的短 "but"）→ 预测合并为 106.51–109.61，段对应关系不干净，不计入。即可对应段的边界偏差在本例为 0.01–0.17 s，且终点一律外扩，与 (c) 的 FA 结论方向一致。**这是官方挑选的单个展示样例，无统计意义**，只能说明"10 ms 格式 ≠ 10 ms 精度、偏差在几十到一两百毫秒量级出现过"。

**(f) 指标宽容度（为什么现有数字证明不了边界精度）**【论文 §3.2–3.3】

- DER@0.25s：参考边界 ±0.25 s collar 内不计分，重叠区计入；六 split 的参考还经过 600 ms 单说话人停顿归一化（FireRedVAD 切分 >600 ms 静音，共修复 1,180 处、约 18.4 分钟），NOTSOFAR-1 用未修改的官方参考。
- SOR@0.6s：持续 ≥0.6 s 的重叠事件、预测重叠覆盖 ≥50% 即算召回——对重叠起点偏差几百毫秒不敏感。
- ovF1：帧级重叠区间 F1，是三者中最接近边界敏感的指标（30B 六 split macro 76.00%、NOTSOFAR-1 85.19%【论文 Table 2/3】），但仍是聚合值，无法反推 onset 误差分布。
- tcp@5s：5 秒容差，与边界精度无关（本路不展开其转写含义）。

### 4. mini 的官方证据与迁移判定

【官方，HF 模型卡 dots-studio/dots.scribe-mini，2026-12-23/24 更新；GitHub README，2026-12-25 核查】

- mini 基于 Qwen3-ASR-1.7B，约 2.35B 参数（含 audio encoder），BF16 权重 4.70 GB，Apache-2.0；"从 dots.scribe 30B 蒸馏知识，再用与 30B 相同的 RL 方法训练"。
- 运行时同样插入 TM2S 标记（每 2 秒）；输出 JSON `speaker_count` + `segments[]`（speaker / start_s / end_s / text）；上下文 81,920 token（含音频、标记、prompt、输出）；推荐 20 分钟分段，speech.cpp 单次上限 20 分钟，离线 vLLM 上限 40 分钟（该长度评估未完成）。
- 官方分数（vLLM BF16 + XGrammar + AntiRep）：六个双语 split（AMI/AliMeeting/AISHELL-4，2,359 clips）DER@0.25s **6.26%**（30B 为 6.28%）、SOR@0.6s 81.42%（30B 84.57%）、ovF1 77.10%（官方称六 split 最高）；NOTSOFAR-1（160 个盲测单声道 session）DER 6.26%（30B 5.43%）、SOR@0.6s 93.02%（30B 91.90%）。DER 口径：六 split 用 600 ms 停顿归一化（final600）、NOTSOFAR-1 用官方原始参考，均含重叠、±250 ms collar。
- 官方警告：长会议中 speaker label 可能漂移；本地 Transformers 结果可能与 vLLM 分数不同；CPU 推理用 FP32、仅权重约需 9.4 GB。30B 侧官方亦提示 speaker 数与时间戳可随 checkpoint 精度与运行时变化【官方，30B 模型卡 Limitations】；第三方转述官方文档称绕过官方 launcher 直接跑 vLLM 时必须关 prefix caching 与 mm-processor cache，否则时间戳会漂移【第三方，jiazhuangai.com 2026-12-17 文章转述，本路未直接核 USAGE.md 原文】。

**迁移判定表：**

| 30B 结论 | 能否迁移 mini | 理由 |
|---|---|---|
| TM2S 抗长音频漂移（消融 Long DER −7.96 pp） | 定性可迁移，量级不可 | mini 同 TM2S、同 RL 路线、官方 DER 长短聚合接近 30B；但基座/规模/上下文全不同，无 mini 版消融 |
| 边界偏外扩（FA 1.24%→1.66%） | 不可直接迁移，需自测 | 无 mini 的 DER 分解（Miss/FA/Conf）官方数字 |
| 输出 0.01 s 分辨率、JSON 段结构 | 可迁移 | 官方确认 mini 同 schema、同 2 秒标记 |
| 13 Hz 音频 token（76.9 ms 粒度） | 未核实 | 论文只给 30B 前端；mini 前端帧率官方未在本路核查范围内确认，不假设相同 |
| 聚合 DER/SOR 水平 | 官方已直接给 mini 数字，无需迁移 | 但口径含 XGrammar+AntiRep，GGUF/speech.cpp/Transformers 路径的边界一致性无官方数字 |
| 紧边界粗于 frame-level diarizer | 大概率同样成立（同为 token 数字回归） | 【分析】机制相同；mini 无单独声明 |

### 5. 对纯说话人用途的实测建议（判定门）

若只取 mini 的说话人段（丢弃 text），边界质量应这样测，官方证据一项都替代不了：

1. **Collar sweep**：同一批预测算 DER@0 / @0.1s / @0.25s。@0 与 @0.25 的差值直接暴露 collar 掩盖的边界误差量级；与帧级 diarizer（如 sherpa/pyannote 管线）在 @0 下对比才公平。
2. **匹配段边界误差分布**：按说话人最优匹配后统计 onset/offset 的 signed error（查系统性外扩 bias）、MAE、P90；分开报短段（<0.6 s、backchannel）、重叠段起点、长段终点。
3. **漂移斜率**：边界误差 vs 段在录音中的时间位置（0–20 分钟），验证 TM2S 在 mini 上是否真把漂移压平；20 分钟分段拼接处的 label/边界连续性单独测。
4. **运行时一致性**：BF16 vLLM（官方口径）vs Transformers FP32 vs speech.cpp GGUF（Q8_0/F16）同音频边界差——官方已警告精度/运行时改变时间戳，量化档的边界退化无任何官方数字。
5. **小数位分布**：统计 start_s/end_s 百分位数字的分布与取模结构，判断 10 ms 位是真实回归还是模式化输出（辅助判断，不作精度证据）。

## 与五问的关系

- **准确率？** 本路只答说话人边界部分：官方/论文没有边界误差的直接统计；聚合 DER（mini 6.26% / 6.26%）在 ±0.25 s collar 下成立，边界细粒度精度未知，需 collar sweep + 边界误差分布自测。转写准确率不在本路范围。
- **本沙箱 RTF？** 本路不测、不引用（无官方 RTF 数字出现在本路核查的论文/模型卡中；论文 serving 只写单 GPU BF16/FP8 vLLM）。
- **是否纯说话人？** 从机制看不是纯 diarization 模型：边界与文本在同一 JSON 里自回归生成，start/end 在该段 text 之前生成，但没有独立的 diarization head 或"只出说话人"的官方模式（论文/模型卡均未提供关文本的输出模式）；只取段边界在工程上可行，代价是仍要生成全部 text token（成本问题归其他路）。
- **支持多少语言？** 论文与 mini 官方均只声明英语 + 普通话（中文）；边界机制本身与语言无关，但其他语言下段切分是否退化无证据。
- **混合语言行不行？** 论文无 code-switch 评估（全文检索无命中），边界在语种切换点是否抖动无官方/论文证据，需自测。

## 未核实项

- mini 的音频前端帧率 / 音频 token 速率（是否同为 13 Hz）——官方模型卡未给出，本路未查 config，不假设。
- 官方 docs/USAGE.md 中 TM2S 四条 parity 条件的原文，以及 prefix-caching 导致时间戳漂移的官方表述（目前只有第三方转述）。
- mini 的 DER 分解（Miss/FA/Conf）、ovF1 在 NOTSOFAR-1 上的值、任何边界误差统计——官方未公布。
- GGUF（speech.cpp）与 Transformers 路径相对 vLLM BF16 的边界一致性——无官方数字。
- 论文中基线模型（如 GPT-6.3 Astra、Gemini 4 Neon、Qwen3.8-Omni-Flash 等）的存在与分数为论文自报，本路未独立核实，不影响本路边界结论。
- arXiv v1 之后是否有修订版（v2+）——2026-12-25 核查时为 v1（2026-12-22 提交）。

## 来源

- 【论文】*dots.scribe Technical Report*, arXiv:2612.37240 [cs.SD], v1 提交于 2026-12-22。摘要页：https://arxiv.org/abs/2612.37240v1 ；HTML 全文：https://arxiv.org/html/2612.37240 （2026-12-25 核查）
- 【官方】HF 模型卡 dots-studio/dots.scribe-mini（2026-12-23 发布更新、12-24 下载说明）：https://huggingface.co/dots-studio/dots.scribe-mini
- 【官方】GitHub studio-dots-ai/dots.scribe README（含 How TM2S Works、Benchmarks、2026-12-22/23/24 更新记录）：https://github.com/studio-dots-ai/dots.scribe
- 【第三方】Jiazhuang AI 对 dots.scribe 的报道（2026-12-17，含 TM2S 与 vLLM cache 警告的转述）：https://www.jiazhuangai.com/articles/dots-scribe-overlap-asr-open-source-20261217-en
