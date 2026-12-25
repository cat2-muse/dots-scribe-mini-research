# 01 官方说话人宣称与输出结构（dots.scribe-mini 纯说话人视角）

> 范围：只看官方对 speaker diarization 的宣称、输出 JSON 中 `speaker/start/end` 结构与可独立提取性、人数/重叠宣称。ASR 只保留提取说话人段必需的最小背景，不研究转写准确率/语言覆盖。
> 访问日期：2026-12-25。证据分级：【官方宣称】= README / docs / HF model card 原文；【官方代码】= 仓库源码文本核查（未运行）；【推断】= 由官方材料直接推导，须实测复核；【本地实测】本路无（未跑模型、未下大权重）；【第三方】本路未采用。
> 仓库基线：`studio-dots-ai/dots.scribe`，main HEAD `3caf5215cbf91f8b043c8113f6cac84de777b13b`（2026-12-24），无 release/tag，`pyproject.toml` version `0.1.0`。【官方代码/平台元数据】

## 结论先行

1. **它不是纯 diarization 模型，而是 speaker-attributed ASR（SA-ASR）**：一次生成同时产出说话人标签、起止时间和文本；官方 Mini 三条路径（Transformers / offline vLLM / speech.cpp GGUF）均未提供「关文本、只出说话人」的模式。纯说话人只能在生成完成后丢弃 `text` 提取。【官方宣称+官方代码】
2. **说话人段可干净独立提取**：规范输出只有 `speaker_count + segments[]`，每段只有 `speaker/start_s/end_s/text` 四字段；丢弃 `text` 即得 diarization turns，且官方 schema 内置 `to_rttm()` 可直接导出 NIST RTTM（DER 评分格式）。注意 speech.cpp 路径字段名是 `start/end` 而非 `start_s/end_s`，且须查 `untimed`。【官方宣称+官方代码】
3. **官方说话人数字（vLLM BF16 口径，非 GGUF/CPU）**：六个双语会议 split 上 Mini `DER@0.25s = 6.26%`、overlap F1 `77.10%`、SOR@0.6s `81.42%`；NOTSOFAR-1 上 DER `6.26%`、overlap F1 `87.20%`、SOR `93.02%`。DER 含重叠语音、±250ms collar，六 split 还用了 `final600` 停顿归一化——与裸 DER 不可直接横比。【官方宣称】
4. **人数与 label 只有弱宣称**：label 是录音内局部编号（`speaker_0…` 按首次发声顺序），不识别真人、跨文件/跨 call 不延续、长会议可能 drift；官方未宣称最大说话人数（Mini grammar 实际只允许 `speaker_0`–`speaker_99`，属代码推断而非宣称）；人数准确性只有一条小样本：31–40 分钟 12 场会议中 11 场人数与参考一致。【官方宣称+官方代码】
5. **重叠是显式建模而非后处理**：同时发声输出为两个时间范围重叠的 segment，prompt 明令不得为消除重叠改时间戳；这是它相对传统「VAD+embedding+聚类」纯分离管线最值得实测的差异点，但官方数字全部来自 BF16 vLLM + XGrammar + AntiRep 管线，GGUF 精度官方明说未测。【官方宣称】

## 证据与数字（带来源）

### 1. 发布线最小背景（只保留与说话人提取相关者）

- 2026-12-23 官方发布 dots.scribe-mini BF16：基于 Qwen3-ASR-1.7B、蒸馏自 dots.scribe 30B、同 30B 的 RL 方法训练，约 2.35B 参数（含 audio encoder）、BF16 4.70GB、Apache-2.0；2026-12-24 增加 speech.cpp（Metal/CPU，GGUF）本地路径，单 call 上限 20 分钟；offline vLLM 上限 40 分钟但官方推荐 20 分钟分段、40 分钟评估未完成。【官方宣称】来源：https://github.com/studio-dots-ai/dots.scribe （README Latest Update，访问 2026-12-25）；https://huggingface.co/dots-studio/dots.scribe-mini （访问 2026-12-25）。
- HF 元数据：`dots-studio/dots.scribe-mini` 创建于 2026-12-23T02:10:44Z、最后修改 2026-12-24T08:48:49Z，tags 含 `speaker-diarization`、`multi-speaker-asr`、`timestamps`，pipeline_tag 为 `automatic-speech-recognition`——即官方自我定位仍是 ASR，diarization 是其输出的一部分而非独立任务。【平台元数据】来源：https://huggingface.co/api/models/dots-studio/dots.scribe-mini （访问 2026-12-25）。

### 2. 官方对 diarization 的定位宣称

- 仓库标题即「Solving the Cocktail Party: Multi-Speaker ASR & Diarization」；Overview 称 dots.scribe 把同时发声转写为时间戳重叠的独立 turns，每段含「who spoke, when and what they said」。【官方宣称】https://github.com/studio-dots-ai/dots.scribe
- HF model card 首句：转写普通话与英语会议，每 turn 含 speaker label、秒级 start/end 与文本；「Labels are local to a recording. They do not identify people.」【官方宣称】https://huggingface.co/dots-studio/dots.scribe-mini
- `docs/MINI.md`：Mini 单次本地转写一段录音，含 speaker labels 与秒级起止时间；Python 路径用 greedy decoding + compact JSON grammar + repetition control，并提醒「Speaker labels are local to each recording. Check timestamps, speaker counts and overlapping speech before relying on the transcript.」【官方宣称】https://github.com/studio-dots-ai/dots.scribe/blob/main/docs/MINI.md
- 时间锚点机制 TM2S：runtime 每 2 秒插入 time marker（`docs/MINI.md`/HF card）；这是 start/end 的生成依据，属最小背景，不展开。【官方宣称】

### 3. 输出结构与可独立提取性

#### 3.1 规范 JSON（Transformers / offline vLLM 路径）

`docs/USAGE.md` Output reference 与 `src/dots_scribe/schema.py` 一致：【官方宣称+官方代码】https://github.com/studio-dots-ai/dots.scribe/blob/main/docs/USAGE.md ；https://github.com/studio-dots-ai/dots.scribe/blob/main/src/dots_scribe/schema.py

| 字段 | 类型 | 说明 |
|---|---|---|
| `speaker_count` | int | 唯一说话人数，须等于 segments 中不同 speaker 标签数 |
| `segments[].speaker` | str | `speaker_0`、`speaker_1`…，按首次出现编号 |
| `segments[].start_s` / `end_s` | float | 秒，prompt 要求四舍五入到小数点后两位，`0 <= start_s < end_s` |
| `segments[].text` | str | 非空文本（提取说话人时丢弃） |

- 顶层只能有 `speaker_count`、`segments` 两字段，段内只能有上述四字段；prompt 明令不得增加 `language`、`confidence`、`translation` 等字段——即**没有置信度、没有 speaker embedding、没有 overlap 标记、没有语言字段**可供二次利用。【官方代码】https://github.com/studio-dots-ai/dots.scribe/blob/main/prompts/user_prompt.txt
- 官方示例（README Output）：`speaker_0 0.42–3.18` 与 `speaker_1 2.85–5.46` 时间重叠，官方注释强调两段都保留、不裁掉重叠。【官方宣称】https://github.com/studio-dots-ai/dots.scribe
- 段粒度是「自然语义片段」而非合并后的 diarization turn：prompt 规则 6 称连续同一 speaker 可保留为多个自然语义片段，不得把不同 speaker 合并到同一元素，不得输出空文本片段；规则 7 称忽略纯音乐、环境噪声、静音与无法辨识的非语音声源。【官方代码】同上 prompt。
  - 推论：提取出的段集合 ≈ 带语义切分的说话活动段，同一人长发言可能被切成多段、段间停顿不计入任何段；做纯 diarization 评分前是否合并相邻同 speaker 段，会影响 DER（尤其官方 `final600` 已对 600ms 内停顿做归一化，见 §4）。【推断，须实测】
- 解析器 `parse_scribe_json` 的严格条件：合法 JSON、字段集合精确、时间戳有限非负且 `start_s < end_s`、text 非空、`speaker_N` 标签、按时间升序、`speaker_count` 与唯一标签数一致；不满足则 `strict_json_ok=False` 并尝试修复（空 text 段会被丢弃）。即**空文本段在官方管线中不存在**——纯说话人段无法靠输出空 text 省生成。【官方代码】schema.py 同上。
- Mini 生成侧 grammar（`src/dots_scribe/mini_decoding.py`）：JSON schema 要求每段四字段全必填、`additionalProperties=False`，speaker pattern 为 `^speaker_([0-9]|[1-9][0-9])$`。【官方代码】https://github.com/studio-dots-ai/dots.scribe/blob/main/src/dots_scribe/mini_decoding.py
  - 推论：grammar 层最多容纳 100 个标签（`speaker_0`–`speaker_99`）；这不是官方宣称的最大人数，实际可稳定区分人数查不到官方数字。【推断】
- Mini CLI（`src/dots_scribe/mini.py`）参数只有 `audio/--model/--device/--max-new-tokens/--output`，输出 compact JSON；**无 `--num-speakers/--min-speakers/--max-speakers`，无 diarization-only 开关**。人数约束参数只存在于 30B 的实验性 `--long-audio` 分块拼接路径（`docs/USAGE.md` CLI 表），不适用于 Mini 单次推理。【官方代码+官方宣称】https://github.com/studio-dots-ai/dots.scribe/blob/main/src/dots_scribe/mini.py ；docs/USAGE.md 同上。

#### 3.2 RTTM 直出（纯说话人提取的官方捷径）

- `TranscriptionResult.to_rttm()` 把每段导出为 `SPEAKER <file> 1 <start_s:.3f> <duration:.3f> <NA> <NA> <speaker> <NA> <NA>`，完全丢弃 text；`docs/USAGE.md` 称 `--format rttm` 为「NIST RTTM speaker turns」，用途「DER scoring」，Evaluation 表亦称 DER 用 `pyannote.metrics` 吃 `--format rttm` 文件。【官方代码+官方宣称】schema.py / docs/USAGE.md 同上。
- 注意：`--format rttm` 是 30B `dots.scribe` CLI 的格式选项；Mini CLI 本身只写 compact JSON，但 Mini Python API 返回同一 `TranscriptionResult` 对象（`docs/MINI.md` 示例用了 `to_json(compact=True)` 与 `to_srt()`），故 `result.to_rttm()` 在代码层可用。【官方代码】docs/MINI.md 同上。
- 最小提取式（本路推导，未运行）：`turns = [(s["speaker"], s["start_s"], s["end_s"]) for s in data["segments"]]`，人数取 `data["speaker_count"]` 并与唯一标签数交叉校验。【推断】

#### 3.3 speech.cpp GGUF 路径的字段差异

- 命令形态：`./build/speech asr ./dots.scribe-mini-Q8_0.gguf --speakers --timestamps --format json meeting.wav`（Metal 默认，`--device cpu` 走 CPU），单 call 上限 20 分钟，每文件从零开始、speaker labels 独立。【官方宣称】docs/MINI.md 同上；README 同上。
- 字段名不同：从 `segments` 每项读 `speaker`、`start`、`end`（秒）与 `text`；须检查 `untimed` 或不完整结果再用时间戳。官方明说 Mini benchmarks 用 BF16 评估管线、**不测 GGUF 精度**。【官方宣称】docs/MINI.md 同上。
- `--speakers --timestamps` 是显式开关，说明 speech.cpp 侧说话人/时间戳是可选输出层；但官方文档未给出「只要 speakers 不要 text」的命令形态，查不到 diarization-only 用法。【官方宣称+查不到】

### 4. 官方说话人数字（DER / 重叠 / 人数）

全部为【官方宣称】，来源 `docs/MINI.md` Results 与 HF card Benchmark overview（访问 2026-12-25），口径：Mini 分数来自 **BF16 vLLM + XGrammar + AntiRep**；本地 Transformers 结果可能不同；GGUF 未测。

| 评估 | DER@0.25s ↓ | Overlap F1 ↑ | SOR@0.6s ↑ |
|---|---:|---:|---:|
| 六个双语 split（AMI/AliMeeting/AISHELL-4 短+长，2,359 clips，未加权宏平均）Mini | **6.26%** | **77.10%** | 81.42% |
| 同上 30B（对照） | 6.28% | 76.00% | **84.57%** |
| NOTSOFAR-1（160 场盲测单通道）Mini | 6.26% | **87.20%** | **93.02%** |
| 同上 30B（对照） | **5.43%** | 85.19% | 91.90% |

- DER 评分口径：六 split 用 `final600`（单说话人跨度内停顿按 600ms 阈值归一化），NOTSOFAR-1 用未修改的官方参考；两者都**包含重叠语音**、参考边界 ±250ms collar。SOR = 持续 ≥600ms 的重叠事件中被 ≥50% 覆盖的比例。六 split 为宏平均（每 split 等权），NOTSOFAR-1 为 pooled。【官方宣称】docs/MINI.md 同上。
- 同表官方对照（仅作量级参照，非本路结论）：六 split 上 MOSS-Transcribe-Diarize DER 9.44%、Nemotron 3.5 Transcribe（内置 Sortformer 做 diarization）DER 12.58%；NOTSOFAR-1 上分别为 11.09%、6.67%。【官方宣称】docs/MINI.md 同上。
- 人数宣称仅一条：offline vLLM 31–40 分钟 12 场标准会议全部生成完成、**11/12 场 speaker count 与参考一致**；官方同时警告长静音/密集对话可能重复、提前停止或耗尽输出预算，推荐 20 分钟分段。无整体人数 MAE/准确率宣称。【官方宣称】docs/MINI.md 同上；HF card 同上。
- label 稳定性宣称：HF card 称「Speaker labels may drift in long meetings」；speech.cpp 每 call 新时间线、新标签集；`docs/USAGE.md` Limitations 称重噪声、严重削波、多个相似声音同时发声仍可能造成 speaker confusion 或漏掉短插话（该节为 30B/通用表述，Mini 是否同等适用官方未单独声明）。【官方宣称】HF card / docs/USAGE.md 同上。
- 最大说话人数、单人/双人/多人分档 DER、短插话召回、跨文件同一人一致性：官方 README/MINI.md/USAGE.md/HF card 中**查不到**。【查不到】

### 5. 与 30B 的说话人关系（最小背景）

- Mini 的说话人能力宣称来自蒸馏 30B + 同 RL 方法；官方数字上 Mini 六 split DER（6.26%）与 30B（6.28%）基本持平、overlap F1 更高，NOTSOFAR-1 DER 则差于 30B（6.26% vs 5.43%）。30B 另有实验性 hour-scale 分块 + WeSpeaker embedding + AHC/PLDA-VBx 跨块拼接（可给人数约束），但那是 30B 长音频 recipe，**不是 Mini 的能力**，Mini 切 20 分钟段后跨段 label 对齐官方未提供方案。【官方宣称】README / docs/MINI.md / docs/USAGE.md 同上。

## 与纯说话人七问的关系

按协调口径七问 = DER / 重叠 / 人数 / label 稳定 / 能否关文本只出说话人 / 文本生成成本占比 / 与 sherpa·pyannote 纯分离管线对比。本路只给官方宣称层面的答案，实测判定留给后续路：

1. **DER**：官方宣称六 split 与 NOTSOFAR-1 均为 6.26%（BF16 vLLM 口径，含重叠、±250ms collar、六 split 带 final600）。本沙箱 GGUF/CPU 路径的 DER 官方未测，须本地实测，且评分口径须与官方对齐才可比。
2. **重叠**：显式双段重叠输出 + overlap F1 77.10%/87.20%、SOR 81.42%/93.02%（官方宣称）。这是纯分离管线通常最弱处，值得用重叠样本专项实测；注意 SOR 只计 ≥600ms 持续重叠，短重叠表现查不到。
3. **人数**：只有 11/12（31–40 分钟）一条小样本宣称，无 MAE、无最大人数宣称（grammar 上限 100 标签为代码推断）。Mini 无人数约束参数，人数完全由模型自估。
4. **label 稳定**：录音内局部编号、按首次发声顺序、长会议可能 drift、跨 call/跨文件不延续、不识别真人。20 分钟分段后跨段对齐无官方方案——长录音纯说话人这是首要风险。
5. **能否关文本只出说话人**：官方三路径均不能。prompt+grammar+parser 三层都强制每段非空 text；只能生成后丢弃 text 或 `to_rttm()` 导出。speech.cpp 的 `--speakers` 开关也未见 text-off 形态。
6. **文本生成成本占比**：官方无此数字（查不到）。结构上每段生成顺序为 speaker→start_s→end_s→text，text 是每段 token 大头属合理推断，但占比须实测 token 计数，本路不编数字。输出预算侧面证据：20 分钟预留 22,000 output tokens、40 分钟 44,000（官方宣称），且密集对话/频繁换人可耗尽预算——纯说话人用途下这部分成本不可避免。
7. **与 sherpa/pyannote 纯分离管线对比**：官方未与 sherpa/pyannote 纯 diarization 管线直接对比（对照组是 MOSS、Nemotron 等 SA-ASR）；`docs/USAGE.md` 仅在 30B 长音频拼接中借用 pyannote 的 WeSpeaker/PLDA 组件。谁 DER 更低、谁 RTF 更低，官方材料回答不了，须同集实测。

## 未核实项

- GGUF（Q8_0/F16）与 Transformers CPU 路径的 DER/重叠/人数：官方明说未测/可能不同，本路未跑模型，全部待本地实测。
- 最大可区分说话人数、多人（≥5）分档表现、短插话（<600ms 重叠）召回、单说话人误报人数：官方查不到。
- 段粒度对 DER 的影响：语义切分段直接评分 vs 合并相邻同 speaker 段 vs final600 归一化，三者差异待实测。
- speech.cpp `untimed` 出现的条件与频率、其 JSON 完整 schema（除 speaker/start/end/text 外有无 speaker_count）：官方文档未给全，待实测路核查。
- 文本 token 占总生成 token 的比例、关文本假设下的 RTF 收益：官方无数据，待实测。
- 技术报告 arXiv:2612.37240 中 30B 的 diarization 细节是否适用于 Mini（Mini 蒸馏/RL 细节、训练数据人数分布）：本路未读论文全文，留给论文分区；链接 https://arxiv.org/pdf/2612.37240 （README 引用，2026-12-22 发布宣称）。
- B 站 BV1uzS4zNEak 的「40 分钟一次转」说法与官方「推荐 20 分钟、40 分钟评估未完成」存在口径差，本路只记录官方侧，视频侧核查不在本分区。
