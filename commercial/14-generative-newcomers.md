# 14 生成式 SA-ASR 新秀：MOSS-Transcribe-Diarize / VibeVoice-ASR / SoulX-Transcriber

> 分区：商用纯说话人分离选型第 14 路。标尺：只测纯说话人、商用硬门槛、中文为主、
> Serverless 约 1–2 核无 GPU。对照基线：dots.scribe-mini 已判定观望（2.35B 生成式、
> 无关文本模式、文本税约 55%–75% 时间、BF16 4.70GB / Q8 GGUF 2.33GiB，见
> `../REPORT.md`）。本路问题：同类生成式新秀是否解决了文本税/体积，还是重演。
> 证据分级：【官方】= 模型卡/官方仓原文；【论文/基准】= 技术报告或第三方基准仓原文；
> 【第三方】= 社区转换/评测；【推算】= 本路算术，假设写清。日期 2026-12-25。
> 本路未跑模型、未下权重；查不到的写查不到。

## 结论先行

1. **没有一家解决文本税。** MOSS、VibeVoice、SoulX 全是「自回归生成带说话人标签的
   转写文本」，官方路径均无关文本/只出段落模式；纯说话人一律全量生成后丢弃 text
   取 start/end/speaker，与 dots 同构。MOSS 官方甚至有名为 "Speaker-Only
   Transcription" 的 prompt，但内容是「转录为文本，使用 [S01]…标签」——去掉的是
   时间戳、不是文本，对纯分离反而更没用（【官方】prompts.md 原文，见 §1.3）。
2. **MOSS 是唯一在体积上实质改善的一家，但仍过不了 1–2 核门槛的证据关。**
   0.9B、BF16 1.82GB、社区 Q8 GGUF 987MB，约为 dots-mini 的 1/2.6；解码器
   Qwen3-0.6B 风格，逐 token 解码成本约为 dots（2.03B 文本 LLM）的 1/3 量级
   （【推算】按解码器参数比，忽略 KV/编码器）。但全部 CPU 证据都是多线程桌面/
   笔记本口径（8 线程 RTF 0.55–0.78、M1 CPU RTF 0.50），1–2 核 Serverless
   无任何实测；按多线程数外推大概率 RTF >1（【推算】§1.5），且 Q8 峰值内存
   第三方测得约 3.49GB（11 秒短片，长音频 KV 还涨）。判定：**观望偏备选**——
   若将来有 4 核+ 或 GPU 旁路、或实测证明 2 核 RTF 可接受，它是生成式里第一个
   值得复测的；当前标尺下不接生产主线。
3. **VibeVoice-ASR 与 SoulX-Transcriber 是同类问题放大版，直接出局（本标尺）。**
   VibeVoice 全量版约 8.7–9B / BF16 约 17GB，唯一 CPU 化的 BitNet 版文档不提
   说话人标签（纯分离路径断裂），流式 1.5B 名义版实际 2.81B 且时间戳受限；
   SoulX 是 Qwen3-Omni-30B-A3B 底座，官方只给 vLLM-omni GPU 路径。两者文本税
   照付、体积数倍于 dots，1–2 核无讨论余地。
4. **商用许可：MOSS 与 SoulX 干净（Apache-2.0 原文核到），VibeVoice 有灰区。**
   VibeVoice 代码/权重 MIT，但官方 README 明说研究用途、不建议未经进一步测试
   用于商业/真实场景——许可允许、官方表态劝退，商用需法务自担（§2.2）。
5. **DER 证据的共同毛病：官方不给 DER 或不给 collar。** MOSS 官方只给
   CER/cpCER/Δcp，无 DER；唯一同台 DER 是第三方 MS-Bench（collar 0.5s，比
   dots 的 0.25s 还宽容）：MOSS 12.74%、VibeVoice 20.19%、SoulX 19.42%
   （5 分钟切段）。与 dots 6.26%@0.25s 不同集、不同 collar，禁止直排；
   但至少说明在同一宽容口径下三家都不占优到能抵消文本税。

---

## 1. MOSS-Transcribe-Diarize 0.9B（主核对象）

### 1.1 参数 / 体积 / 架构

- 【官方】2026-07-09 开源 0.9B 版；宣称 50+ 语言、单次最长 90 分钟、热词
  prompt、声学事件标注。架构表原文：文本骨干 Qwen3-0.6B style 因果解码器、
  Whisper-Medium 配置音频编码器、16kHz/80 mel/30s chunk、4x 时间合并 + MLP
  adaptor、音频特征以 `masked_scatter` 替换 `<|audio_pad|>` embedding。
  输出格式 `[start][Sxx]text[end]` 紧凑拼接。
  来源：https://github.com/OpenMOSS/MOSS-Transcribe-Diarize （2026-12-25 抓取）
- 【第三方】社区 GGUF 卡补齐细节：Whisper-Medium 编码器 24 层 d=1024，
  Qwen3-0.6B 解码器 28 层；BF16/F16 1.83GB、Q8_0 987MB、Q6_K 768MB、
  Q5_K_M 700MB、Q4_K_M 617MB。来源：
  https://huggingface.co/handy-computer/moss-transcribe-diarize-gguf/blob/main/README.md
- 【第三方】OpenASR 打包：fp16 1.82GB / q8_0 1.12GB / q4_k 902MB，峰值内存
  分别 4.66 / 3.49 / 2.99GB（11 秒 JFK 短片、隔离子进程测）。来源：
  https://huggingface.co/OpenASR/moss-transcribe-diarize/blob/main/README.md
- 对照 dots：BF16 1.82 vs 4.70GB（小 2.6 倍），Q8 约 0.99–1.12 vs 2.33GiB
  （小约 2.2 倍）。体积问题**缓解但未消失**：仍是纯分离管线（sherpa 34–46MB）
  的 20–30 倍，Serverless 冷启拉取 ~1GB 权重仍是真成本。

### 1.2 许可原文

- 【官方】HF 模型卡 metadata `license: apache-2.0`，正文原文：
  "MOSS-Transcribe-Diarize 0.9B is licensed under the Apache License 2.0."
  GitHub 仓 License 字段同为 Apache License 2.0，根目录有 `LICENSE` 文件。
  来源：https://huggingface.co/itazap/MOSS-Transcribe-Diarize-HF/blob/main/README.md
  ；https://github.com/OpenMOSS/MOSS-Transcribe-Diarize
- 【官方】更强的 Pro 版不开源、走在线 API，不在选型内；勿把 Pro 数字记到
  0.9B 头上（官方评估表 Pro 全面优于 0.9B）。
- 未核实：训练数据构成/许可官方未披露（查不到）；骨干称 "Qwen3-0.6B style"、
  编码器称 "Whisper-Medium configuration"，是自训还是继承权重、继承链许可
  官方未写明（查不到）。Apache-2.0 本身商用干净，残余风险同 dots 的训练
  数据未披露项。
- 部署注意：官方 Transformers 路径需 `trust_remote_code=True` 执行仓内自定义
  代码，生产需先审计/钉 revision（【官方】模型卡原文要求）。

### 1.3 纯说话人可提取性：不能关文本（与 dots 重演）

- 【官方】默认 prompt 原文：「请将音频转写为文本，每一段需以起始时间戳和说话人
  编号（[S01]、[S02]、[S03]…）开头，正文为对应的语音内容，并在段末标注结束
  时间戳…」正文即转写文本，格式强制每段带 text。
- 【官方】`examples/prompts.md` 全部配方只有三类：默认（时间戳+说话人+文本）、
  "Speaker-Only Transcription"（「转录为文本，使用 [S01] [S02] [S03]等说话人
  标签」——无时间戳、仍全文本）、热词版。**没有任何只出段落/关文本配方。**
  来源：https://github.com/OpenMOSS/MOSS-Transcribe-Diarize/blob/main/examples/prompts.md
- 【官方】服务端 `response_format=verbose_json` 给解析后 segments，`json` 给
  原始转写文本——都是生成后解析，文本照样生成。`parse_transcript` 解析出
  start/end/speaker/text 四字段，纯分离可丢 text 取段表，与 dots 的
  「生成后丢文本」完全同构。
- 【第三方】transcribe.cpp GGUF 版 `--diarize` 为 opt-in 呈现层（返回结构化
  speaker ids/turns），模型仍生成 `[start][Sxx]text[end]` 全串，运行时解析；
  不是关文本生成。
- 文本税量级【推算】：输出格式与 dots 同为「段头标记 + 正文 + 段尾标记」，
  正文 token 占比同理为大头（dots 实测推算 60%–80% 输出 token 为文本）；
  MOSS 未见任何空文本/grammar 逼空的官方或社区验证，强行改 prompt 逼空
  text 的 DER 影响零实测——与 dots 同一未验证设想。差别只在单价：解码器
  0.6B vs dots 2.03B，同一段文本的解码算力约 1/3（按参数比粗算，未计
  编码器与 KV 增长）。即**税率没降、税基变小**。
- 附带风险【第三方】：sglang-omni issue 报告无语音音频（静音+提示音）时模型
  或只吐时间戳+说话人标签直到 token 上限（说话人编号涨到 S179）、或复读
  幻觉句——纯分离用途下即凭空造段/造人，与 dots 的截断丢段同属生成式失败
  模式，生产需段表校验兜底。来源：
  https://github.com/sgl-project/sglang-omni/issues/5494

### 1.4 DER 口径与中文证据

- 【官方】评估表只给 CER / cpCER / Δcp（Δcp = cpCER−CER），**不给 DER**：
  AISHELL-4 CER 14.84 / cpCER 15.83 / Δcp +0.99；AliMeeting 24.86 / 22.17 /
  −2.69（cpCER 低于 CER，说明该集上归属惩罚被转写误差淹没，Δcp 不能读作
  分离质量）；Podcast 5.97 / 7.37 / +1.40；Movies 6.36 / 12.76 / +6.40
  （重叠密集时归属惩罚明显放大）。Podcast/Movies 为内部集，构成与协议
  官方未披露（查不到）。推理口径（精度/后端/切段）官方表未注明（查不到）。
- 【论文/基准】MS-Bench（ASLP-lab，99 条、32.63 小时、2–14 人、以中英为主、
  时长加权平均重叠率 21.87%）同台结果：MOSS 0.9B **DER 12.74%（collar
  0.5s）**、cpWER 24.94%、排除单元 0；对照 pyannote+Qwen3-ASR 级联
  17.35%、VibeVoice-ASR 20.19%、SoulX（5 分钟段）19.42%。collar 0.5s
  比 dots 官方 0.25s 更宽容、测试集不同，**与 dots 6.26% 不可直排**；
  能下的结论只有：在这张宽容口径同台表里 MOSS 是开源生成式里最好的，
  但绝对 DER 仍在两位数。来源：https://github.com/ASLP-lab/MS-Bench
- 中文证据：AISHELL-4/AliMeeting 官方 cpCER + MS-Bench 以中文为主，是三家
  里中文证据最实的；但纯分离口径（DER 分解 Miss/FA/Conf、人数准确率、
  重叠召回）官方全查不到。50+ 语言宣称与 metadata 只标 en/zh 不一致，
  逐语言 DER/cpCER 表查不到；INTERSPEECH 2026 MLC-SLM Task1 第一的
  14 语言清单不含中文，且第三方指出参赛系统为 Whisper-large-v3 +
  Qwen3-8B 的大系统、非 0.9B 开源权重——该奖项不能记作 0.9B 证据
  （【第三方】https://www.modelstackguide.com/open-source-asr-benchmark-and-variant-guide/ ）。
- 人数/长音频：官方宣称 90 分钟单次（128K 上下文）；人数上限官方未给
  硬数字（查不到），MS-Bench 覆盖到 14 人且零排除单元是间接证据；
  label 长程漂移、跨 chunk 对齐官方无说明（查不到）。

### 1.5 CPU 运行证据（决定项）

- 【官方】官方路径以 GPU 为主：推荐 SGLang Omni / vLLM（CUDA），单 H100
  RTF 0.02–0.06 量级；Transformers 示例 CPU 时强制 FP32（权重约 3.6GB）。
  官方 CPU RTF/DER：查不到。
- 【第三方】moss-transcribe.cpp（ggml 社区移植，与参考实现逐字一致宣称）：
  20 核 x86、8 线程、F32：11s 音频 RTF 0.59、44s 0.55、132s 0.78
  （RTF 随长度涨，作者明说小时级 CPU 是长跑、参考模型面向 GPU）；
  Q8_0（942MB）11s 片墙钟 3.97s 含加载（8 线程）。来源：
  https://huggingface.co/mudler/moss-transcribe.cpp-gguf/blob/main/README.md
- 【第三方】OpenASR：M1 CPU（线程数未注明）11s 片 RTF fp16 0.56 / q8 0.50 /
  q4 0.47。transcribe.cpp 卡内 `rtf_ryzen_4750u.cpu: 1.57`、`rtf_m4.cpu:
  3.66` 字段未注明定义，按 Metal 数值更大推断为「实时倍数」而非 RTF
  （【推算】口径存疑，只作量级参考：8 核笔记本全线程约 1.5 倍实时）。
- 【推算】1–2 核外推：现有最好数字是 8 线程 RTF≈0.55（44s 片）/ M1 多核
  0.50。解码为自回归带宽受限、编码器为计算受限，线程 8→2 不会线性变慢
  4 倍，但 2–3 倍是合理区间 → 2 核 RTF 约 1.1–1.7、1 核更高；长音频
  RTF 还随上下文增长。**结论：1–2 核 Serverless 大概率慢于实时，且无任何
  实测背书**；加上 ~1GB 权重冷启与约 3.5GB 峰值内存（短片口径），与
  「约 1–2 核」标尺不匹配。此推算需真机实测证伪/证实，不能当 RTF 引用。
- 量化对分离质量的影响：社区只测了 WER/CER（Q8 与 BF16 近乎无差、
  Q4 有尾部失败），量化后 DER 查不到——与 dots GGUF DER 未测同一缺口。

### 1.6 MOSS 判定

相对 dots：**体积与单 token 成本实质改善（约 2.6 倍小、解码约 1/3 单价），
文本税结构原样重演（无关文本、税率不变），DER 证据反而更弱（官方无 DER，
第三方宽容口径 12.74%@0.5s）**。商用许可干净、中文证据三家最实。
本标尺（纯分离 + 1–2 核）判定：**观望，列生成式第一备选**——触发复测条件：
① 2 核真机 Q5/Q8 GGUF 长音频（≥10 分钟多人中文）RTF 实测 ≤0.5 且 DER
不劣于 BF16 口径 2pp 以上；或② 部署标尺放宽到 4 核+/GPU 旁路且业务确需
重叠双出。任一不满足，不接主线。

---

## 2. VibeVoice-ASR（Microsoft）

### 2.1 参数 / 体积 / 形态

- 【第三方汇总官方卡】全量版约 8.7–9B（Qwen2.5-7B 解码器 + 双连续语音
  tokenizer，7.5Hz）、BF16 约 17.35GB、60 分钟单次、64K 上下文、50+ 语言、
  输出 Who/When/What 结构化转写。来源：
  https://ai-opensource.com/models/vibevoice-asr/ ；
  https://huggingface.co/pitcany/VibeVoice-ASR （卡面原文镜像）
- 变体：ASR-Streaming 7B/1.5B（2026-09，10 语言含中文）；其中「1.5B」名义
  版实际总参 2.81B、BF16 5.63GB，输出 speaker+content、时间戳受限/依赖
  运行时（【第三方】https://radar-huggingface.686f6c61.dev/en/models/microsoft-vibevoice-asr-streaming-1-5b ）。
  纯分离要的是段起止，时间戳受限即先天残疾。
- BitNet CPU 版（VibeASR.cpp，1.58GB，宣称 3+ 线程实时）：换的是
  Qwen2.5-1.5B 小骨干，**其模型卡与文档不提说话人标签/分离**
  （【第三方】https://cyberax.com/ai-playbook/models/vibevoice-asr ）——
  唯一 CPU 化的版本恰好把纯分离需要的东西弄丢了（至少无证据保留）。

### 2.2 许可：MIT 与官方劝退并存（灰区）

- 【官方卡面】"This project is licensed under the MIT License."
- 【官方表态】README/模型卡同时明说模型为研究开发用途、不建议未经进一步
  测试用于商业或真实场景（多家第三方逐字引用一致，见上 cyberax /
  reviewramble 链接）。MIT 法律上允许商用，但官方劝退表态在商用硬门槛下
  需法务确认，不能按「干净」记。

### 2.3 纯说话人 / DER / CPU

- 纯说话人：结构化生成 Who/When/What，无关文本模式（查不到任何 no-text
  路径），文本税与 dots/MOSS 同构且解码器 7B、单价最高。
- DER【论文/基准】：SoulX 官方表引 VibeVoice-ASR utterance 级 DER
  AISHELL-4 6.77 / AliMeeting 10.92 / AMI-SDM 13.43（collar 未注明，
  查不到）；MS-Bench 同台 DER 20.19%@collar0.5s、排除单元 10——两口径
  差距本身说明协议敏感性。中文有 AISHELL/AliMeeting 数字但转写侧
  CER 21.40/27.40 明显弱于 MOSS。
- CPU：全量版官方 GPU 路径（24GB+ VRAM 量级，【第三方】）；1–2 核证据
  查不到，17GB 权重在 Serverless 冷启即出局。

### 2.4 判定

**出局（本标尺）**：体积为 dots 的 3.7 倍、文本税照付、许可灰区、CPU 版
丢分离。相对 dots 没有解决任何一个问题，全部放大。

---

## 3. SoulX-Transcriber（Soul AI Lab + 西工大 ASLP）

### 3.1 参数 / 体积 / 形态

- 【官方】统一端到端大音频语言模型，结构化输出时间戳+说话人+转写；
  与 Qwen3-Omni-30BA3B-Instruct 同架构、建于 Qwen3-Omni-30B-A3B 之上，
  推荐 vllm-omni 推理；单次最长约 10 分钟（【论文】arXiv:2606.02400）。
  权重体积官方卡未写（查不到），30B MoE BF16 量级约 60GB 为【推算】，
  不作引用数。来源：https://huggingface.co/Soul-AILab/SoulX-Transcriber
- 训练含说话人多任务持续预训练（turn 预测/分离/验证/ASR 联合）——架构上
  对分离最「认真」的一家，但推理出口仍是生成转写文本。

### 3.2 许可原文

- 【官方】"We use the Apache 2.0 License. Researchers and developers are
  free to use the codes and model weights of our SoulX-Transcriber."
  商用干净（训练数据许可同样未披露，查不到）。

### 3.3 纯说话人 / DER / CPU

- 纯说话人：无关文本模式（查不到）；且 5 分钟切段评估意味着长音频要切段、
  跨段 label 对齐无官方方案（查不到），与 dots 长会议问题重演。
- DER【官方】utterance 级：AISHELL-4 2.89 / AliMeeting 5.39 / AMI-SDM
  11.67（collar 未注明，查不到；数字好到与 MS-Bench 同台 19.42%@0.5s
  （5 分钟段、排除 8 单元）形成强烈反差，协议差异未披露前不可采信为
  分离质量证据）；5 分钟切段口径 AliMeeting 5.72 / AISHELL-4 7.73。
  中文集覆盖好，但口径不透明。
- CPU：官方只有 vLLM-omni GPU 路径，CPU 证据查不到；30B 底座在 1–2 核
  无讨论余地。

### 3.4 判定

**出局（本标尺）**：许可干净、中文 DER 宣称最强，但体积/算力为 dots 的
一个数量级以上，文本税照付。只证明「生成式分离质量上限可以很高」，
对 1–2 核商用选型无可用形态（无小版、无量化 CPU 路径证据）。

---

## 4. 横向对照（只比纯分离相关项，DER 禁止跨口径排名）

| 项 | dots.scribe-mini（基线） | MOSS 0.9B | VibeVoice-ASR | SoulX |
|---|---|---|---|---|
| 参数 / BF16 | 2.35B / 4.70GB | 0.9B / 1.82GB | ~8.7B / ~17GB | 30B-A3B / 查不到（~60GB 推算） |
| 社区量化 | Q8 2.33GiB | Q8 987MB、Q4 617MB | BitNet 1.58GB（无分离证据） | 查不到 |
| 关文本/只出段 | 否 | 否（Speaker-Only 仍全文本） | 否 | 否 |
| 文本税 | 55%–75% 时间（推算） | 税率同构、单价约 1/3（推算） | 税率同构、单价最高 | 税率同构 |
| DER 证据 | 6.26%@0.25s 官方 GPU | 官方无 DER；12.74%@0.5s MS-Bench | 6.77/10.92 官方引（collar 查不到）；20.19%@0.5s MS-Bench | 2.89/5.39 官方（collar 查不到）；19.42%@0.5s MS-Bench |
| 中文证据 | 普通话+英语定位 | AISHELL-4/AliMeeting cpCER + MS-Bench | AISHELL/AliMeeting DER | AISHELL/AliMeeting DER |
| CPU 证据 | 第三方 RTF≈2.12（非官方） | 8 线程 RTF 0.55–0.78；M1 0.50；1–2 核查不到 | 查不到（BitNet 丢分离） | 查不到 |
| 许可 | Apache-2.0 | Apache-2.0 原文核到 | MIT + 官方劝退商用（灰区） | Apache-2.0 原文核到 |
| 本标尺判定 | 观望（已定） | 观望·生成式第一备选 | 出局 | 出局 |

一句话：**生成式新秀没有解决文本税，只是 MOSS 把税基做小了约 2.6 倍；
1–2 核门槛下三家均无实测过关证据，纯分离主线仍应选非生成式管线。**

## 5. 未核实项（查不到清单）

1. MOSS 官方 DER（任何 collar）、DER 分解、人数准确率、重叠召回：查不到。
2. MOSS 50+ 语言逐语言分离/转写指标、方言证据：查不到；metadata 仅 en/zh。
3. MOSS 训练数据构成与许可、骨干/编码器权重继承链：查不到。
4. MOSS 1–2 核 CPU RTF、长音频（≥10 分钟）CPU RTF 与峰值内存、量化后
   DER：查不到（现有 CPU 数全为多线程桌面/笔记本、短片为主）。
5. MOSS/VibeVoice/SoulX 空文本或 grammar 逼空生成的可行性与 DER 影响：
   零实测，查不到。
6. VibeVoice DER collar 口径、BitNet 版是否保留说话人输出：查不到
   （文档未提，按无证据处理）。
7. SoulX DER collar/协议细节、权重体积、切段跨段 label 对齐方案：查不到。
8. 三家 label 长程漂移、跨录音身份、人数硬上限的官方数字：查不到
   （MOSS 仅有 MS-Bench 2–14 人零排除的间接证据）。
9. transcribe.cpp 卡内 `rtf_*` 字段定义（RTF 还是实时倍数）：卡内未注明，
   本文件按实时倍数推断并已标注存疑。

## 来源（2026-12-25 查阅）

- MOSS 官方仓：https://github.com/OpenMOSS/MOSS-Transcribe-Diarize
- MOSS prompt 配方：https://github.com/OpenMOSS/MOSS-Transcribe-Diarize/blob/main/examples/prompts.md
- MOSS 模型卡镜像：https://huggingface.co/itazap/MOSS-Transcribe-Diarize-HF/blob/main/README.md
- MOSS 社区 GGUF：https://huggingface.co/handy-computer/moss-transcribe-diarize-gguf/blob/main/README.md
- MOSS 社区 ggml 移植与 CPU 数：https://huggingface.co/mudler/moss-transcribe.cpp-gguf/blob/main/README.md
- MOSS OpenASR 打包：https://huggingface.co/OpenASR/moss-transcribe-diarize/blob/main/README.md
- MOSS 无语音幻觉 issue：https://github.com/sgl-project/sglang-omni/issues/5494
- MS-Bench 基准仓：https://github.com/ASLP-lab/MS-Bench
- VibeVoice 汇总/卡面：https://ai-opensource.com/models/vibevoice-asr/ ；https://huggingface.co/pitcany/VibeVoice-ASR ；https://cyberax.com/ai-playbook/models/vibevoice-asr
- VibeVoice-Streaming 1.5B：https://radar-huggingface.686f6c61.dev/en/models/microsoft-vibevoice-asr-streaming-1-5b
- SoulX 官方卡：https://huggingface.co/Soul-AILab/SoulX-Transcriber
- dots 基线：`../REPORT.md`（本仓，2026-12-25）
