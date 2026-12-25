# 04 人数上限与计数准确率（纯说话人视角）

> 对象：`dots-studio/dots.scribe-mini`（约 2.35B，BF16 4.70GB，Qwen3-ASR-1.7B 蒸馏自 dots.scribe 30B）。
> 本路只答人数：官方范围、12+ 外推、数错模式、单人误报、短抢话吞没。不跑模型、不下权重。
> 证据分级：【A 官方 mini】HF mini 卡/GitHub mini 段；【B 官方 30B】技术报告/README 的 30B 数字，不得直接当 mini；【C 第三方】转述/独立小测；【D 推断】本路基于机制的判定，须实测证伪。
> 检索日期：2026-12-25。

## 结论先行

1. **mini 没有自己的人数范围宣称。**【A】HF mini 卡只说普通话+英语会议、输出 `speaker_count+segments`、长会 label 会漂移，未写「2–8 人」或上限；「主要 2–8 人、外推 12+」是【B】30B 技术报告的原话。把 2–8/12+ 套到 mini 是未核实的继承假设——mini 是蒸馏+同 RL，但底座、上下文（81,920 vs 30B 64K）、容量都不同。
2. **12+ 外推无公开实测证据（30B 也没有）。**【B】支撑只有训练侧：双轨合成数据覆盖 2–12 人；公开评测实际人数是双语六 split 每条 1–7 人（中位 3–4）、NOTSOFAR-1 每场 3–7 人。8 人以上、尤其 12+，在已公开的 DER/计数表里是空白区，不是「测过能行」。
3. **计数准确率：mini 只有一个弱数字，30B 有一个强口径数字。**【A】mini：31–40 分钟 12 场长会中 11 场 `speaker_count` 与参考一致（91.7%，n=12，未公布人数分布与错的那场差几人）。【B】30B：NOTSOFAR-1 160 场 exact speaker-count accuracy 83.12%（3–7 人远场单麦），即约 1/6 场人数数错；报告自承混响远场计数仍落后头部商用多模态。mini 在同集 DER 6.26%（30B 5.43%），但 mini 的 exact-count 未公布，不能用 DER 替代计数。
4. **单人误报：30B 很好，mini 未测。**【B】30B 用 Diarizer JSON prompt 跑 17,735 条单人语音（LibriSpeech+AISHELL-1/2），单人命中 99.65%、误拆（≥2 人）0.35%（中文 0.04%，英文有声书 0.61%–1.40%，多为引语变声）。【A】mini 无对应数字；纯说话人场景里「单人会议/独白被拆成 2 人」对 mini 是未知项，必须自测。
5. **短抢话者：≥0.6s 的持续重叠是强项，<0.6s 是证据盲区且有吞没自承。**【A】mini SOR@0.6s 六 split 81.42%、NOTSOFAR-1 93.02%（只数 ≥600ms 且覆盖 ≥50% 的重叠事件）。<0.6s 的附和/抢话（「嗯」「对」）不在主指标内；【B/C】30B 文档局限被转述为相似嗓音混淆、短插话会被丢。只说一句短话就消失的人（低占比说话人）是否被整人吞掉，无公开分层数据。

## 证据

### 1. 官方人数范围：2–8 是 30B 的，mini 卡没写

- 【B】技术报告摘要与架构节：「Primarily targeting 2–8 speaker conversations … extrapolates to 12+ speakers」；规格表「primarily 2–8 speakers」，且明说无固定 speaker-slot 上限、靠自回归 JSON 生成 `speaker_count` 与按首次出现排序的 `speaker_0…`。来源：arXiv:2612.37240，提交 2026-12-22。https://arxiv.org/abs/2612.37240v1 ；HTML 全文 https://arxiv.org/html/2612.37240
- 【A】HF mini 卡（2026-12-23 发布、12-24 更新权重说明）：定位普通话+英语会议，输出 JSON 含 `speaker_count`/`segments`（speaker/start_s/end_s/text），label 仅录音内有效、不识别身份；警告「Speaker labels may drift in long meetings」；推荐 20 分钟分段，vLLM 离线至 40 分钟但该长度评测未完。卡内未检索到人数范围/上限表述。https://huggingface.co/dots-studio/dots.scribe-mini
- 【A】GitHub README mini 段（2026-12-23/24 更新）：mini 基于 Qwen3-ASR-1.7B、蒸馏 30B 知识+同 RL；六 split cpWER/cpCER 14.88%、DER 6.26%。同样未给 mini 人数范围。https://github.com/studio-dots-ai/dots.scribe
- 【D】判定：无 slot 上限 ≠ 能数准。生成式计数先吐 `speaker_count` 再吐 segments（speech.cpp 集成甚至可外加 0–99 的 speaker_count 上限前缀强制钳制，见下），人数错会以「先报数、后凑/漏 label」形式固化；这与聚类式 diarization 事后数簇的失败形态不同，实测要同时核 `speaker_count` 字段与 segments 里实际 distinct label 数是否一致。

### 2. 12+ 外推：只有训练合成覆盖，无评测覆盖

- 【B】训练侧：合成双轨（TTS 剧本轨+真实单人句拼接轨）均按 2–12 人生成，含 backchannel/interrupt 重叠提示与三人并发上限等控制；报告明说真实标注语料在「至多 12 人大组」等 regime 稀缺，故用合成补。https://arxiv.org/html/2612.37240 （§2.3，2026-12-22）
- 【B】评测侧实际人数：双语 Short（≤60s，2,163 条）每条活跃说话人 1–7、中位 3；Long（~10min，196 场）1–7、中位 4；NOTSOFAR-1 160 场每场 3–7 人、~6min。OOD 133 条未公布人数分布。https://arxiv.org/html/2612.37240 （§3.1）
- 【B】分人数结果只到 7 人：NOTSOFAR-1 按 3–7 人分层，30B 各层 DER 第一；7 人层（n=16）DER 10.22%、SOR@0.6s 86.15%——人数越多 DER 明显抬升的趋势在 7 人已可见。https://arxiv.org/html/2612.37240 （§4，Figure 6b 文字）
- 【D】判定：8–12 人是「合成训过、真实未测」；12+ 连合成上限（12）都越过，纯外推宣称。mini 蒸馏后是否保留 2–12 合成分布亦未公布。纯说话人验收若关心大会议，必须自备 8/10/12 人真实录音测 exact-count 与 DER，不能引用官方数字背书。

### 3. 计数准确率：能引用的只有两个数字，口径别混

| 数字 | 对象 | 口径 | 证据级 |
|---|---|---|---|
| 11/12 场人数对（91.7%） | mini | 31–40min 长会 12 场，生成全完成，`speaker_count` 与参考一致 11 场；人数分布、错场偏差、DER 均未公布 | 【A】HF 卡，2026-12-23/24 |
| 83.12% exact-count | 30B | NOTSOFAR-1 160 场盲测单通道，3–7 人/场；同场 DER 5.43% | 【B】技术报告 §4，2026-12-22 |
| DER 6.26%（六 split 与 NOTSOFAR-1 均为 6.26%） | mini | vLLM BF16+XGrammar+AntiRep；六 split 用 final600（600ms 停顿归一）、±250ms collar、含重叠 | 【A】HF 卡/GitHub，2026-12-23/24 |

- 【B】报告局限自承：混响远场房间 speaker-count accuracy 仍落后头部商用多模态系统；相似嗓音的拥挤讨论里 speaker confusion 高于结构化会议。https://arxiv.org/html/2612.37240 （§5 Limitations）
- 【C】第三方提醒（转述官方卡）：speaker count 与时间戳随 checkpoint 精度与 runtime 变化，比较时须记录。https://www.jiazhuangai.com/articles/dots-scribe-overlap-asr-open-source-20261217-en （2026-12-17，针对 30B 发布）
- 【D】判定：DER 低不等于人数对——漏一个只说 2% 时长的人，DER 只多约 2pp 量级，exact-count 却直接判错；反之虚构一个短 label 对 DER 伤害小、对计数同样判错。纯说话人测 mini 必须单报 exact-count、±1 容忍率、平均人数偏差（signed），不能只报 DER。

### 4. 数错的失败模式（漏/虚构/拆/并）

公开材料没有给 mini（也没有给 30B）做四分法计数错误分解；以下按证据强度分开，【D】为机制推断、待实测：

- **一人拆两 label（split）**：【B】有直接数字——单人误拆率 0.35%（见 §5）；长会 label drift【A】本质也是拆的长时版：同一人后段换新 label，人数虚高。mini 卡明确警告长会 drift，且推荐 20min 分段；分段后跨段同一人 label 不自动对齐（label 仅段内有效），整场人数需外部声纹合并——这已不是模型本体能力。
- **两人并一 label（merge/confusion）**：【B】相似嗓音、快切综艺/群像剧 speaker confusion 8.01%（该类 DER 43.53%，唯一输给 MOSS 的类目）；报告归因于短暂画外音与 abrupt scene cuts。https://arxiv.org/html/2612.37240 （§4.3）
- **漏人（miss 整人）**：【B/C】短插话会被丢（dropped short interjections，文档局限转述）；【D】低占比、只在重叠里出现、远场小声的人最易整人漏——DER 的 Miss 分量会涨，但官方未按「每人说话占比」分层公布漏人率。https://www.jiazhuangai.com/articles/dots-scribe-overlap-asr-open-source-20261217-en （2026-12-17，【C】转述 30B 文档）
- **虚构人（false alarm 整人）**：【D】噪声/笑声/回声被生成成一个新 speaker 的短 segment，生成式模型比聚类更可能「编一个 turn」；公开材料无虚构率数字。单人误拆 0.35% 可看作虚构的下限样本（干净单人语音），噪声环境未知。
- 【C】speech.cpp 集成 issue（2026-12-24）侧面印证计数可被外力钳制：可选 `speaker_count` 上限前缀（0–99）强制 JSON 头并钳制 speaker ID——即已知人数时可喂先验；未知人数纯自动计数仍是模型自报。https://github.com/nyosegawa/speech.cpp/issues/308

### 5. 单人误报

- 【B】30B：17,735 条单人（LibriSpeech test-clean/other + AISHELL-1/2）用 Diarizer JSON prompt，JSON 合法率 100%、单人命中 99.65%、误拆 0.35%；中文两集各 0.04%，英文有声书 0.61%–1.40%，主要发生在引语用不同人物嗓音朗读处。https://arxiv.org/html/2612.37240 （§4.4，2026-12-22）
- 【A】mini：无单人误拆/命中数字公布；六 split 里含 1 人活跃的 clip（1–7 人范围下限为 1），但未单列 1 人子集结果。
- 【D】判定：纯说话人管线若要处理「其实只有 1 人」的录音（独白、单人汇报混入会议集），mini 的误拆率是必测项；30B 的 0.35% 是干净朗读口径，真实单人带咳嗽/笑声/背景人声时大概率更高，不能外推。

### 6. 短抢话者是否被吞

- 【A】mini 强项口径：SOR@0.6s 六 split 81.42%、NOTSOFAR-1 93.02%——≥600ms 重叠事件、覆盖 ≥50% 才计数。换言之官方头条数字对 <0.6s 附和/抢话不作答。https://huggingface.co/dots-studio/dots.scribe-mini （2026-12-23/24）
- 【B】30B 在 OOD 集另报 SOR@0s（去掉 0.6s 下限、含 <0.6s 快速 backchannel），说明作者知道短事件是另一回事；但 mini 未公布 SOR@0s 或按时长分层的重叠召回。https://arxiv.org/html/2612.37240 （§3.2/4.3）
- 【B】合成训练含 backchannel 状态与 overlap hints，机制上训过短附和；但「训过」与「召回率多少」之间无 mini 数字。
- 【D】判定：短抢话分两层测——(a) 已知说话人的短 turn 是否被吞/并入他人；(b) 只靠短 turn 存在的人是否整人消失（计数层）。官方证据只覆盖 (a) 的 ≥0.6s 版。实测建议按 turn 时长分桶（<0.3s / 0.3–0.6s / 0.6–1s / >1s）报召回与归属正确率。

## 与纯说话人七问的关系

本路直接对应「人数上限与计数」一问，并给其余六问供约束：

- **DER**：DER 6.26%（mini）是在 1–7 人评测分布上取得的；人数超 7 或单人场景，DER 无官方背书，须分人数报 DER，不能拿总 DER 推大会议。
- **重叠召回**：SOR 头条只保 ≥0.6s；纯说话人若关心附和/抢话归属，须补 <0.6s 分桶，官方数字会高估短事件表现。
- **label 稳定性**：计数错与 label drift 是同一硬币两面——长会 drift 直接虚增人数；20min 分段建议意味着 >20min 整场计数依赖外部合并，模型本体不保证。
- **能否关文本只出说话人**：输出契约是 `speaker_count+segments(text)` 一体生成；计数在生成最前面，文本生成与计数耦合，关文本是否改变计数行为无官方说明（归他路核 prompt/grammar，但计数侧风险在此登记）。
- **文本生成成本占比**：人数越多 turn 越多、输出 token 越长，31–40min 测试已靠扩输出预算（44K）完成；大人数+长时叠加时截断会先伤尾部说话人，计数随之错（归成本路，本路只指出耦合）。
- **与 sherpa/pyannote 纯分离管线对比**：聚类管线可外设人数上下限、事后数簇且可调阈值；mini 是生成式自报人数、无阈值可调（除 speech.cpp 式前缀钳制先验）。对比时须同报 exact-count 与 signed bias，否则 DER 单指标会掩盖计数差异。
- **人数本身**：结论如上——可信区 2–7 人（有评测）、宣称区 2–8（30B）、合成区至 12、外推区 12+ 无证据；mini 每一档都比 30B 少一层直接证据。

## 未核实项（须实测/待官方补）

1. mini 是否官方承诺 2–8 人范围——卡与 README 未写，待官方文档或 issue 回复确认；在此之前按「未承诺」处理。
2. mini exact speaker-count accuracy（任何集）未公布；11/12 长会数字的人数分布与错场偏差未公布。
3. 8/9/10/12/12+ 人真实录音的计数与 DER：30B 与 mini 均无公开数据。
4. mini 单人误拆率（干净/带噪/带背景人声三档）未测；30B 0.35% 不可替代。
5. 四分法错误分解（漏人/虚构人/拆/并各自占比）官方未公布；低占比说话人（<2% 时长）漏人率未知。
6. <0.6s 短 turn/附和的召回与归属（mini SOR@0s 或时长分桶）未公布；只靠短 turn 存在的人是否整人被吞未知。
7. `speaker_count` 字段与 segments distinct label 数不一致的频率（生成式特有故障）未见报告，实测须自查。
8. 量化（GGUF Q8_0/F16、speech.cpp）与 runtime（Transformers vs vLLM+XGrammar+AntiRep）对计数的影响：官方 mini 数字为 vLLM BF16 口径，本地 CPU 路径计数是否漂移未核实。
9. 已知人数先验（speech.cpp 前缀钳制类做法）在官方路径是否支持、喂错先验的退化程度，未核实。

## 来源清单

- 【A】HF dots-studio/dots.scribe-mini 模型卡，2026-12-23 发布/12-24 更新，检索 2026-12-25：https://huggingface.co/dots-studio/dots.scribe-mini
- 【A/B】GitHub studio-dots-ai/dots.scribe README，mini 更新 2026-12-23/24：https://github.com/studio-dots-ai/dots.scribe
- 【B】dots.scribe Technical Report，arXiv:2612.37240，提交 2026-12-22：https://arxiv.org/abs/2612.37240v1 ；https://arxiv.org/html/2612.37240
- 【C】Jiazhuang AI 转述与局限整理，2026-12-17：https://www.jiazhuangai.com/articles/dots-scribe-overlap-asr-open-source-20261217-en
- 【C】speech.cpp 支持 mini 的 issue（speaker_count 前缀钳制），2026-12-24：https://github.com/nyosegawa/speech.cpp/issues/308
