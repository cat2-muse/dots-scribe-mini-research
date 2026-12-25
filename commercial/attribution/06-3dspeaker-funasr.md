# 06 3D-Speaker / FunASR 权重许可闭环（署名即可商用 · 纯说话人分离）

> 路次：署名即可商用深研第 06 路。前提：cat哥愿意页脚署名；只拼**纯说话人分离**（不要文本），不捆 ASR。
> 核查日期：2026-12-25。纯桌面，未跑模型、未下权重、未做 git。复核引用 `../01-3dspeaker.md`、`../02-funasr.md`、`../03-embedding.md`，并本路直读官方原文复核（见下 URL+日期）。
> 证据分级：**【官方原文】**本路直读仓库/LICENSE/官方卡；**【官方卡转述】**ModelScope 官方页本路抓取报错、经 API/镜像转述卡面字段；**【第三方】**镜像/清单/博客；**【推断】**逻辑推导。查不到写查不到。
> 纪律：代码与权重分开；DER 标口径；页脚署名 ≠ 许可全部义务（Apache/MIT 还要求随附许可文本/保留声明，见 §5）。

## 结论先行

1. **能拼、且署名后商用闭环的最小纯分离管线是：FSMN-VAD（Apache-2.0 卡面）+ CAM++ zh_en advanced（Apache-2.0 卡面转述）+ 谱聚类代码（3D-Speaker Apache-2.0 / FunASR MIT，二选一实现）**。三件均无 NC、无「仅研究」字样；cat哥页脚署名 + 产品内附 LICENSE/NOTICE，即满足 Apache-2.0 的再分发条件（§4 原文：给收受人一份许可、保留版权/归属声明、改动须标注）。这是本路唯一给「绿灯」的拼法。
2. **ERes2NetV2 / ERes2Net（Huge）暂不给绿灯，属「大概率 Apache、但未闭环」。** 代码仓 Apache-2.0 已直读；权重卡许可本路仍未直读到 ModelScope 原卡——只有第三方转述 API 字段为 Apache-2.0，且有第三方合规清单明确写「模型卡未声明明确权重许可、商用发布阻塞」。在直读原卡并存档快照之前，不要把 ERes2NetV2 写进商用默认档；CAM++ 先行、ERes2NetV2 作待核挑战者（与 03 路排序一致）。
3. **开重叠检测 = 引入 pyannote/segmentation-3.0（MIT、HF gated）**。许可本身可商用、署名保留版权即可；摩擦在下载渠道（须接受 user conditions + token），不在商用权。不开重叠则完全不涉及它，但精度代价巨大（见 DER 口径节：官方 w/o Overlap 中文会议 23.04%/32.79% vs w/ 10.30%/19.73%，口径未声明）。**合法性结论：带它也合法，前提是权重来源走正规接受条件下载并固化、页脚/NOTICE 写明 MIT 与版权方；不要用来源不明的 ungated 镜像冒充授权链。**
4. **FunASR 的署名义务只在「模型卡链接 FunASR Model License v1.1」时触发**（官方 README 原文，§3）。纯分离三件套的卡面标的是 Apache-2.0、未见链接 v1.1，故 v1.1 的「必须注明出处以及作者信息，并保留相关模型名称」对三件套**不构成强制义务**；但页脚自愿署名同时满足它，等于双保险。一旦捆 SenseVoiceSmall/Paraformer 等 ASR 权重，v1.1 立即适用：署名+保留模型名是硬条件，且 §3「仅作为参考和学习使用」措辞的商用边界至今**无许可方最终确认**（issue #334 状态更新 2026-09-22 明说早期回复不是最终确认）——纯分离路线正好绕开这一灰区，**不要为了省事把 ASR 权重捆进来**。
5. **打包管线 `iic/speech_campplus_speaker-diarization_common` 不推荐整包商用**：卡面转述 Apache-2.0，但包内含视觉模型（人脸/ASD，01 路核到约 326–347MB 多模态包），逐文件许可未核。纯音频自拼三件套，许可面比整包干净。

## 1. 逐件许可闭环表（代码 / 权重分开）

| # | 件 | 类型 | 许可 | 证据等级 | 商用判定 |
|---|---|---|---|---|---|
| 1 | 3D-Speaker 代码（speakerlab、分离 recipe、谱聚类实现） | 代码 | Apache-2.0 | 【官方原文】LICENSE 全文+README License 节直读 | ✅ 署名/保留声明可商用 |
| 2 | FunASR 代码（AutoModel、ClusterBackend 谱聚类/UMAP+HDBSCAN） | 代码 | MIT | 【官方原文】README License 节+仓库 License: MIT 直读 | ✅ 保留版权与许可声明可商用 |
| 3 | CAM++ zh_en advanced `iic/speech_campplus_sv_zh_en_16k-common_advanced`（默认 embedding，192 维，.pt 28,044,640 B） | 权重 | Apache License 2.0（卡面字段） | 【官方卡转述】ModelScope API `Data.License == "Apache License 2.0"` 第三方 2026-12-21 核；本路直开官方页报错未读到卡面 | ✅（附存档动作，见 §6） |
| 4 | CAM++ zh-cn `iic/speech_campplus_sv_zh-cn_16k-common`（FunASR `cam++` 别名指向，200k 说话人） | 权重 | Apache License 2.0（卡面字段） | 【官方卡转述+官方 HF 卡】HF 官方 `funasr/campplus` 卡 `license: apache-2.0` 直读；ModelScope 卡字段第三方转述 Apache-2.0，且仓库内无独立 LICENSE 文件（第三方核） | ✅（附存档动作） |
| 5 | FSMN-VAD PyTorch `iic/speech_fsmn_vad_zh-cn-16k-common-pytorch` v2.0.4 | 权重 | Apache License 2.0（卡面字段 `license : Apache License 2.0`） | 【官方卡转述】镜像的官方卡 README 字段原文+第三方清单；HF 官方 `funasr/fsmn-vad` 卡 `license: apache-2.0` 直读 | ✅（附存档动作） |
| 6 | FSMN-VAD ONNX `iic/speech_fsmn_vad_zh-cn-16k-common-onnx`（量化约 0.51MB） | 权重 | Apache License 2.0 | 【官方卡转述】ModelScope 检索摘要 `License: Apache License 2.0`+镜像声明 | ✅（附存档动作） |
| 7 | ERes2NetV2 `iic/speech_eres2netv2_sv_zh-cn_16k-common`（17.8M，ONNX 约 71MB） | 权重 | 转述 Apache-2.0，**原卡未直读** | 【第三方冲突】API 转述 Apache-2.0 vs 合规清单「卡未声明明确权重许可、发布阻塞」 | ⚠️ 未闭环，暂不商用默认 |
| 8 | ERes2Net Huge `iic/speech_eres2net_sv_zh-cn_16k-common`（55.16M，recipe 注释可换项） | 权重 | 转述 Apache License 2.0，**原卡未直读**；仓库内无 LICENSE 文件（第三方核） | 【第三方】 | ⚠️ 未闭环 |
| 9 | 谱聚类算法本身（余弦矩阵+eigengap 定数+k-means） | 算法/代码 | 随实现仓：3D-Speaker Apache-2.0（源自 SpeechBrain 实现，SpeechBrain 亦 Apache-2.0）；FunASR 实现随 MIT | 【官方原文】Acknowledge 节列 Speechbrain 等第三方组件 | ✅ 保留上游声明 |
| 10 | pyannote/segmentation-3.0（可选重叠检测，约 1.5M，5,905,440 B） | 权重 | MIT，HF gated | 【官方卡转述】卡字段 `license: mit`+gated 提示原文经镜像核；LICENSE 为 MIT、Copyright (c) 2023 CNRS（第三方转述，年份另有 2022 说法，查不到官方直读） | ✅ 可商用；下载须接受条件 |
| 11 | 打包管线 `iic/speech_campplus_speaker-diarization_common` | 权重包 | 卡面转述 Apache License 2.0 | 【官方卡转述】镜像的官方卡原文；包内视觉文件逐件许可未核 | ⚠️ 不整包用 |
| 12 | ASR 权重 SenseVoiceSmall / Paraformer / ct-punc 等（纯分离不需要） | 权重 | FunASR Model License v1.1（卡链接时） | 【官方原文】MODEL_LICENSE 全文直读 | ⚠️ 署名可商用说法未最终确认；纯分离避开 |

训练数据权利链（所有 200k 说话人权重共通）：官方未公开构成与授权链，查不到（03 路）。Apache-2.0 声明覆盖权重分发本身；数据层风险属「声明干净、链条未核实」，本文不作法务裁定，页脚署名不消除此项。

## 2. 原文证据（URL + 访问日期 2026-12-25）

### 2.1 3D-Speaker 代码 Apache-2.0【官方原文直读】

- LICENSE 全文：https://raw.githubusercontent.com/modelscope/3D-Speaker/main/LICENSE
  开头原文：「Apache License / Version 2.0, January 2004 / http://www.apache.org/licenses/」
  §4 再分发条件原文要点（本路直读）：(a)「You must give any other recipients of the Work or Derivative Works a copy of this License」；(b) 改动文件须带显著标注；(c)「You must retain … all copyright, patent, trademark, and attribution notices」；(d) 若含 NOTICE 文件，衍生分发须在 NOTICE/源码文档/展示处包含其归属声明。§6 商标不授权（页脚写模型名作出处说明属合理描述来源，非商标使用，【推断】）。
- README：https://github.com/modelscope/3D-Speaker （commit 065629c）
  License 节原文：「3D-Speaker is released under the Apache License 2.0.」
  Acknowledge 节原文：「3D-Speaker contains third-party components and code modified from some open-source repos, including: Speechbrain, Wespeaker, D-TDNN, DINO, Vicreg, TalkNet-ASD, Ultra-Light-Fast-Generic-Face-Detector-1MB, pyannote.audio」——再分发谱聚类等改编代码时保留此声明链。

### 2.2 FunASR 代码 MIT + 权重分开【官方原文直读】

- https://github.com/modelscope/FunASR （仓库 License: MIT License；README License 节）
  原文：「FunASR toolkit source code in this repository: MIT License. Pretrained model weights are licensed separately. Check the license shown on each model card; when a model card links to the FunASR Model Open Source License Agreement, those terms apply.」
  **这一句是全闭环的钥匙**：权重看各卡；只有卡链接 v1.1 时 v1.1 才适用。CAM++/FSMN-VAD 卡标 Apache-2.0 且未见 v1.1 链接（本路核查范围内），故按 Apache-2.0 处理；官方对「FSMN-VAD 究竟 Apache 还是 v1.1」的单独裁决查不到，但按 README 自定规则，卡面 Apache 即为适用许可，01 路的并存疑问由此收敛为「以卡面为准+署名双保险」。

### 2.3 权重卡面字段【官方卡转述 / 官方 HF 卡直读】

- CAM++ zh_en advanced：官方页 https://www.modelscope.cn/models/iic/speech_campplus_sv_zh_en_16k-common_advanced 本路直开返回 Error（仅见描述与 Updated: 2024-06-24），卡面许可字段**本路未直读**。转述证据：第三方核验「Weight license declaration: Apache License 2.0 (ModelScope API Data.License == "Apache License 2.0", verified 2026-12-21)」，权重 `campplus_cn_en_common.pt` 28,044,640 字节，https://huggingface.co/En3a/meeting-copilot-diar-campplus （2026-12-25 访问）。
- CAM++（FunASR 官方 HF 卡）：https://huggingface.co/funasr/campplus/blob/main/README.md 元数据原文「license: apache-2.0」（2026-12-25 访问，页面抓取 2026-11-22）。注：此卡对应 FunASR 生态 CAM++，与 zh_en advanced 是否同一 checkpoint 卡面未声明，不混同；两者许可字段同为 Apache-2.0。
- FSMN-VAD（FunASR 官方 HF 卡）：https://huggingface.co/funasr/fsmn-vad/blob/main/README.md 元数据原文「license: apache-2.0」（2026-12-25 访问）。ModelScope PyTorch 卡字段原文经镜像核：「license : Apache License 2.0」「model_revision : v2.0.4」，https://developer.sourcefind.cn/codes/shihm/speech_fsmn_vad_zh-cn-16k-common-pytorch_transformers/-/commit/71a549538827d31c9e35dd2a300f59d60463677e 。ONNX 卡检索摘要原文「License: Apache License 2.0」，https://modelscope.cn/models/iic/speech_fsmn_vad_zh-cn-16k-common-onnx/tree/a158155ef9e81f405c052f40b6d1ad43b87e6215 。
- ERes2NetV2：转述 Apache-2.0 的证据为第三方 ModelScope API 实测表（2026-11-05，`iic/speech_eres2netv2_sv_zh-cn_16k-common` License Apache-2.0）https://xuqi2024.github.io/2026/11/05/2026-11-05-audio-25-speaker-diarization-three-ways/ ；冲突证据为第三方合规清单原文大意「Project and published ModelScope model license: Apache License 2.0 … Release status: blocked. The model card does not currently declare an explicit weight license.」https://github.com/reshuibuduo/tmcra/blob/HEAD/05-tmcra-mobile/THIRD_PARTY_NOTICES.md 。两说并存、无原卡直读 ⇒ 未闭环。
- ERes2Net Huge：卡面授权 Apache License 2.0 经第三方转述 https://www.proginn.com/w/1544208 ；无原卡直读 ⇒ 未闭环。镜像站标 `license: other` 是镜像字段、非上游声明，不采信（01/03 路同判）。
- 打包管线：镜像的官方卡原文「license: Apache License 2.0」「model_revision: v1.0.0」「inferencespec: cpu: 8」，https://huggingface.co/even-even-reveal/speech_campplus_speaker-diarization_common ；包内视觉文件许可未核。
- segmentation-3.0：镜像的官方卡原文「license: mit」及 gated 提示「Though this model uses MIT license and will always remain open-source, we will occasionally email you about premium models…」并要求 Accept user conditions + token，https://aiseedbank.org/models/pyannote_segmentation-3.0/ 。

## 3. FunASR 署名要求原文（v1.1）【官方原文直读】

来源：https://github.com/modelscope/FunASR/blob/main/MODEL_LICENSE （2026-12-25 直读全文；Version: 1.1，Terms revised on 2024-11-20）

关键条原文（中英双版同文件）：
- 定义：「[FunASR 软件]指 FunASR 开源模型权重及其衍生品，包括 Finetune 后的模型」
- §2.1：「您可以在遵守本协议的前提下，自由地使用、复制、修改和分享[FunASR 软件]。」/ "You are free to use, copy, modify, and share [FunASR Software] under the terms of this agreement."
- **§2.2 署名（核心）**：「您在使用、复制、修改和分享[FunASR 软件]时，必须注明出处以及作者信息，并保留[FunASR 软件]中相关模型名称。」/ "you must attribute the source and author information and retain relevant model names in [FunASR Software]."
- §3：「[FunASR 软件]仅作为参考和学习使用，不对您使用或修改[FunASR 软件]造成的任何直接或间接损失承担任何责任。」全文无「禁止商用/非商业」字样（本路直读确认）。
- §4.2 无端诋毁视为自动放弃全部许可；§5 违规自动终止；§6 协议可修订、继续使用即接受；§7 适用法律为占位符「[国家/地区]」。

商用边界状态【官方 issue】：https://github.com/QwenAudio/SenseVoice/issues/334
维护者早期回复称 §3 是免责声明、商用允许（须署名，示例写法 "SenseVoiceSmall by FunASR/FunAudioLLM" 并链接模型卡与协议）；但状态更新（2026-09-22）原文大意：该回复「不是许可方的最终确认」，issue 仍 open 等许可方/核心维护者确认。**判定：v1.1 权重「署名即可商用」目前是维护者口径、非许可方落槌；纯分离三件套不触发 v1.1，不受此未决项影响。** 若将来捆 ASR，页脚须按 §2.2 写全模型名+出处+作者，并自担 §3/§6 风险或等官方确认。

Apache-2.0 / MIT 本身**不要求页脚署名**：Apache 要求再分发时附许可副本、保留版权/归属声明、标注改动、（如有）复现 NOTICE；MIT 要求版权声明与许可声明随副本/实质部分保留。cat哥页脚署名是自愿的、且正好覆盖 v1.1 式要求与用户可见归属，但**不能替代**产品内随附 LICENSE 全文与 NOTICE（见 §5 模板的「页脚短版+关于页长版」双层设计）。

## 4. DER 口径（引用时必须连口径）

3D-Speaker 官方表（https://github.com/modelscope/3D-Speaker ，2026-12-25 直读；配方表含 w/o 列，01 路核）：
Aishell-4 10.30%、Alimeeting 19.73%、AMI_SDM 21.76%、VoxConverse 11.75%（均为 w/ Overlap，即含 segmentation-3.0 合体）；w/o Overlap 为 23.04%/32.79%/35.76%/12.09%。
口径：官方表**未声明** collar、是否计重叠、是否给 oracle 人数、split/channel；评分脚本默认 collar=0、计重叠（01 路源码核），但官方未明说表格由此生成。引用 10.30% 必须连「w/ Overlap 合体、口径未声明」一起引用，不得安到 FunASR 句级标注（其 DER 官方查不到，02 路）或不开重叠的纯三件套上。许可结论与精度结论分开：三件套合法 ≠ 三件套准；不开重叠的精度天花板是选型问题、不是许可问题。

## 5. 页脚文案模板（中英，可直接用）

设计原则：页脚短版满足可见署名（模型名+出处+许可名）；关于/许可证页长版满足 Apache §4/MIT 的随附义务。方括号为替换项；不开重叠则删 pyannote 行；不捆 ASR 则删 SenseVoice 行。

### 5.1 页脚短版（中文）

> 说话人分离由开源模型驱动：CAM++（3D-Speaker，阿里巴巴达摩院/通义实验室，Apache License 2.0）、FSMN-VAD（FunASR，阿里巴巴集团，Apache License 2.0）[、pyannote/segmentation-3.0（pyannote.audio，MIT License）]。模型名称与出处保留归原作者所有，本产品与上述项目无隶属或背书关系。完整许可见「关于 / 开源许可」。

### 5.2 页脚短版（English）

> Speaker diarization powered by open-source models: CAM++ (3D-Speaker, Alibaba DAMO Academy / Tongyi Lab, Apache License 2.0), FSMN-VAD (FunASR, Alibaba Group, Apache License 2.0)[, pyannote/segmentation-3.0 (pyannote.audio, MIT License)]. Model names and attribution remain with their original authors; this product is not affiliated with or endorsed by the above projects. See "About / Open-Source Licenses" for full texts.

### 5.3 关于/开源许可页长版（中文，逐件）

> **CAM++ 说话人嵌入模型**（`iic/speech_campplus_sv_zh_en_16k-common_advanced`）——出自 3D-Speaker 项目（阿里巴巴达摩院/通义实验室），经 ModelScope 发布，依 Apache License 2.0 使用。项目：https://github.com/modelscope/3D-Speaker ；模型卡：https://www.modelscope.cn/models/iic/speech_campplus_sv_zh_en_16k-common_advanced 。[如做格式转换/量化，注明：本产品所用为其 ONNX 转换/量化版本，权重未重新训练。]
> **FSMN-VAD 语音活动检测模型**（`iic/speech_fsmn_vad_zh-cn-16k-common-pytorch` / `-onnx`）——出自 FunASR（阿里巴巴集团），依模型卡声明的 Apache License 2.0 使用。项目：https://github.com/modelscope/FunASR 。
> **谱聚类与分离编排代码**——基于 3D-Speaker（Apache License 2.0，含源自 SpeechBrain 等上游组件的改编，声明见上游 Acknowledge）[或：基于 FunASR（MIT License）] 实现，改动已在源码/NOTICE 中标注。
> [**pyannote/segmentation-3.0**——pyannote.audio 项目，MIT License，Copyright (c) CNRS（年份以随附 LICENSE 原文为准）；经 Hugging Face 接受用户条件后获取。]
> Apache License 2.0 与 MIT License 全文随本产品附于 [licenses/ 目录或本页下方]。上述模型与代码按「原样」提供，不附带任何担保。

### 5.4 About / Licenses long form (English)

> **CAM++ speaker embedding model** (`iic/speech_campplus_sv_zh_en_16k-common_advanced`) by the 3D-Speaker project (Alibaba DAMO Academy / Tongyi Lab), distributed via ModelScope, used under the Apache License 2.0. Project: https://github.com/modelscope/3D-Speaker . [If converted/quantized: shipped as an ONNX conversion/quantized build; weights were not retrained.]
> **FSMN-VAD voice activity detection model** (`iic/speech_fsmn_vad_zh-cn-16k-common-pytorch` / `-onnx`) by FunASR (Alibaba Group), used under the Apache License 2.0 as declared on its model card. Project: https://github.com/modelscope/FunASR .
> **Spectral clustering / diarization orchestration** based on 3D-Speaker (Apache License 2.0; includes components adapted from SpeechBrain and other upstream projects as acknowledged upstream) [or: based on FunASR (MIT License)]; modifications are noted in source/NOTICE.
> [**pyannote/segmentation-3.0** by the pyannote.audio project, MIT License, Copyright (c) CNRS (year as in the bundled LICENSE); obtained from Hugging Face after accepting its user conditions.]
> Full texts of the Apache License 2.0 and MIT License are bundled with this product at [licenses/ or below]. The above models and code are provided "AS IS", without warranty.

### 5.5 若将来捆 ASR（v1.1 触发时追加，勿提前写）

> 中文：**SenseVoiceSmall**——FunASR / FunAudioLLM（阿里巴巴集团），依《FunASR 模型开源协议》v1.1 使用；出处与作者信息及模型名称按协议第 2.2 条保留。协议：https://github.com/modelscope/FunASR/blob/main/MODEL_LICENSE 。
> English: **SenseVoiceSmall** by FunASR / FunAudioLLM (Alibaba Group), used under the FunASR Model Open Source License Agreement v1.1; source, author information and the model name are retained per Section 2.2.

## 6. 拼成纯分离管线的合法性结论（三种拼法）

| 拼法 | 构成 | 合法性 | 条件 |
|---|---|---|---|
| A. 纯三件套（推荐基线） | FSMN-VAD + CAM++ zh_en advanced + 谱聚类（3D-Speaker 或 FunASR 实现） | ✅ 署名+随附许可即可商用 | 页脚短版+关于页长版+附 Apache/MIT 全文；存档三件模型卡快照（见下）；标注自研改动 |
| B. A + 重叠检测 | A + pyannote/segmentation-3.0 | ✅ 可商用 | 同 A，外加：正规接受 HF 条件下载、固化权重、NOTICE 写 MIT+版权方；精度引用连 w/ Overlap 口径 |
| C. 换 ERes2NetV2/Huge 或整包 diarization_common | 以未闭环权重替换 CAM++ / 整包拉取 | ⚠️ 暂缓 | 先直读 ModelScope 原卡许可字段并存档（或取得官方书面确认）再商用；整包须逐文件核视觉模型许可 |

上线前存档清单（把「转述级」升为「闭环级」的唯一动作，纯桌面可做）：
1. 在能打开 ModelScope 的环境直读三件套原卡，截图/保存含 `license: Apache License 2.0` 字段的卡面与下载 revision/commit、权重文件哈希，随产品合规档案保存（权重仓库内多无独立 LICENSE 文件，卡面快照就是证据）。
2. 产品内附 Apache-2.0 全文（3D-Speaker LICENSE 原文）、MIT 全文（FunASR 代码/segmentation-3.0，如适用）、NOTICE（模型名、出处、转换/量化标注）。
3. 页脚上线 §5.1/5.2 二选一（中英站各用对应版），关于页上线长版；不写「官方合作/背书」类措辞（Apache §6 商标不授权）。
4. 若用第三方 ONNX 转换权重（如 sherpa 导出），另核转换者声明并保留其 NOTICE；许可仍以原始权重卡面为准，不因转换改变。

## 硬伤与未核实项

1. CAM++ advanced / FSMN-VAD 的 ModelScope 原卡本路未直读（官方页报错），现为 API/镜像转述+官方 HF 卡旁证；证据强度足够选型、不足以免存档动作——上线前必须直读存档（§6 清单 1）。
2. ERes2NetV2 / ERes2Net Huge 权重许可未闭环（转述冲突、无原卡直读）；在闭环前商用默认档只能用 CAM++。
3. 200k 说话人训练数据构成与授权链官方未公开，查不到；Apache 声明不等于数据权利链已核实。
4. FunASR v1.1 商用边界无许可方最终确认（issue #334，2026-09-22 状态）；纯分离避开，捆 ASR 即自担风险。v1.1 §6 可修订条款意味着将来条款可能变化，捆 ASR 时需持续盯官方仓库。
5. segmentation-3.0 版权年份（2022/2023）第三方说法不一、官方 LICENSE 本路未直读（gated）；NOTICE 以实际下载包内 LICENSE 原文为准，模板已留活口。
6. 打包管线内视觉模型逐文件许可未核；ct-punc 等标点权重许可本路未核（纯分离不需要，未查）。
7. 本路为许可文本核查，非法律意见；商用发布前建议法务过一遍存档快照与 NOTICE。
