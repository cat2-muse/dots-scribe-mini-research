# 07 纯说话人模式 / 能否关文本（dots.scribe-mini）

> 范围：cat哥只关心纯说话人分离（diarization），不关心 ASR 转写本身。本路只回答：有没有只出 `speaker + start + end`、不生成文本的模式/prompt/参数；若必须连文本生成，丢弃文本只取段落是否可行、副作用是什么；跨录音身份识别核实。
> 检索日期：2026-12-25。未运行推理、未下载权重。
> 证据分级：**A**=官方模型卡/官方仓库/官方技术报告原文；**B**=第三方集成方（speech.cpp 分支作者）的一手说明；**C**=二手转述，仅作旁证；**推断**=本路基于 A/B 的逻辑推导，未经实测，明确标注。

## 结论先行

1. **没有官方纯说话人模式。** dots.scribe-mini 是 ASR + 说话人分离 + 时间戳一体（SA-ASR）的端到端生成模型，不是纯 diarizer；官方输出契约每段强制四字段 `speaker / start_s / end_s / text`，且 prompt 明确要求 `text` 为非空逐字转写。未发现任何官方参数、prompt 或解码模式可以关掉文本生成、只出说话人段落。【A】
2. **`--format rttm` 和 speech.cpp 的 `--speakers` 都只是导出/呈现层，不是生成层开关。** RTTM 文件里确实没有文本，但它是从已生成的完整 JSON（含文本）转换出来的；文本 token 的生成成本、截断与复读风险一样不少付。【A/B】
3. **“连文本一起生成、事后丢弃文本只取段落”是可行且官方背书的用法**——官方 DER 数字本身就是这样从段落算出来的，RTTM 导出器就是为 DER 评分准备的。副作用不在正确性而在成本与耦合：必须付全部文本解码成本；文本侧的复读/截断/早停会连带毁掉后面的说话人段落；段落粒度是“话轮级”而非帧级 VAD。【A + 推断】
4. **自己改 prompt/grammar 逼模型只出段落（如 text 填占位符）理论上可试，但完全未经官方验证**，属于分布外用法，可能伤段落质量；在没有实测前不能当成可用方案，更不能假设省下的解码时间等于纯分离管线的成本。【推断】
5. **跨录音身份识别：否，官方明说。** label 只在单条录音内有效（`speaker_0/1/…` 按首次出现编号），“不识别具体的人”；每次调用重置一套新 label。长音频拼接里的 WeSpeaker+PLDA 聚类只是同一条长录音跨 chunk 对齐，不是声纹注册/身份识别。【A】

## 证据与数字

### 1. 模型定位：一体的 SA-ASR，不是纯分离

- 官方模型卡（2026-12-23 发布 mini，2026-12-24 更新）定位：“转写普通话与英语会议，每话轮含说话人 label、起止秒数与所说文本”，输出 JSON 含 `speaker_count` 与 `segments`，每段含 `speaker`、`start_s`、`end_s`、`text` 四字段。【A】https://huggingface.co/dots-studio/dots.scribe-mini
- 官方仓库标题即 “Multi-Speaker ASR & Diarization”，概览称同时说话的人被转写为时间重叠的独立话轮，每段 JSON 含“谁说、何时、说了什么”；严格 JSON 契约 `{speaker_count, segments[]}`，内置 RTTM/SRT/VTT 导出器。【A】https://github.com/studio-dots-ai/dots.scribe
- 技术报告（arXiv:2612.37240，2026-12-22）把 30B 原型定义为统一端到端 SA-ASR：单通道音频直接映射为带时间戳、带说话人归属的转写，无外部 VAD、说话人聚类或分离模块；自回归生成单个 schema 合法 JSON，段落为 `{speaker, start_s, end_s, text}`，时间戳 0.01s 分辨率。【A】https://arxiv.org/html/2612.37240
- mini 是 Qwen3-ASR-1.7B 微调、蒸馏自 30B 并用同一套 RL 训练（2026-12-23），约 2.35B 参数、BF16 4.70GB。【A】同上模型卡。注意：技术报告主体写的是 30B，mini 的段落契约与 30B 一致（模型卡与仓库 mini 入口均如此），但报告里针对 prompt 的细节默认是 30B 口径，引用时已区分。

### 2. 有没有“关文本”的模式/prompt/参数——逐项核查

| 候选开关 | 核查结果 | 证据 |
|---|---|---|
| 官方 CLI/入口参数 | mini 三条官方入口（speech.cpp、Transformers、离线 vLLM）均无 diarization-only / no-text 类参数；Transformers 与 vLLM 入口默认开 XGrammar（JSON 结构约束）+ AntiRep（复读控制），“无需额外 flag”。 | 【A】模型卡、仓库 README |
| 训练 prompt 本身 | 技术报告附录 B 的生产 prompt（Diarizer JSON Prompt）要求：只出一个 JSON；`speaker_count` 与 segments；每段四必填字段，`text` 为“非空的原文逐字转写”；同时说话输出为时间重叠的独立条目，不得改时间戳消除重叠。**文本是 schema 必填项，不是可选项。** | 【A】arXiv 附录 B |
| 反向对照：纯 ASR prompt | 30B 同一 checkpoint 支持纯文本单说话人转写（Pure ASR Prompt，只出文本、无说话人），报告 §4.4 专门测了它与 Diarizer JSON Prompt 的对照。**即官方做了“只要文本”的模式，却没有做“只要说话人”的模式**——不对称性本身说明纯分离不是设计目标。mini 是否保留纯 ASR prompt 未见官方说明。 | 【A】arXiv §2.1、§4.4 |
| `--format rttm` | 导出格式之一，注释直言用途是“NIST RTTM 说话人话轮，用于 DER 评分”；示例 RTTM 行只有起止与 `speaker_N`。但它是 `TranscriptionResult.to_rttm()` 对已生成结果的转换，生成阶段文本照样产生。 | 【A】仓库 docs/USAGE.md 输出参考 |
| speech.cpp `--speakers --timestamps` | 官方推荐命令 `./build/speech asr ./dots.scribe-mini-Q8_0.gguf --speakers --timestamps --format json`；集成作者说明该运行时是把已闭合的 TM2S JSON 解析成原生 text、带时段 segments 与 speakers 列表，`json-antirep` 约束解码强制 TM2S JSON schema（含说话人边界、首次出现顺序、时间合法性）。**`--speakers` 是呈现/解析开关，不跳过文本 token 生成。** | 【A】仓库 README；【B】https://github.com/nyosegawa/speech.cpp/issues/308 （2026-12-24） |
| 自定义 prompt 文件 | 30B CLI 允许 `--system-prompt-file / --user-prompt-file` 覆盖默认 prompt。但官方未提供、也未验证任何“只出段落”的 prompt；且 XGrammar/json-antirep 的 grammar 按四字段 schema 约束，改 prompt 与 grammar 冲突时行为未定义。mini 入口是否暴露 prompt 覆盖未核实。 | 【A】docs/USAGE.md；未核实项见末节 |
| 说话人数约束 | 长音频模式有 `--num-speakers/--min-speakers/--max-speakers` 全局人数约束（实验性拼接管线）；speech.cpp 分支有可选 `speaker_count` 上限前缀（0–99）并做 ID 钳制。这些是人数先验，不是关文本。 | 【A】docs/USAGE.md；【B】speech.cpp issue 同上 |

**小结**：所有“看起来像纯说话人”的开关都在生成之后（导出格式、呈现 flag）或只是人数先验；生成契约里文本不可关。【A/B】

### 3. 丢弃文本只取段落：可行性与副作用

**可行性（官方背书）**：

- 官方 DER 就是从段落算的：mini 六个双语会议 split（AMI/AliMeeting/AISHELL-4，2,359 条）DER@0.25s = **6.26%**，NOTSOFAR-1（160 条盲测单通道）DER = **6.26%**、持续重叠召回 SOR@0.6s = **93.02%**；口径为 vLLM BF16 + XGrammar + AntiRep，DER 含重叠语音、边界 ±250ms collar，六 split 用 final600（单说话人跨度内停顿按 600ms 归一化）。【A】模型卡 benchmark 表（2026-12-23/24）。也就是说“只看段落”时官方数字就是 DER 6.26% 这一档——这是引用给 cat哥 的纯分离质量锚点，但注意它是连文本生成时的段落质量，不存在“关文本后”的另一组数字。
- 重叠表示：同时说话 = 两条时间区间相交的独立 segment（官方示例 speaker_0 0.42–3.18s 与 speaker_1 2.85–5.46s 重叠 0.33s，两条都保留、不裁剪）。丢文本后重叠信息完整保留在段落层，这正是它相对串行化管线的卖点。【A】仓库 README Output 节、arXiv 附录 B。
- RTTM 导出可直接喂 DER 评分工具；JSON 丢 `text` 字段即得 `{speaker_count, segments[{speaker,start_s,end_s}]}`，工程上零障碍。【A + 推断】

**副作用与耦合（纯分离视角的真实成本）**：

1. **解码成本全付**：文本 token 占输出绝大部分（20 分钟录音官方预留 22,000 输出 token，40 分钟 44,000），纯分离想要的段落只是其中零头。想测“纯说话人 RTF”，实际测到的是 SA-ASR 全量 RTF，文本生成占比需另路拆解（不在本路范围）。【A】模型卡；占比为推断。
2. **文本侧故障连带段落**：官方明说密集对话或长静默可致复读、早停或截断，建议切 20 分钟段重试；长会议 label 可能漂移（“Speaker labels may drift in long meetings”）；31–40 分钟 12 场测试中说话人数与参考一致的 11 场。文本一旦复读/截断，其后所有段落一起丢——纯分离管线（VAD+embedding+聚类）没有这种故障模式。【A】模型卡 Input and output 节。
3. **段落粒度是话轮级、非帧级**：segment 是“一句话轮”的起止，话轮内停顿被包含在段内（final600 归一化的存在正说明原始段落含停顿桥接）；技术报告自承其 token 级时间戳在紧贴的话轮边界上比专用帧级 diarizer 粗、边界误报略高。拿它当帧级 VAD/活动检测用要打折。【A】arXiv §5 Limitations、模型卡 DER scoring 说明。
4. **隐私/合规面**：即使最终只留段落，生成过程产生了完整转写文本，落盘/日志若不主动丢弃等于多存一份敏感文本；官方仓库亦提醒转写含个人数据录音前取得同意。【A】仓库 README License 节；处置建议为推断。
5. **人数与时长边界照旧**：30B 主要面向 2–8 人、合成训练数据覆盖 2–12 人、宣称外推 12+ 人但大组准确率下降（报告 §5）；mini 推荐 20 分钟/段、vLLM 上限 40 分钟且该长度评测未完成。丢文本不改变这些边界。【A】arXiv 摘要/§2.3/§5；模型卡。mini 专属的人数上限官方未单独声明，2–8/12+ 是 30B 口径，mini 是否同等未核实。

### 4. 改 prompt/grammar 逼出纯段落——为什么只能算实验设想

- 训练分布里每段必带真实文本，RL 奖励同时覆盖转写、归属与时间对齐；要求 `text` 为空/占位符是分布外指令，模型可能无视、可能段落质量下降、可能早停——无任何官方或第三方实测数据。【推断，依据 A 的训练/prompt 描述】
- 约束解码层（XGrammar / json-antirep）按四字段 schema 强制生成，改 grammar 放行空 text 在工程上可做，但等于自研一套未验证解码契约，DER 变化必须实测才能说话。【推断】
- 字段顺序是 `speaker, start_s, end_s, text`，理论上流式解析到 `end_s` 就能提前拿到段落，但自回归生成必须把本段 text 生成完才能产出下一段，**提前解析省不了生成时间**，只能省一点呈现延迟。【推断，依据 A 的 schema 顺序】
- 因此对 cat哥 的建议口径：**若要测纯说话人，就按“全量生成 + 丢文本”测 DER 与 RTF，并明确标注 RTF 含文本生成成本**；“关文本加速”在实测证明改 grammar 不伤 DER 之前不成立。

### 5. 跨录音身份识别核实

- 模型卡原文：“Labels are local to a recording. They do not identify people.”（label 只在单条录音内有效，不识别具体的人。）【A】模型卡首段。
- 编号规则：按首次出现顺序 `speaker_0, speaker_1, …`，录音内保持一致；speech.cpp 官方说明“每次调用开启新时间线与新一套说话人 label”。【A】docs/USAGE.md 输出参考、仓库 README。
- 长音频拼接（实验性，30B 管线）：跨 chunk 用 WeSpeaker ResNet34-LM 256 维 x-vector + PLDA-VBx 聚类把 chunk 局部 ID 对齐为全录音 ID；官方警告跨 chunk 对齐可能引入人数偏差、把一人拆成多 ID 或合并同时说话的声音，单 pass 优先。这是**同一条录音内的对齐**，不是跨录音声纹注册/识别；embedding 只在拼接进程内使用。mini 是否支持该拼接管线未见官方说明。【A】docs/USAGE.md Hour-scale long audio 节。
- 二手旁证一致：第三方解读称 label 跨文件不对应同一人、新文件重新编号。【C】https://www.jiazhuangai.com/articles/dots-scribe-overlap-asr-open-source-20261217-en （2026-12-17，写的是 30B）。仅作旁证，结论以 A 为准。
- 推论：要做跨录音“是不是同一个人”，必须外挂声纹 embedding + 注册库（如拼接管线用的 WeSpeaker 那套），模型本体不提供此能力，也未提供可复用的说话人 embedding 输出。【推断】

## 与五问关系

- **是否纯说话人？（本路主答）** 不是。ASR+分离+时间戳一体生成，无关文本模式；纯分离只能以“全量生成后丢文本/RTTM 导出”的方式获得，段落质量锚点 DER@0.25s 6.26%（六 split 与 NOTSOFAR-1 均为此数，vLLM BF16 口径）。【A】
- **准确率？** 本路只贡献分离侧：DER 6.26%、SOR@0.6s 六 split 81.42% / NOTSOFAR-1 93.02%。转写侧 cpWER/cpCER 等不在本路范围（且 cat哥 已明确不关心 ASR）。【A】
- **本沙箱 RTF？** 本路不测；但须提醒：任何 RTF 数字都含文本生成成本，不能解读为纯分离成本，文本占比需专门拆解。【推断】
- **支持多少语言 / 混合语言？** 对纯分离的含义仅一条：段落质量数字来自普通话+英语会议评测，其他语言/混合场景下的 DER 无官方数据，丢文本也救不回来——语言问题会通过段落质量间接传导。细节归其他路。【A + 推断】

## 未核实项

1. mini 入口（Transformers/vLLM/speech.cpp）是否暴露 prompt 覆盖或 grammar 自定义接口，未逐一核源码；“无关文本模式”的结论基于官方文档与模型卡的完整入口清单，若源码藏有未文档化开关，本结论需修正。
2. 改 prompt/grammar 逼空 text 后的 DER 与速度变化：零实测，纯属设想，需实测路验证（且要同音频对照全量生成段落）。
3. mini 专属的人数范围（2–8 主力、12+ 外推为 30B 口径）与单说话人误拆率（30B 为 0.35%），mini 未见对应官方数字。
4. 长音频 WeSpeaker+PLDA 拼接管线是否适用于 mini、其跨 chunk 对齐质量在 mini 段落上的表现，未核实。
5. 段落边界精度分布（如边界误差中位数）官方只给了 DER 与定性自承“比帧级 diarizer 粗”，无更细数字。
6. 本路所有数字为官方自报（vLLM BF16 + XGrammar + AntiRep），未经本沙箱复现；GGUF 量化后段落质量变化归实测路。
