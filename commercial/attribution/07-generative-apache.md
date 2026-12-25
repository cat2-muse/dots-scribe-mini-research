# 07 Apache 生成式：MOSS-Transcribe-Diarize + dots.scribe-mini 署名即可商用？

> 路线：「署名即可商用的说话人分离模型」深研第 07 路（Apache 生成式）。
> 前提：cat哥愿意页脚署名。标尺不变：纯说话人分离、商用、中文为主、
> Serverless 约 1–2 核无 GPU。纯桌面，未跑模型、未下权重。
> 引用已有深研：`../14-generative-newcomers.md`（MOSS 主核）、
> `../../REPORT.md` + `../../research/13-license-brief.md`（dots）、
> `01-license-taxonomy.md` §4（Apache 分类学）。本路只补：署名义务原文
> 落到这两家、页脚文案、纯分离代价复核、训练数据残余风险、署名意愿
> 是否改变判定。许可原文均于 **2026-12-25** 访问；非法律意见。
> 代码与权重**分开**核；DER 必标 collar/数据集；查不到写查不到。

## 结论先行

1. **署名问题上两家都已是满分档，cat哥的署名意愿买不到任何新东西。**
   MOSS 与 dots-mini 代码、权重均为 Apache-2.0 原文核到，无 NC、无营收/
   月活门槛、无 gated、无强制 UI 署名句。纯 SaaS（权重只跑自己
   Serverless、用户只拿说话人时间轴）按 Apache §4 直读连署名义务都
   不触发（触发点是 Redistribution，见 §1）；页脚署名是自愿保险。
   **它们此前被判观望的原因从来不是许可，是文本税 + 体积/RTF + 无纯
   分离模式——署名意愿一项都不解决，故判定不变**（§6）。
2. **纯分离代价复核无变化**：两家都无关文本模式，纯说话人 = 全量生成
   带标签转写后丢 text。dots 文本税约 55%–75% GPU 时间、BF16 4.70GB/
   Q8 GGUF 2.33GiB、CPU RTF 第三方约 2.12（非官方）；MOSS 税率同构、
   单价约 1/3（解码器 0.6B vs 2.03B，推算）、BF16 1.82GB/Q8 约
   987MB、8 线程 CPU RTF 0.55–0.78、1–2 核查不到实测（推算 >1）。
   详见 §4，数字全部引已有深研，本路未跑模型。
3. **DER 证据**：dots 官方 6.26%@collar0.25s（六双语 split final600
   与 NOTSOFAR-1 盲测撞数，GPU BF16）；MOSS 官方不给 DER，第三方
   MS-Bench 12.74%@collar0.5s。**新数据点（本路核到）**：dots 官方
   README 对照表给出 MOSS 在 NOTSOFAR-1（160 场）DER 9.44% vs mini
   6.26%——同表口径应为 DER@0.25s，但 dots 未在该句复述 collar，
   按「dots 官方表、collar 推定 0.25s」引用，不与 MS-Bench 直排。
4. **训练数据残余风险两家同级、署名治不了**：官方均未披露完整训练
   数据构成与授权链。已知公开语料层（AISHELL-4/AliMeeting 为
   CC BY-SA 4.0、AMI/NOTSOFAR-1 为 CC BY 4.0）本身允许商用，
   「训练后权重是否算 Adapted Material」无定论（查不到判例级结论）；
   真正未知的是 in-house/合成/爬取部分的权利链。Apache-2.0 只授权
   发布者有权授权的部分（§7 AS IS、无担保），不替使用者清训练数据权。
5. **页脚文案已备好（§3，中英短版 + 固定页完整条目）**，将来任一家
   进旁路/对照或转私有化分发时直接可用；分发时页脚不够，须随包附
   LICENSE 全文 + 修改声明（§1）。

---

## 1. Apache-2.0 署名义务原文（两家共用，先说清触发点）

原文：https://www.apache.org/licenses/LICENSE-2.0 （2026-12-25 访问；
分类学 01 路 §4 已逐条核，本节只落到本两家）。

- **授权（§2）**：perpetual, worldwide, non-exclusive, no-charge,
  royalty-free, irrevocable 的复制/衍生/分发权，无用途限制——商用
  本身不需要署名来「换」，许可直接允许。
- **义务触发点是分发（§4 Redistribution）**，四条件：
  (a) 给每个接收者一份许可副本；
  (b) 修改过的文件带显著修改声明；
  (c) 分发的衍生作品源码形式保留原版权/专利/商标/署名通知；
  (d) 原作含 NOTICE 文本文件的，衍生分发须在随附 NOTICE / 源码或
  文档 / **展示界面中通常出现第三方通知之处**任一处，含 NOTICE 中
  署名通知的可读副本。
- **商标（§6）**：不授权用权利人商标/产品名，仅可合理描述来源与
  复现 NOTICE 内容——页脚只能事实性署名，不能写成背书式宣传。
- **专利（§3）**：含专利授权，主动提起专利诉讼则专利授权终止。
- **无担保（§7/§8）**：AS IS，发布者不对训练数据权利链兜底。

落到 cat哥场景：

| 场景 | 署名/附文义务 | 页脚够不够 |
|---|---|---|
| 纯 SaaS（Serverless 自跑、只出时间轴） | §4 不触发【直读】，页脚纯自愿 | 够（本就不欠） |
| 私有化交付/Docker/App 内嵌权重或代码 | §4(a)–(d) 全触发 | **不够**：须随包 LICENSE 全文 + 修改声明 + NOTICE 复现（如上游有）；固定页只能镜像补充 |
| 公开再分发量化权重（GGUF 等） | 同上，且 (b) 须注明量化/转换修改 | 不够，同上 |

注：(d) 的「展示界面」选项是七种许可里少有的明文允许 UI 承载
NOTICE 的条款，但它只覆盖 NOTICE 内容的复现位置，不替代 (a) 的
许可副本。两家上游 NOTICE 状况见 §2。

## 2. 两家许可原文（代码/权重分开）

### 2.1 MOSS-Transcribe-Diarize 0.9B（OpenMOSS）

- **代码**【官方】：GitHub 仓 License 字段 Apache License 2.0，
  根目录含 `LICENSE`、**无 `NOTICE` 文件**（2026-12-25 抓取根文件
  清单核到，commit 79c675f）。https://github.com/OpenMOSS/MOSS-Transcribe-Diarize
- **权重**【官方】：HF 模型卡 metadata `license: apache-2.0`，正文
  原文："MOSS-Transcribe-Diarize 0.9B is licensed under the Apache
  License 2.0."（14 路 §1.2 核到；本路检索复核一致。）
  https://huggingface.co/OpenMOSS-Team/MOSS-Transcribe-Diarize
  （卡面镜像：https://huggingface.co/itazap/MOSS-Transcribe-Diarize-HF/blob/main/README.md ）
- **NOTICE/署名格式**：上游无 NOTICE、无强制署名句；模型卡只有
  Citation 请求（"please cite the technical report"，学术引用请求，
  非许可条件）。社区 GGUF/OpenASR 打包自带 LICENSE+NOTICE 记录
  转换来源——那是再分发者履行 §4 的做法，不是上游额外要求；若
  直接用社区量化包分发，须保留其 NOTICE（§4(d) 链条）。
- **附加条件**：查不到 NC/门槛/gated/用途限制。Pro 版不开源走 API，
  不在本选型内，勿把 Pro 数字记到 0.9B。
- **部署注意**（非许可）：官方 Transformers 路径需
  `trust_remote_code=True`，生产须审计/钉 revision（14 路 §1.2）。

### 2.2 dots.scribe-mini（Dots Studio）

- **代码**【官方】：GitHub 仓 Apache License 2.0，根目录含
  `LICENSE` + `THIRD_PARTY_NOTICES.md`、**无名为 NOTICE 的文件**
  （2026-12-25 抓取，commit 3caf5215）。README License 节原文：
  "Source code is released under the Apache License 2.0; model
  weights are distributed separately under the terms on their model
  cards."——代码/权重分开授权，须分别看。
  https://github.com/studio-dots-ai/dots.scribe
- **权重**【官方】：HF 卡顶部「BF16 · Apache 2.0」，Attribution 节
  原文："Dots Studio developed dots.scribe-mini based on
  Qwen3-ASR-1.7B for speaker-attributed transcription. The weights
  are licensed under the Apache License 2.0."
  https://huggingface.co/dots-studio/dots.scribe-mini （2026-12-25 访问）
- **基座/教师链**（research/13 已核）：基座 Qwen3-ASR-1.7B、
  蒸馏教师 dots.scribe 30B、教师基座 Qwen3-Omni-30B-A3B-Instruct
  均为 Apache-2.0 系；无 Qwen 自定义许可（月活门槛/强制
  "Built with Qwen"）适用于此链。署名时建议连 Qwen/Alibaba Cloud
  上游一并事实性提及（§3 文案已含）。
- **周边组件（真雷区，非本体）**：可选长音频拼接组件运行时另下载
  的 WeSpeaker/pyannote 预训练权重为 **CC-BY-4.0**（商用可、必须
  署名，见 `THIRD_PARTY_NOTICES.md`）；只用 mini 本体不触发。
  若将来用拼接组件，页脚/固定页须另加 CC-BY 五要素条目
  （01 路 §2.2 模板）。
- **未核实**（沿 research/13）：卡内 "attribution and modifications"
  链接明细页原文仍未打开，是否有超出 Apache-2.0 的署名格式要求
  查不到；mini HF 仓内独立 LICENSE/NOTICE 文件清单未直接核对；
  ModelScope 版许可字段未核实。

### 2.3 小结

两家都是「Apache 代码 + Apache 权重、无 NOTICE、无强制 UI 署名」，
是署名负担最轻的一档。cat哥愿意署名，在这两家身上属于**超额履行**，
不解锁任何此前被许可挡住的用法——因为此前就没有被挡住的用法。

## 3. 页脚文案（中英，可直接用）

原则：事实性署名、不暗示背书（Apache §6）；页脚短句 + 链接固定
「开源许可」页；固定页放完整条目 + Apache-2.0 全文锚点。分发场景
另随包附 LICENSE（§1），页脚不替代。

### 3.1 页脚短版

中文（任选其一，按实际启用模型）：

> 说话人分离模型：MOSS-Transcribe-Diarize 0.9B（OpenMOSS），依
> Apache License 2.0 授权。署名与许可见《开源许可》页。

> 说话人分离模型：dots.scribe-mini（Dots Studio，基于
> Qwen3-ASR-1.7B），依 Apache License 2.0 授权。署名与许可见
> 《开源许可》页。

英文：

> Speaker diarization model: MOSS-Transcribe-Diarize 0.9B by
> OpenMOSS, licensed under the Apache License 2.0. See our
> Open Source Licenses page for attribution and license text.

> Speaker diarization model: dots.scribe-mini by Dots Studio,
> based on Qwen3-ASR-1.7B, licensed under the Apache License 2.0.
> See our Open Source Licenses page for attribution and license text.

### 3.2 固定「开源许可」页完整条目

MOSS 条目：

> **MOSS-Transcribe-Diarize 0.9B**（模型权重与推理代码）
> 权利人：OpenMOSS（OpenMOSS-Team）。许可：Apache License 2.0
> （全文见本页下方 / https://www.apache.org/licenses/LICENSE-2.0 ）。
> 来源：https://huggingface.co/OpenMOSS-Team/MOSS-Transcribe-Diarize ；
> https://github.com/OpenMOSS/MOSS-Transcribe-Diarize 。
> 修改说明：<未修改 / 已量化为 GGUF Q8_0 等，按实际填写>。
> 本产品为独立项目，与 OpenMOSS 无隶属或背书关系。

dots 条目：

> **dots.scribe-mini**（模型权重）/ **dots.scribe**（推理代码）
> 权利人：Dots Studio；基座 Qwen3-ASR-1.7B（Qwen / Alibaba Cloud）。
> 许可：Apache License 2.0（全文见本页下方 /
> https://www.apache.org/licenses/LICENSE-2.0 ）。
> 来源：https://huggingface.co/dots-studio/dots.scribe-mini ；
> https://github.com/studio-dots-ai/dots.scribe 。
> 修改说明：<未修改 / 已量化为 GGUF Q8_0 等，按实际填写>。
> 本产品为独立项目，与 Dots Studio、Qwen 团队无隶属或背书关系。

English versions (fixed page):

> **MOSS-Transcribe-Diarize 0.9B** (model weights and inference code)
> Copyright holder: OpenMOSS (OpenMOSS-Team). Licensed under the
> Apache License 2.0 (full text below /
> https://www.apache.org/licenses/LICENSE-2.0 ).
> Source: https://huggingface.co/OpenMOSS-Team/MOSS-Transcribe-Diarize ;
> https://github.com/OpenMOSS/MOSS-Transcribe-Diarize .
> Modifications: <none / quantized to GGUF Q8_0, as applicable>.
> This product is an independent project, not affiliated with or
> endorsed by OpenMOSS.

> **dots.scribe-mini** (model weights) / **dots.scribe** (inference code)
> Copyright holder: Dots Studio; based on Qwen3-ASR-1.7B
> (Qwen / Alibaba Cloud). Licensed under the Apache License 2.0
> (full text below / https://www.apache.org/licenses/LICENSE-2.0 ).
> Source: https://huggingface.co/dots-studio/dots.scribe-mini ;
> https://github.com/studio-dots-ai/dots.scribe .
> Modifications: <none / quantized to GGUF Q8_0, as applicable>.
> This product is an independent project, not affiliated with or
> endorsed by Dots Studio or the Qwen team.

注：上游均未提供版权年份行原文（查不到 "Copyright [yyyy] [name]"
样板行），文案只写权利人、不虚构年份；分发时保留上游文件内原有
版权/署名通知原样（§4(c)）。

## 4. 纯说话人代价复核（文本税/体积/RTF/无纯分离模式）

全部引已有深研（14 路、REPORT.md），本路未跑模型、无新实测。

| 项 | MOSS-Transcribe-Diarize 0.9B | dots.scribe-mini |
|---|---|---|
| 纯分离模式 | **无**。默认 prompt 强制每段 `[start][Sxx]text[end]`；官方 "Speaker-Only Transcription" 配方去掉的是时间戳、仍全文本（14 路 §1.3） | **无**。三条官方路径强制每段非空 `text`；`--format rttm`/`--speakers` 只是导出层（REPORT 七问 1） |
| 纯分离做法 | 全量生成后丢 text 取 start/end/speaker | 同左；另注意 speech.cpp 截断时段表整段丢弃（全损失败模式） |
| 文本税 | 税率与 dots 同构（正文 token 为大头，推算）；单价约 1/3（解码器 0.6B vs 2.03B 参数比推算，未计编码器/KV） | 输出 token 约 60%–80% 为文本；约 55%–75% GPU 时间生成不要的文本（08 号推算） |
| 参数/体积 | 0.9B；BF16 1.82GB；社区 Q8 GGUF 987MB、Q4 617MB；Q8 峰值内存第三方约 3.49GB（11s 短片） | 2.35B；BF16 4.70GB；Q8 GGUF 2.33GiB；官方 CPU FP32 仅权重约 9.4GB |
| RTF 证据 | 官方 GPU 单 H100 RTF 0.02–0.06 量级；第三方 CPU 8 线程 RTF 0.55–0.78、M1 CPU 0.50；**1–2 核查不到实测**，推算 RTF 约 1.1–1.7（2 核） | 官方无 CPU RTF；第三方 CPU RTF≈2.12（自研重构、非官方路径）；GPU 推算 0.03–0.10；沙箱实测按 cat哥决定未跑 |
| DER（标 collar/数据集） | 官方**不给 DER**（只给 CER/cpCER/Δcp）；第三方 MS-Bench **12.74%@collar0.5s**（99 条/32.63h/2–14 人）；dots 官方表 NOTSOFAR-1 **9.44%**（160 场，collar 推定 0.25s，见 §0.3） | 官方 **6.26%@collar0.25s**：六双语 split（AMI/AliMeeting/AISHELL-4，2,359 clips，final600）与 NOTSOFAR-1 盲测（160 场）撞数；vLLM BF16 口径，GGUF/CPU DER 官方未测 |
| 中文证据 | AISHELL-4/AliMeeting 官方 cpCER + MS-Bench 以中文为主，三家生成式里最实（14 路 §1.4） | 普通话+英语定位；六 split 含 AliMeeting/AISHELL-4 |
| label/人数 | 人数硬上限官方查不到；MS-Bench 2–14 人零排除为间接证据；无声纹出口 | label 录音内局部编号、无声纹出口、长会议漂移官方自认、推荐 20 分钟段；8+ 人未测 |

复核结论：与 14 路/REPORT 原判定一致，无新证据推翻。两家共同病
（无关文本、文本税、生成式失败模式如幻觉造段/截断丢段）都在；
差别只是 MOSS 税基小约 2.6 倍、DER 证据更弱，dots DER 宣称更强、
体积/RTF 更差。**署名不改变上表任何一行。**

## 5. 训练数据许可残余风险

### 5.1 已知层（公开语料，商用可）

- 两家评估/训练语境反复出现的公开会议语料许可（本路检索核到，
  2026-12-25）：AMI、NOTSOFAR-1 为 CC BY 4.0；AliMeeting、
  AISHELL-4 为 CC BY-SA 4.0。CC BY/BY-SA 均允许商用；BY-SA 的
  ShareAlike 只在 Share Adapted Material 时触发，**训练后权重
  是否构成 Adapted Material 无定论**（01 路 §3.2 同此结论，查不到
  针对权重的原文规定或判例级结论）。这是全行业共同灰区，非两家
  独有。
- dots 示例音频的来源许可（AMI/NOTSOFAR-1 CC BY 4.0、AliMeeting/
  AISHELL-4 CC BY-SA 4.0）有第三方 Space 逐条标注，与语料官方
  许可一致——但那是示例音频层，不等于训练数据全清单。

### 5.2 未知层（残余风险本体）

- **MOSS**：技术报告称训练于 "71.5k hours of speech from public
  corpora and in-house data"（第三方转述 arXiv:2601.01554，本路
  未打开报告全文逐项核对）；in-house 部分（播客/影视等）构成与
  授权链官方未披露（14 路 §1.2：查不到）。骨干 "Qwen3-0.6B style"、
  编码器 "Whisper-Medium configuration" 是自训还是继承权重、
  继承链许可官方未写明（查不到）——若继承 Whisper（MIT）/Qwen
  （Apache-2.0）权重，链条本身宽松，但官方未确认，不能按已确认记。
- **dots**：训练/蒸馏数据（含合成数据与会议语料）许可与授权链
  官方未公开披露（research/13 未核实项 4）；人数直方图、重叠率、
  语言比、蒸馏细节查不到（REPORT）。基座/教师权重链干净（§2.2），
  数据链是唯一缺口。
- **Apache-2.0 不兜底**：§7 AS IS + 无担保，发布者只授权其有权
  授权的权利；若训练数据含无权商用的成分，风险在使用者侧，
  页脚署名对训练数据权利人更不构成任何履行（署名对象是模型
  发布者，不是数据权利人）。
- **量级判断**【推断】：两家均为正规机构以 Apache-2.0 公开发布、
  无 NC 声明、无权利人公开异议见于本路检索；残余风险属「未披露
  故不可核实」，不是「已发现侵权」。与 CN-Celeb 禁商用、VoxCeleb
  版权归原视频主那类**已确诊**的数据雷（01 路 §0.3 引 03 路）
  不是同一等级。法务尽调动作：上线前保存核查当日 LICENSE/模型卡
  快照；如走大客户私有化，向发布方索取训练数据说明。

## 6. 署名意愿是否改变选型判定

**不改变。** 理由三条：

1. **许可从来不是这两家的拦路项。** 此前判定（dots 观望不接主线、
   MOSS 观望列生成式第一备选）全部基于纯分离代价：无关文本模式、
   文本税 55%–75%（dots）/税率同构（MOSS）、体积为纯分离管线
   20–80 倍、1–2 核 RTF 无过关实测。署名意愿对这四项零作用。
2. **署名在这两家身上是超额履行，不是解锁钥匙。** Apache-2.0 纯
   SaaS 连署名都不欠；cat哥的意愿真正解锁的是 CC-BY 系
   （pyannote community-1、Sortformer v2 等，署名即合规）——那是
   其他几路的题目。把署名预算花在 Apache 生成式上，买不到增量。
3. **残余风险也不因署名下降。** 训练数据未披露（§5.2）、生成式
   失败模式（幻觉造段/截断丢段）、label 漂移、无声纹出口，
   均与署名无关。

维持原判定与触发条件（引 14 路 §1.6 / REPORT 七问 7）：

- **MOSS：观望，生成式第一备选。** 复测触发：2 核真机 Q5/Q8 GGUF
  长音频（≥10 分钟多人中文）RTF ≤0.5 且 DER 不劣于 BF16 口径
  2pp 以上；或部署标尺放宽到 4 核+/GPU 旁路且业务确需重叠双出。
- **dots-mini：观望，不接生产主线**，只保留离线对照 + 高价值重叠
  场景旁路资格。跟进触发：重叠占比高 + 同口径 DER 领先 ≥3pp +
  长会议为主（GPU 旁路前提）。
- 两家任一将来进旁路，§3 页脚/固定页文案直接启用；转分发则按
  §1 随包附 LICENSE + 修改声明（量化须注明）。

一句话：**Apache 生成式是「许可满分、纯分离代价不及格」；cat哥
愿意署名，解决的是 CC-BY 系的题，不是这两家的题。**

## 7. 查不到 / 未核实清单

1. MOSS 官方 DER（任何 collar）、DER 分解、人数上限：查不到
   （dots 表 9.44% 为竞品官方表转引，collar 未复述）。
2. MOSS 训练数据逐项构成与授权、骨干/编码器权重继承链：查不到；
   71.5k 小时为第三方转述技术报告，未逐项核全文。
3. dots "attribution and modifications" 明细页原文、HF 仓文件清单、
   ModelScope 许可字段：未核实（沿 research/13）。
4. 两家上游版权年份行原文：查不到，文案未虚构。
5. 两家 1–2 核 CPU 长音频 RTF、量化后 DER：查不到实测（dots 沙箱
   实测按 cat哥决定不跑；MOSS 只有多线程桌面数）。
6. 空文本/grammar 逼空生成的可行性与 DER 影响：两家均零实测，
   查不到。
7. 训练后权重是否构成 CC BY-SA Adapted Material：无定论，查不到。

## 来源（2026-12-25 访问/检索；已有深研为仓内引用）

- Apache-2.0 原文：https://www.apache.org/licenses/LICENSE-2.0
- MOSS 代码仓：https://github.com/OpenMOSS/MOSS-Transcribe-Diarize
- MOSS 权重卡：https://huggingface.co/OpenMOSS-Team/MOSS-Transcribe-Diarize
  ；镜像 https://huggingface.co/itazap/MOSS-Transcribe-Diarize-HF/blob/main/README.md
- MOSS 社区量化包（NOTICE 链条示例）：
  https://huggingface.co/handy-computer/moss-transcribe-diarize-gguf/blob/main/README.md ；
  https://huggingface.co/OpenASR/moss-transcribe-diarize
- dots 代码仓：https://github.com/studio-dots-ai/dots.scribe
- dots-mini 权重卡：https://huggingface.co/dots-studio/dots.scribe-mini
- 语料许可（AMI/NOTSOFAR-1 CC BY 4.0、AliMeeting/AISHELL-4
  CC BY-SA 4.0）：https://huggingface.co/spaces/hugging-apps/dots-scribe-mini
  （示例音频 credits 表）；https://www.spirelight.ai/guides/meeting-speech-datasets
- 仓内：`../14-generative-newcomers.md`、`../../REPORT.md`、
  `../../research/13-license-brief.md`、`01-license-taxonomy.md`
