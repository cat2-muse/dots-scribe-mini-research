# 09 架构中说话人信息从哪来：生成式 label，无分类头、无 embedding 聚类

> 分区：架构/说话人信息来源（范围纠正后新 09；ASR 只留最小背景）。
> 查询日期：2026-12-25。未运行推理、未下载大权重；只拉了 HF 小文件（config/README/tokenizer_config 等）与 `model.safetensors` 的 header 字节（前 8 字节长度 + 86,776 字节 header JSON，Range 请求）核对张量清单。
> 证据分级：**A**=官方一手（HF 仓库文件/API、官方 GitHub 文档，Mini 本体）；**B**=官方技术报告（写的是 30B 本体，Mini 为其蒸馏版，机制类推须标注）；**C**=本路基于 A/B 的结构推断（非官方宣称）。

## 结论先行

1. **speaker label 是纯生成式 token，不是分类头。** Mini 的全部 708 个权重张量里没有任何 speaker/diarization/cluster 命名或形状的头（A，header 实测）；唯一的输出头是词表大小的 `lm_head [151936, 2048]`。`speaker_0/1/…`、起止秒数、文本，全是 LLM 自回归吐出的普通 JSON 文本 token，靠 XGrammar/compact-JSON grammar 约束格式（A）。
2. **说话人区分没有显式表征出口。** 没有 speaker embedding、没有帧级活动概率、没有聚类步骤；音色信息只能隐式地活在音频编码器输出的 audio token 向量里，由 28 层 LLM 在全上下文注意力中跨轮次比对，再靠已生成的历史 label 文本维持一致性（C，结构必然）。官方明说 label 只在单条录音内有效、不识别人、长会议会漂移（A）。
3. **参数构成极偏科：86.5% 是文本 LLM，音频塔只占 13.5%。** 精确总数 2,349,217,408（BF16，4,698,521,600 字节）；音频塔 317,477,504（13.5%），文本侧 2,031,739,904（86.5%），其中词表 embedding+未绑定 lm_head 就占 26.5%（A，header 逐张量求和，与 HF API 的 safetensors 元数据一致）。即"纯说话人"能力是搭在一台 2B 级 LLM 生成器上的，没有为 diarization 单独配参数。
4. **与传统 embedding 聚类的本质差异：判别式度量 vs 生成式序列建模。** 传统管线先把每段语音压成定长音色向量、再用距离/聚类决定"同一个人"；这里"同一个人"只是生成序列里复用同一个字符串的决定，受 prompt 约定（按首次出现顺序编号）、已生成文本与 grammar 共同约束，没有可校准的相似度阈值，也拿不到中间量（B+C）。
5. **对"只测纯说话人"的直接含义：** 测到的 DER 本质是"LLM 写 JSON 时顺带把人分对没有"，与文本生成耦合不可拆（官方入口没有只出说话人的模式，见 07 路）；label 一致性靠上下文记忆而非声纹库，跨文件必然重置、长音频漂移是结构性风险而非调参问题（A+C）。

## 证据与数字

### 1. 权重清单实测：没有说话人头（A）

HF 仓库 `dots-studio/dots.scribe-mini`（2026-12-23 创建，main 于 2026-12-24 更新，commit `425a46947aa727bf9234daed0e4b4e8b45267dbf`；查询时 downloads=363、likes=13，HF API 快照）：

- `model.safetensors` 单文件 4,698,521,600 字节，SHA-256 `519dff27b7201d603511f6ff4b0147b9ada6efac99f99fed66ba0f10db73cb82`（README 公布值与 HF LFS 元数据一致）；HF API 给出 safetensors 参数量 BF16 共 2,349,217,408，与本路 header 逐张量求和完全一致——初步定位"约 2.35B、BF16 4.70GB"复核成立。
- header 共 708 个张量，命名空间只有两棵树：`thinker.audio_tower.*` 与 `thinker.model.*` + `thinker.lm_head.weight`。按 `speaker|diar|cluster|embed` 检索命名，唯一命中是 `thinker.model.embed_tokens.weight`（词表 embedding）。**不存在**说话人分类头、活动检测头、embedding 投影头。
- 非逐层张量全表（形状即证据）：音频塔 `conv2d1/2/3`（480 通道 3×3）、`conv_out [1024, 7680]`、`ln_post`、`proj1 [1024,1024]`、`proj2 [2048,1024]`；文本侧 `embed_tokens [151936, 2048]`、`lm_head [151936, 2048]`（未绑定，`tie_word_embeddings=false`，ATTRIBUTION.md 明说 untied output head）、`norm`。

参数构成（header 精确求和，A）：

| 部分 | 参数量 | 占比 | 结构（config.json，A） |
|---|---:|---:|---|
| 音频塔合计 | 317,477,504 | 13.5% | 128 mel → 3 层 conv2d 下采样 → 24 层 Transformer（d_model=1024，16 头，FFN 4096，GELU）→ proj 到 2048 |
| 其中音频塔 24 层 | 302,309,376 | 12.9% | 每层约 12.60M |
| 文本 LLM 28 层 | 1,409,408,000 | 60.0% | hidden=2048，16 头/8 KV 头，head_dim=128，FFN 6144，SiLU，RoPE θ=1e6，上下文 81,920 |
| 词表 embedding | 311,164,928 | 13.2% | vocab=151,936 × 2048 |
| lm_head（未绑定） | 311,164,928 | 13.2% | 同上，独立一份 |
| **总计** | **2,349,217,408** | 100% | 全部 BF16 |

架构类名 `Qwen3ASRForConditionalGeneration`，`model_type=qwen3_asr`，基座 Qwen/Qwen3-ASR-1.7B（cardData `base_model_relation=finetune`）；ATTRIBUTION.md 称改造手段为蒸馏+SFT+强化学习+checkpoint averaging，config 与上游的差异点正是未绑定输出头与 81,920 上下文。tokenizer 为 Qwen2Tokenizer，added tokens 62 个（含 `<|audio_start|>`=151669、`<|audio_pad|>`=151676、`<|audio_end|>`=151670 及一串 `<blankN>`、`<asr_text>`），**没有** `<speaker_0>` 之类专用 token——label 只能用普通子词拼写（A，tokenizer_config 实测）。

### 2. 说话人信息的数据流（A 事实 + C 解读）

1. **入口**：128 维 mel（preprocessor：WhisperFeatureExtractor，hop=160、n_fft=400）→ conv 下采样 → 24 层音频 Transformer → 两层投影对齐到 LLM 的 2048 维，成为 audio token 嵌入序列。官方文档给出 **13 audio tokens/秒**（A，docs/MINI.md：40 分钟=31,200 audio tokens），即每个 audio token 约覆盖 77ms（C 换算）。音色、基频、声道特征若要被用上，必须被压进这串 2048 维向量——编码器没有为"音色"单设通道，它与音素内容共用同一表征（C）。
2. **时间锚**：运行时每 2 秒在 audio token 序列中插入 TM2S 十进制秒数标记（普通文本 token，B：技术报告称 interleaved decimal timestamps、without vocabulary expansion）。起止时间因此是 LLM 参照锚点"读"出来的数字 token，不是帧级对齐头输出（A+B）。
3. **决策点**：LLM 自回归生成 `{speaker_count, segments[{speaker, start_s, end_s, text}]}`（A，README/MINI.md）。`speaker_count` 在 JSON 中排在 segments 之前，即模型先承诺人数、再逐段填（C：grammar 顺序的直接后果，人数错了后面全程自洽地错）。重叠语音 = 两条时间区间相交的 segment 条目（B：without fixed speaker-slot ceilings or auxiliary separation heads——无固定槽位上限，也无辅助分离头）。
4. **一致性机制**：label 按首次出现顺序编号（speaker_0、speaker_1…），这是 prompt 里的约定而非结构约束（B，技术报告附录 prompt 原文；Mini 沿用同一输出契约，A）。第 N 轮该写 speaker_1 还是新开 speaker_3，取决于 LLM 注意力回看全部 audio token + 已生成历史后的下一个 token 概率——已生成的 label 文本本身就是唯一的"说话人注册表"（C）。
5. **解码约束**：官方入口默认 greedy + XGrammar（vLLM）/compact JSON grammar（Transformers）+ AntiRep（A）。grammar 只保证 JSON 合法与字段顺序，不保证 label 对错；AntiRep 压重复，但也可能压掉真实的重复轮次（C，待实测路验证）。

### 3. 与传统 embedding 聚类的本质差异

| 维度 | 传统管线（VAD→embedding→聚类，如 pyannote/WeSpeaker+VBx） | dots.scribe-mini |
|---|---|---|
| 说话人表征 | 显式定长向量（音色度量空间，可导出、可比对、可入库） | 无出口；隐式分布在 audio token 与 LLM 隐状态中 |
| "同一人"判定 | 距离/似然比 + 聚类阈值，可调、可校准、可看分数 | 生成时复用同一字符串，无分数、无阈值 |
| 人数确定 | 聚类结果（可设上下限、惩罚项） | 先生成 `speaker_count` 数字 token 再填段 |
| 时间边界 | 帧级活动概率后处理（可平滑、可调 collar 行为） | 生成的十进制秒数，参照 TM2S 锚点 |
| 重叠语音 | 需专门多标签头/分离模型，传统聚类天然单标签 | 两条相交 segment 即可表达，无结构上限 |
| 跨录音身份 | embedding 可跨文件比对 | label 录音内局部，官方明说不识别人（A） |
| 失败模式 | 阈值敏感、短段 embedding 不稳 | label 漂移/合并/幻觉新人数、长上下文遗忘、与文本错误耦合 |
| 成本结构 | 小模型帧级推理，与文本无关 | 必须跑完整 LLM 生成（含全部文本 token）才拿得到 label |

佐证（B）：技术报告明说 30B 本体"without external clustering or sliding windows"；只有做小时级分块时，官方才在块外接 WeSpeaker embedding + PLDA-VBx 聚类做跨块身份对齐——恰好说明模型内部没有可复用的说话人表征，分块后只能靠外部声纹把 label 缝回去。Mini 官方文档同样写明分段后"Each file starts at zero with independent speaker labels"（A）。

### 4. 最小 ASR 背景（仅为定位，不展开）

Mini = Qwen3-ASR-1.7B 基座、蒸馏自 dots.scribe 30B、同法 RL（A，README 2026-12-23 条目）；官方定位普通话+英语会议，BF16、Apache-2.0（A，cardData/LICENSE/ATTRIBUTION 三处一致）。官方 DER 6.26% 等数字的口径与可信度见 02/03 路，本路不复述。

## 与五问的关系（按新范围：纯说话人）

- **是否纯说话人**：架构上**不是**——没有 diarization 专用头/表征，说话人只是生成 JSON 的一个字段；但输出契约上可以只取 `speaker/start_s/end_s` 丢弃 text。代价是必须付全量文本生成的算力，且 label 质量与文本生成耦合（细则见 07/08 路）。
- **准确率（DER）**：架构给出的先验是——短音频、全上下文可见时，跨轮次比对条件优于流式聚类；长音频时 label 一致性靠注意力记忆，官方已自认漂移（A）。DER 数字本身见 02/03/19 路。
- **本沙箱 RTF**：参数构成决定成本下限——每生成一个 token 都要过 2.03B 文本侧权重，音频塔只是一次性 prefill 的小头（13.5%）；纯说话人若不能关文本，RTF 由文本长度而非说话人复杂度决定（C，实测见 bench 路）。
- **语言数/混合语言**：与说话人机制无关，本路不答；仅注 config 的 `support_languages` 残留上游 30 种列表，与 cardData 的 zh/en 定位不一致，勿以 config 为准（A 实测，提醒其他路）。

## 未核实项

- Mini 本体的训练细节（蒸馏数据、RL 奖励中 speaker 项权重、checkpoint averaging 的成员）官方未公开；技术报告写的是 30B，Mini 仅 ATTRIBUTION 一句带过——本路 B 级机制类推（首次出现编号、TM2S、无分离头）有 Mini 输出契约佐证，但训练侧细节**查不到**。
- audio token 内部音色信息的可分性（能否从编码器输出线性探针读出说话人）无官方数据，本路未跑模型，属 C 级推断，未验证。
- grammar 是否允许强制空 text/只出 label（影响纯说话人成本）不在本路范围，见 07 路；本路仅确认官方默认入口无此模式（A，MINI.md）。
- ModelScope 镜像与 HF 是否同 commit：README 称同一 BF16 checkpoint（A），本路未逐文件比对 ModelScope 侧 sha256，**未核实**。
- 13 audio tokens/秒为官方文档数字（A），与 conv 下采样倍率的精确对应（12.5 vs 13 的取整/填充）未深究。

## 来源（均 2026-12-25 查询）

- HF 模型页/API：https://huggingface.co/dots-studio/dots.scribe-mini ；API `https://huggingface.co/api/models/dots-studio/dots.scribe-mini?blobs=true`（文件清单、体积、LFS sha256、safetensors 参数量、downloads/likes、createdAt/lastModified）
- HF raw 小文件：同仓 `config.json`、`generation_config.json`、`preprocessor_config.json`、`tokenizer_config.json`、`README.md`、`ATTRIBUTION.md`（main 分支）
- 权重 header：同仓 `model.safetensors` Range 请求前 86,784 字节（708 张量清单与形状）
- 官方文档：https://github.com/studio-dots-ai/dots.scribe/blob/main/docs/MINI.md （13 audio tokens/秒、grammar/AntiRep、label 局部性）
- 技术报告（30B 本体，B 级）：https://arxiv.org/abs/2612.37240 （2026-12-22 提交；生成式 JSON、首次出现编号、无外部聚类、小时级才外接 WeSpeaker+PLDA-VBx）
- ModelScope（仅 README 链接确认存在，未逐文件核对）：https://modelscope.ai/models/dots-studio/dots.scribe-mini
