# 12 NeMo MSDD/TitaNet 级联管线：商用纯说话人分离选型核查

核查日期：2026-12-25。约束：商用硬门槛、中文为主、Serverless 约 1–2 核、无 GPU。本文只核公开一手页面（NVIDIA NGC 模型卡、NeMo 官方文档、NVIDIA 官方 Hugging Face 模型卡、NeMo 仓库 LICENSE），未跑模型、未下权重。

## 结论先行

**判定：出局（按商用硬门槛）。但出局原因不是已证实的 CC-BY-NC——没有在任何一手页面上找到 MSDD/TitaNet 级联权重标 CC-BY-NC；真正的死因是核心权重 `diar_msdd_telephonic`（及旧版 `vad_multilingual_marblenet`）只有一句“受 NGC TERMS OF USE 约束”，模型卡上没有任何明确的商用授权语句，而能查到的 NGC 条款文本把执行环境限定在带 NVIDIA GPU 的机器、且禁止把 NGC 作为产品/服务提供给第三方。这与“无 GPU 的 Serverless 商用服务”正面冲突。硬门槛下，未证明可商用 = 不可商用。**

分项速览：

| 组件 | 一手许可原文要点 | 商用判定 |
|---|---|---|
| NeMo 框架代码 | Apache License 2.0 | ✅ 可商用 |
| `titanet_large`（HF 版 `speakerverification_en_titanet_large`） | `license: cc-by-4.0`；NGC 版称受 NeMo Toolkit 许可（即 Apache-2.0） | ✅ 可商用（需署名） |
| `ecapa_tdnn`（备选 embedding） | NGC 卡：受 NeMo Toolkit 许可 | ✅ 同上 |
| `vad_multilingual_marblenet`（管线默认旧版 VAD） | 仅“NGC TERMS OF USE” | ❌ 无明确商用授权 |
| `Frame_VAD_Multilingual_MarbleNet_v2.0`（新版 VAD，可替换） | “This model is ready for commercial use.” + NVIDIA Open Model License Agreement | ✅ 可商用（带 NVIDIA 自有条款条件） |
| `diar_msdd_telephonic`（MSDD 本体，内含一份 TitaNet-L） | 仅“NGC TERMS OF USE”，无商用语句 | ❌ **整条管线的瓶颈，出局点** |

其他维度一句话：官方 DER 只在英文电话语料、oracle VAD 口径下给出（CH109 fair 口径 3.52%、full 口径 9.86%），中文 DER 官方查不到；默认配置 2–8 人、超过 5 人不估重叠；部署要拖整个 NeMo+PyTorch，官方明说 CPU 推理“possible but slow”、GPU 推荐，与 1–2 核 Serverless 冷启动不合拍；代际上它已被 Sortformer→Nemotron-3-Diarization 取代，后者明确可商用、8 人——真要 NVIDIA 路线应直接看新一代（其他分区覆盖），没有理由为旧级联背许可风险。

“CC-BY-NC”疑似来源也已定位：那是下一代 **Sortformer v1**（`diar_sortformer_4spk-v1`，HF 元数据 `license: cc-by-nc-4.0`），不是 MSDD。网上确有第三方报告把 MSDD 也写成 CC-BY-NC-4.0，但与一手模型卡对不上，应视为张冠李戴（见证据 §2.5）。

## 证据

### 1. 管线构成

NeMo 官方文档把说话人分离分成两类：端到端 Sortformer 与级联（Cascaded）管线，后者即本分区对象：

> "2. **Cascaded (Pipelined) Speaker Diarization:** Clustering diarizer with Multi-Scale Diarization Decoder (MSDD) The speaker diarization pipeline in NeMo Speech AI involves the use of the MarbleNet model for Voice Activity Detection (VAD), the TitaNet model for speaker embedding extraction, and the Multi-Scale Diarization Decoder for neural diarization"
> — https://docs.nvidia.com/nemo-framework/user-guide/25.11/nemotoolkit/asr/speaker_diarization/models.html （2026-12-25 查）

数据流（同页）：多尺度切分（窗长 1.5/1.25/1.0/0.75/0.5s）→ TitaNet 对每个尺度抽 embedding → 聚类（NMESC 谱聚类）给初始标签 → MSDD 用簇平均 embedding 与各尺度 embedding 做余弦相似度、CNN 动态加权各尺度 → 序列模型输出每人标签概率。默认时间分辨率 0.25s。

官方 checkpoint 清单（级联管线全部权重）：
https://docs.nvidia.com/nemo-framework/user-guide/26.02/nemotoolkit/asr/speaker_diarization/results.html （2026-12-25 查）

| Model Name | 类 | 角色 |
|---|---|---|
| `vad_multilingual_marblenet` | EncDecClassificationModel | VAD（默认） |
| `vad_marblenet` / `vad_telephony_marblenet` | EncDecClassificationModel | VAD 备选 |
| `titanet_large` | EncDecSpeakerLabelModel | embedding（默认，192 维） |
| `ecapa_tdnn` | EncDecSpeakerLabelModel | embedding 备选 |
| `diar_msdd_telephonic` | EncDecDiarLabelModel | MSDD 神经解码器（唯一 MSDD 预训练权重） |

注意 `diar_msdd_telephonic` checkpoint 内含两个模型：

> "The checkpoint contains two different models: pretrained TitaNet-L (around 25.3M parameters) and MSDD (around 5.8M parameters)."
> — https://catalog.ngc.nvidia.com/orgs/nvidia/nemo/models/diar_msdd_telephonic/- （2026-12-25 查）

即 MSDD 权重与一份 TitaNet-L 打包在同一个 .nemo 文件里，许可上不可拆分看待——整包受该卡的许可语句约束。训练数据为 Fisher Corpus 10,000 sessions、约 1500h（英文电话语音）；模型卡 Limitations 明说：

> "Since this model is only trained on telephonic speech, diarization performance on other acoustic conditions might show a degraded performance compared to telephonic speech."
> — 同上

### 2. 许可逐个核（原文）

#### 2.1 NeMo 框架代码：Apache-2.0 ✅

仓库 LICENSE 文件头：

> "Copyright (c) 2019-2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved. Apache License Version 2.0, January 2004"
> — https://github.com/NVIDIA/NeMo/blob/main/LICENSE （2026-12-25 查）

代码（含聚类、MSDD 结构实现、推理脚本）可商用。**但代码许可不覆盖权重**，权重逐个看模型卡——这正是本管线的坑。

#### 2.2 `titanet_large`：CC-BY-4.0（HF）/ NeMo 许可（NGC）✅

NGC 卡原文：

> "License to use this model is covered by the license of the NeMo Toolkit [2]. By downloading the public and release version of the model, you accept the terms and conditions of this license."
> — https://catalog.ngc.nvidia.com/orgs/nvidia/nemo/models/titanet_large/- （2026-12-25 查）

NVIDIA 官方 HF 卡（同一模型的 en 版）写得更明确，元数据 `license: cc-by-4.0`，正文：

> "License to use this model is covered by the CC-BY-4.0. By downloading the public and release version of the model, you accept the terms and conditions of the CC-BY-4.0 license."
> — https://huggingface.co/nvidia/speakerverification_en_titanet_large/blob/main/README.md （2026-12-25 查）

CC-BY-4.0 允许商用、改作、再分发，条件是署名。备选 `ecapa_tdnn` 的 NGC 卡是同一句“covered by the license of the NeMo Toolkit”（https://catalog.ngc.nvidia.com/orgs/nvidia/nemo/models/ecapa_tdnn/- ，2026-12-25 查），即 Apache-2.0 口径。**embedding 这一环是干净的**，这也是 sherpa-onnx 等生态敢打包 TitaNet ONNX 的原因。

#### 2.3 `vad_multilingual_marblenet`（默认旧版）：仅 NGC TERMS OF USE ❌

> "License to use this model is covered by the NGC TERMS OF USE unless another License/Terms Of Use/EULA is clearly specified. By downloading the public and release version of the model, you accept the terms and conditions of the NGC TERMS OF USE."
> — https://catalog.ngc.nvidia.com/orgs/nvidia/nemo/models/vad_multilingual_marblenet/-?_lr=1 （2026-12-25 查）

备选 `vad_telephony_marblenet`、`vad_multilingual_frame_marblenet`（NGC 版）是同一句（2026-12-25 查 NGC 搜索结果页逐条核对）。整卡没有任何 “commercial use” 字样。

#### 2.4 `diar_msdd_telephonic`：仅 NGC TERMS OF USE ❌（出局点）

与 2.3 逐字相同的一句：

> "License to use this model is covered by the NGC TERMS OF USE unless another License/Terms Of Use/EULA is clearly specified. By downloading the public and release version of the model, you accept the terms and conditions of the NGC TERMS OF USE."
> — https://catalog.ngc.nvidia.com/orgs/nvidia/nemo/models/diar_msdd_telephonic/- （2026-12-25 查）

该权重在 NVIDIA 官方 HF 账号下查不到对应仓库（无第二份许可声明可援引）；NGC 是唯一官方分发渠道。

**NGC TERMS OF USE 到底说了什么。** 官方条款页 https://ngc.nvidia.com/legal/terms （模型卡链接指向处，2026-12-25 查）为 JS 页面，文本抓取只得到空壳，**现行版全文未能在一手页面核实**。能查到的完整文本是 2019-07-24 版的第三方镜像（HackMD，非官方，仅作旁证）：https://hackmd.io/@chweng/BkcEmclSS （2026-12-25 查）。该版关键条款：

- 授权范围： "NVIDIA grants you a non-exclusive, non-transferable, non-sublicensable license … to access and use the websites ngc.nvidia.com … containerized software, models, model scripts…"，且 Containers and Models 的执行被限定为 "(ii) you may execute Containers and Models in PC and workstation computers having compatible versions of NVIDIA hardware products with Pascal or later NVIDIA GPUs … (iii) you may execute Containers and Models in servers having compatible versions of NVIDIA Tesla or Quadro hardware products with Pascal or later NVIDIA GPUs"；
- 限制条款 §2(e)： "Except as expressly provided in the TOU or the terms associated with Containers and Models, you may not copy, sell, rent, sublicense, transfer, distribute, modify, create derivative works of any portion of NGC … Without limiting the foregoing, except as expressly allowed you may not provision NGC as part of a product or service to third parties."

若现行条款与此版实质一致，则三重冲突：① 无 GPU 的 Serverless 执行不在授权内（限定 NVIDIA GPU 机器）；② 不可转让/不可再许可，权重不能随产品分发；③ 不得作为产品/服务的一部分提供给第三方——商用 API 正是这个形态。即使现行版已放宽，模型卡至今仍无任何明确商用语句，与新一代模型卡形成鲜明对照（见 2.6），在硬门槛下不能靠猜测放行。

#### 2.5 “CC-BY-NC”传闻核查：张冠李戴

- 一手页面中，级联管线五个权重无一标 CC-BY-NC（逐卡见上）。
- 真正标 CC-BY-NC 的是下一代离线 Sortformer v1：HF 元数据 `license: cc-by-nc-4.0`（https://huggingface.co/nvidia/diar_sortformer_4spk-v1/blob/main/README.md ，2026-12-25 查）。
- 第三方报告确有把 MSDD 写成 CC-BY-NC-4.0 的（例：https://deepforgehub.com/speaker-diarization-models-report-2026/ ，2026-12-25 查，其表中 “NeMo MSDD (cascaded) … CC-BY-NC-4.0”，且同表把 Sortformer v2 也写成 CC-BY-NC，与官方卡 CC-BY-4.0 矛盾）。该类二手表格不可靠，不作为判定依据；但它说明社区普遍把这条管线当“许可不干净”处理，商用采用者实际上面临同样的举证困难。

#### 2.6 对照：NVIDIA 新一代模型卡如何写商用授权

- 新版 VAD `Frame_VAD_Multilingual_MarbleNet_v2.0`（HF 官方卡）： "This model is ready for commercial use." + "GOVERNING TERMS: Your use of this model is governed by the NVIDIA Open Model License Agreement."（https://huggingface.co/nvidia/Frame_VAD_Multilingual_MarbleNet_v2.0/blob/main/README.md ，2026-12-25 查）。即 VAD 这一环可用 v2.0 替换解决——但救不了 MSDD 本体。
- Nemotron-3-Diarization（2026-09-23 发布）：元数据 `license: openmdw-1.1`，正文 "This model is ready for commercial or non-commercial use."（https://huggingface.co/nvidia/Nemotron-3-Diarization/blob/main/README.md ，2026-12-25 查）。

NVIDIA 近年对可商用权重一律明说；MSDD 卡十余年未更新许可语句、无此明说，本身就是信号。

### 3. 官方 DER 数字与口径

`diar_msdd_telephonic` 模型卡给出的全部 DER（https://catalog.ngc.nvidia.com/orgs/nvidia/nemo/models/diar_msdd_telephonic/- ，2026-12-25 查）。**口径必须连读**：人数未知需估计（`oracle_num_speakers=False`）、但用 **oracle VAD**（真值语音段，剔除了 VAD 误差，真实管线达不到）、NMESC 聚类 `max_num_speakers=8`、MSDD `sigmoid_threshold=0.7`、`overlap_infer_spk_limit=5`。

| 数据集 | Forgiving（collar 0.25s，忽略重叠） | Fair（collar 0.25s，计重叠） | Full（collar 0，计重叠） |
|---|---|---|---|
| CH109（CallHome 美式英语 109 个双人子集） | 0.58% | 3.52% | 9.86% |
| NIST-SRE-2000 Disc8 CallHome | 4.15% | 12.73% | 19.37% |

读数注意：0.58% 是最宽松口径（0.25s collar + 忽略重叠 + oracle VAD + 双人电话），不可与别家 full 口径数字比；同条件 full 口径是 9.86%/19.37%。与 Sortformer v1 卡上 CH109 的 6.86%（collar 0.25、计重叠、真实 VAD 等价端到端）相比，MSDD 的 fair 3.52% 还占着 oracle VAD 的便宜，真实管线差距只会更大。模型卡自承 “the final diarization accuracy is largely affected by clustering performance”。

TitaNet 卡另有一张聚类管线 DER 表（oracle VAD、人数已知/未知两行：AMI Lapel 2.03、AMI MixHeadset 1.73/1.89、CH109 1.19/1.63、NIST_SRE_2000 6.73/5.38，见 https://catalog.ngc.nvidia.com/orgs/nvidia/nemo/models/titanet_large/- ，2026-12-25 查），但**卡上未注明 collar 与是否计重叠**，口径不全，只能看量级、不能横比；且这是无 MSDD 的纯聚类结果。

中文 DER：官方渠道查不到。MSDD 只在 Fisher 英文电话上训练、只在英文 CallHome 上报数；TitaNet 训练集为 VoxCeleb1/2、Fisher、Switchboard、LibriSpeech（HF 卡称 “several thousand hours of English speech”，语言标 `en`）。没有任何 AISHELL-4/AliMeeting 官方数字。第三方小样本基准里出现过 MSDD 中文 DER（如某 42 文件多语基准报 Mandarin 5.10%），但样本与协议不透明，不采信、仅在此备注存在此类说法。

### 4. 人数上限

- 架构上聚类管线无硬上限（不像 Sortformer 的固定输出通道），但官方预训练配置是为 2–8 人调的：推理配置 `diar_infer_telephonic.yaml` 注释原文 "The configurations in this YAML file is suitable for telephone recordings involving 2~8 speakers in a session"，聚类 `max_num_speakers: 8`（https://raw.githubusercontent.com/NVIDIA/NeMo/main/examples/speaker_tasks/diarization/conf/inference/diar_infer_telephonic.yaml ，2026-12-25 查）。
- `overlap_infer_spk_limit: 5`：估计人数超过 5 时不再估计重叠语音（同上配置注释）。
- 把 `max_num_speakers` 调到 8 以上在代码上可行，但无官方验证数字，属未核实项。

### 5. 中文支持

三环分开看：VAD 是唯一真多语的——旧版训练数据含 Mandarin（aishell2）等六语（NGC 卡 Datasets 节，2026-12-25 查）；v2.0 卡明列语言 en/es/fr/de/ru/zh、训练含 Aishell2 (zh)、评估含 AISHELL4-test（ROC-AUC 92.27，六个评估集里最低，侧面说明中文远场会议是其弱项）。TitaNet 为英文训练（见 §3），声纹 embedding 对语言不敏感是常识，但官方无中文验证。MSDD 为英文电话专用，中文会议场景（远场、多人、重叠）与训练域双重错配，模型卡 Limitations 已预警非电话条件性能下降。**结论：中文可用性无官方证据，须自测；这在出局判定下已是次要问题。**

### 6. 部署依赖与 Serverless 适配

- 框架重量：官方安装路径是 Python≥3.12 + PyTorch≥2.7 + `nemo-toolkit[asr]`（含 PyTorch Lightning、Hydra 等一整套训练框架依赖），外加 libsndfile/ffmpeg。官方安装页原文："NVIDIA GPU + CUDA (required for training; CPU-only inference is possible but slow)"（https://docs.nvidia.com/nemo/speech/latest/starthere/install.html ，2026-12-25 查）。
- 权重本身不大（TitaNet-L 约 25.3M 参数、MSDD 约 5.8M、VAD 91.5K 量级），但 .nemo checkpoint 需 NeMo 类体系加载；社区有 ONNX 导出（TitaNet、VAD）可绕开 NeMo，MSDD 的序列解码+聚类逻辑则要自己重写移植，且移植分发恰好撞上 2.4 的许可问题。
- 算力形态：5 个尺度各抽一遍 TitaNet embedding（窗长合计 5s/每 0.25s 步进），CPU 上是这条管线的主要成本；官方未公布 CPU RTF，查不到 1–2 核可达数字。冷启动要 import torch+nemo 并加载三个 checkpoint，对 Serverless 不友好。
- 纯说话人输出：管线本身只出 RTTM 标签+时间戳，不产文本，这一点符合“纯分离”需求；但许可与部署两项已足够出局。

### 7. 代际关系

MSDD 级联（2022 年前后，Park et al. 多尺度解码）→ Sortformer v1 离线 4 人（CC-BY-NC-4.0，商用禁）→ Streaming Sortformer v2（CC-BY-4.0）→ v2.1（NVIDIA Open Model License）→ Nemotron-3-Diarization（2026-09-23，OpenMDW-1.1，明说可商用，8 人，流式/离线一体，另有 NeMo-Speech.cpp 轻量 C++ 运行时与 Transformers 原生支持）。NeMo 文档现行版仍并列保留级联管线（其相对价值主要是人数不受通道数限制），但 NVIDIA 的商用授权、中文训练数据（Nemotron-3 训练含 AISHELL-4/AliMeeting 普通话）与轻量运行时都投在新一代。旧级联唯一的保留理由——超过 8 人——在本项目场景未见需求，且其 8 人以上无官方验证。

## 判定

1. **商用：出局。** 证据链：管线必需权重 `diar_msdd_telephonic` 唯一官方许可语句是“受 NGC TERMS OF USE 约束”（§2.4 原文），无任何商用授权明说；可查的 NGC 条款文本限定 NVIDIA GPU 机器执行、不可转让/再许可、不得作为产品/服务提供给第三方，与无 GPU Serverless 商用服务正面冲突；现行条款全文未能在一手页面核实，硬门槛下不能假设已放宽。旧版默认 VAD 同病（可换 v2.0 解决，但 MSDD 无替代权重）。
2. **CC-BY-NC 传闻：不成立（就 MSDD 而言）。** 那是 Sortformer v1 的许可；第三方报告的 MSDD=CC-BY-NC 说法与一手卡矛盾。但“不是 NC”不等于“可商用”——它是“授权不明且条款文本不利”，在硬门槛下同等出局。
3. **可挽救的残件（不构成本管线入选）**：若将来想自组管线，TitaNet-L（CC-BY-4.0）+ Frame-VAD v2.0（NVIDIA Open Model License）+ 自写/Apache 代码的谱聚类是许可干净的组合，但那已是“无 MSDD 的纯聚类管线”，DER 需自测（官方聚类表口径不全，见 §3），且中文、CPU RTF 均无官方数字——应作为独立候选另行评估，不在本分区判定内放行。
4. **技术面附带结论**（即使许可放行也不占优）：英文电话专用、中文无官方 DER、oracle VAD 口径的数字不可直比、默认 2–8 人且 >5 人丢重叠估计、NeMo+PyTorch 重框架与 1–2 核无 GPU Serverless 冷启动/RTF 不合拍。NVIDIA 路线若要用，直接评估 Nemotron-3-Diarization（其他分区），不要回头背旧级联。

## 未核实项

- NGC TERMS OF USE 现行版全文：官方页 https://ngc.nvidia.com/legal/terms 为 JS 空壳抓取失败；§2.4 引用的限制条款来自 2019 版第三方镜像（HackMD），现行版是否已放宽（尤其 GPU 限定与“不得作为服务提供”）**未在一手来源核实**。若要翻案，唯一路径是取得 NVIDIA 书面许可或现行条款中明确的商用授权文本。
- `diar_msdd_telephonic` 是否存在 NGC 之外的官方分发（如 HF 官方仓库带不同许可）：本次搜索未发现，记为查不到。
- 中文场景 DER、1–2 核 CPU RTF/冷启动耗时：官方均未公布，未实测（本任务不跑模型），查不到可信数字。
- `max_num_speakers` 调至 8 以上、换 ECAPA-TDNN embedding、换 VAD v2.0 后的整管线 DER：无官方数据，未核实。
- TitaNet 聚类 DER 表的 collar/重叠口径：模型卡未注明，未核实。
- 训练数据（Fisher、VoxCeleb 等 LDC/受限语料）对权重商用的传导影响：模型卡未讨论，本次未深入核查；CC-BY-4.0 的 TitaNet 已由 NVIDIA 明示授权，一般按卡面执行即可。
