# 03 声纹 Embedding 选型：CAM++ vs ERes2NetV2 vs WeSpeaker vs ECAPA-TDNN vs TitaNet

> 分区：商用纯说话人分离选型第 03 路。约束：中文为主、Serverless 约 1–2 核无 GPU、商用硬门槛、内网不出网。核查日期：2026-12-25。未跑模型、未下权重；速度为文献/二手量级，须在目标 Serverless 实例串行复测。
>
> **证据分级**：A = 论文/官方仓库/官方模型卡原文；B = 二手镜像、博客、第三方实测；C = 本文由 FLOPs/参数推算的量级判断。查不到的明确写「查不到」，不补数。

## 结论先行

**明确排序（中文会议 + 1–2 核 CPU + 商用，三者同时计权）：**

1. **CAM++（3D-Speaker `iic/speech_campplus_sv_zh_en_16k-common_advanced`，sherpa-onnx 现用路线）——默认选它。** 中文训练权重现成、192 维、7.2M 参数、单线程 RTF 文献值 0.013（同表 ResNet34/ECAPA 约 0.032/0.033），ONNX 约 28.3MB；权重卡声明 Apache-2.0（见许可节的保留意见）。在 1–2 核 Serverless 上它是唯一「精度第一梯队且算力有富余」的选项，省下的 CPU 应投给 VAD/分割窗口密度、聚类与重叠处理——消融证据显示聚类后端的影响大于换 embedding（见下）。
2. **ERes2NetV2（`iic/speech_eres2netv2_sv_zh-cn_16k-common`，200k 说话人中文权重）——精度上限最高，作离线/高精度档或 A/B 挑战者，不作默认。** 同表中文 EER 最好（CN-Celeb 6.14% vs CAM++ 6.78%；3D-Speaker 集 6.52% vs 7.75%），短时长（2–3s）优势最明确；但 17.8M 参数、12.6G FLOPs 约为 CAM++ 的 7.3 倍，ONNX 约 71MB，1–2 核上窗口数一多就吃紧。且其 ModelScope 权重卡许可原文**本次查不到**（只能确认代码仓 Apache-2.0），商用前必须先补这一核。
3. **WeSpeaker ResNet34-LM（256 维）——只作备选/对照。** VoxCeleb 权重卡 `license: cc-by-4.0` 原文可核、商用需署名；但它是英文 VoxCeleb2 训练，中文会议是跨语言迁移，无中文 EER 官方数。其 CNCeleb 中文权重虽存在，但 WeSpeaker 明言预训练模型许可随训练集，而 CN-Celeb 数据集原文「No commerical usage is permitted」——中文权重过不了商用硬门槛。
4. **ECAPA-TDNN（SpeechBrain `spkrec-ecapa-voxceleb`）——不推荐。** 权重卡 Apache-2.0 原文可核，但英文训练；同表中文 EER 最差（CN-Celeb 8.01%、3D-Speaker 8.87%），参数还最大一档（14.7–20.8M，视配置）。中文场景无任何一维占优。
5. **TitaNet（NeMo，L 23–25.3M / S 6.4M）——不推荐。** 权重 CC-BY-4.0 原文可核，但训练集全英文（VoxCeleb+Fisher+Switchboard+LibriSpeech+SRE），中文 EER **查不到**；L 版体积/算力大，S 版 VoxCeleb EER 1.08–1.15% 已明显落后。电话信道鲁棒性是它唯一卖点，与中文会议场景不匹配。

**三条硬结论：**

- **精度上限由 ERes2NetV2 定，性价比上限由 CAM++ 定。** 两者中文 EER 差约 0.6 个百分点（相对约 9%），但算力差约 7 倍。纯说话人管线里 embedding 只是上限之一：同管线消融中 CAM++ 与 ResNet34 的宏平均 DER 只差 0.2 个百分点，换聚类后端（AHC→SphereVBx）差 1.8 个百分点 [A]。先把 CAM++ + 好聚类跑通，再用 ERes2NetV2 做同管线 A/B 决定是否值得 7 倍算力。
- **<1s 短话轮：五个全都不行，这不是选型问题。** CN-Celeb 协议下 0.5s EER 24.9–30.6%、1s 仍 20.0–23.9% [A]。短话轮必须靠合并相邻轮次、最小窗长、上下文归属/平滑解决，禁止逐短轮独立聚类。ERes2NetV2 只是「崩得最慢」。
- **商用许可没有一家是无条件干净的。** 代码/权重卡层面：3D-Speaker 与 SpeechBrain 为 Apache-2.0，WeSpeaker/TitaNet 权重为 CC-BY-4.0（可商用、须署名）。但训练数据层面：VoxCeleb 版权在原视频主、CN-Celeb 明文禁商用、Fisher/Switchboard 为 LDC 付费许可。相对最干净的是 3D-Speaker 的 200k 说话人中文权重（厂商自有数据 + Apache-2.0 声明），但其数据来源与授权链官方未公开，属「声明干净、链条未核实」。

## 对照表

### 表 1：同表架构对比（3D-Speaker 官方 benchmark，A 级）

注意协议：下表是**同一工具包内各架构分别在各数据集上训练**的结果（VoxCeleb 列用 VoxCeleb2 dev 训练、CN-Celeb 列用 CN-Celeb1+2 dev 训练、3D-Speaker 列用其训练集），**不是同一个发布权重在三个集上的成绩**。它回答「架构上限」，不直接等于发布权重的中文表现。

| 架构 | 参数 | VoxCeleb1-O EER | CNCeleb EER | 3D-Speaker EER | FLOPs |
|---|---|---|---|---|---|
| CAM++ | 7.2M | 0.65% | 6.78% | 7.75% | 1.72G |
| ERes2NetV2 | 17.8M | 0.61% | **6.14%** | 6.52% | 12.6G |
| ResNet34（WeSpeaker 同族架构） | 6.34M | 1.05% | 6.92% | 7.29% | 2.65G |
| ECAPA-TDNN | 20.8M | 0.86% | 8.01% | 8.87% | 5.64G |
| TitaNet | —（不在此表） | — | 查不到 | 查不到 | 查不到 |

来源：3D-Speaker 官方仓库 Benchmark 表（2026-12-25 核）https://github.com/modelscope/3D-Speaker ；FLOPs 与 CN-Celeb 细节见工具包论文 Table III（该表 CN-Celeb 数与 README 略有出入：CAM++ 6.30%、ERes2NetV2 6.04%、ECAPA 7.67%，系不同实验批次，引用时须注明出处）https://arxiv.org/html/2403.19971 。3D-Speaker 集含多设备/多距离/多方言 trial，README 的 7.75%/6.52% 为 multi-device 口径，multi-dialect 口径 CAM++ 11.78%、ERes2NetV2 11.30%——方言会议要按后者预期。

### 表 2：实际可下载权重（部署对象，逐个标训练数据与许可）

| 权重 | 训练数据 | 维度/体积 | 官方 EER（协议） | 许可原文 | 等级 |
|---|---|---|---|---|---|
| CAM++ zh-en advanced `iic/speech_campplus_sv_zh_en_16k-common_advanced` | 大规模中英混合（200k 说话人量级，官方未公开构成） | 192 维；ONNX 28,281,377 B | CN-Celeb test 5.98%、VoxCeleb1-O 1.16%（原模型卡数，经二手镜像转述） | ModelScope 卡声明 Apache License 2.0（经多家镜像核对转述，原卡本次未直达） | B |
| ERes2NetV2 zh-cn `iic/speech_eres2netv2_sv_zh-cn_16k-common` | 200k 标注说话人中文数据 | 192 维；ONNX 约 71.4MB（二手） | 该权重自身 EER **查不到**；架构数见表 1 | 权重卡许可原文**查不到**；代码仓 Apache-2.0 | A（存在性）/查不到（许可与 EER） |
| WeSpeaker ResNet34-LM `Wespeaker/wespeaker-voxceleb-resnet34-LM` | VoxCeleb2 dev，5,994 说话人（英文） | 256 维；6.63M 参数；ONNX 约 26.5MB（二手） | vox1-O-clean：无 LM/AS-Norm 0.867%，LM+AS-Norm 0.723% | 模型卡元数据 `license: cc-by-4.0` | A |
| ECAPA-TDNN `speechbrain/spkrec-ecapa-voxceleb` | VoxCeleb1+2 训练集（英文） | 192 维；14.7M（论文大配置）–20.8M（3D-Speaker 配置） | VoxCeleb1-test cleaned 0.80%（当前卡）；旧卡 0.69% | 模型卡元数据 `license: apache-2.0` | A |
| TitaNet-Large `nvidia/speakerverification_en_titanet_large` | VoxCeleb1/2+Fisher+Switchboard+LibriSpeech+SRE（全英文） | 192 维；约 23M（卡）/25.3M（论文）；ONNX 量级约 90MB+（C 级推算） | VoxCeleb1 cleaned trial 0.66%（卡）/0.68%（论文） | 卡元数据 `license: cc-by-4.0`，正文「License to use this model is covered by the CC-BY-4.0」 | A |
| TitaNet-Small | 同上（英文） | 192 维；6.4M；sherpa ONNX 40.3MB（二手） | VoxCeleb clean 1.08%（NGC 卡）/1.15%（论文表） | 同 L 版 CC-BY-4.0（NGC 卡表述为随 NeMo 工具包许可，两处口径不一） | A/B |

来源：WeSpeaker 卡 https://huggingface.co/Wespeaker/wespeaker-voxceleb-resnet34-LM/blob/main/README.md ；SpeechBrain 卡 https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb/blob/main/README.md ；TitaNet 卡 https://huggingface.co/nvidia/speakerverification_en_titanet_large/blob/main/README.md ；CAM++ zh-en 卡数与许可转述 https://huggingface.co/actnowai/CAMPPlus-zh-en-16k-MLX-fp16 及 https://huggingface.co/En3a/meeting-copilot-diar-campplus （后者称 2026-12-21 核 ModelScope API `Data.License == "Apache License 2.0"`）；ERes2NetV2 权重存在性见 3D-Speaker README「ERes2NetV2 trained on 200k labeled speakers」https://github.com/modelscope/3D-Speaker 。

**读表要点**：发布权重与架构数不可混用。典型例子：CAM++ zh-en advanced 权重 VoxCeleb1-O 只有 1.16%（不如架构表 0.65%），但 CN-Celeb 5.98% 好于架构表 6.78%——因为它是中英混合大数据的产物，中文才是它的主场。选型应以「中文权重 + 中文协议」为准，VoxCeleb 数只作英文参考。

### 表 3：短话轮稳定性（<1s 及 2–3s，A 级）

FineSpeaker 论文同框架复现（3D-Speaker 配置、无 large-margin 微调；每条 utterance 抽 16 个短块独立评估）：

| 架构 | CN-Celeb 全长 | CN 0.5s | CN 1s | CN 2s | Vox1-O 0.5s | Vox1-O 1s |
|---|---|---|---|---|---|---|
| ERes2NetV2 | 7.86% | **24.89%** | **19.95%** | **15.84%** | **11.32%** | **4.87%** |
| CAM++ | 7.71% | 27.62% | 21.25% | 16.03% | 15.69% | 5.86% |
| ResNet（≈WeSpeaker 族） | 7.90% | 29.00% | 21.39% | 16.76% | 16.39% | 7.19% |
| ECAPA-TDNN | 8.82% | 30.62% | 23.88% | 18.15% | 18.61% | 7.41% |

来源：https://arxiv.org/html/2611.15288v1 Table II/IV。注意此表全长 EER 与表 1 不同（训练配方不同），只可表内横比。

补充协议（不可与上表混比）：ERes2NetV2 原论文在 VoxCeleb1-O 上「全长注册 + 测试截断」协议：全长 0.61%、3s 0.98%、2s 1.48%；同表 ECAPA 3s 1.27%/2s 1.95%、ResNet34 3s 1.47%/2s 2.12%（无 CAM++ 行）https://arxiv.org/html/2406.02167v1 。亚秒级电话+串话协议下 CAM++ 28.69%、TitaNet-L 29.62%、ECAPA 29.78%、TitaNet-S 29.83%（<1s，B/A 级预印本）https://arxiv.org/html/2611.09516 。

**判定**：2s 以上 ERes2NetV2 优势真实且一致；1s 以下所有模型 EER 进入 20–30% 区，embedding 本身已不构成可靠证据。会议管线应保证进聚类的窗 ≥1.5–2s（滑动窗聚合而非按话轮切），短轮靠归属推断。

### 表 4：提取速度量级（CPU）

| 模型 | FLOPs | 单线程 RTF（文献） | 备注 |
|---|---|---|---|
| CAM++ | 1.72G | **0.013** | CAM++ 论文 Table 3，CPU 单线程；输入时长口径论文未细标 |
| ResNet34 | 6.84G（论文配置）/4.55G（WeSpeaker 卡） | 0.032 | 同表 |
| ECAPA-TDNN | 3.96G（14.66M 配置） | 0.033 | 同表 |
| ERes2NetV2 | 12.6G | 查不到直测；按 FLOPs 比推算约 CAM++ 的 5–7 倍（C 级） | 2D 卷积在 CPU 上通常比 FLOPs 比更吃亏，须实测 |
| TitaNet-S/L | 查不到 | 查不到可比口径 | 深度可分离卷积理论上 CPU 友好，但无同表数据 |

来源：https://arxiv.org/html/2303.00332v3 。二手整管线实测（sherpa-onnx + pyannote 分割，4 vCPU，约 2 分钟合成音频中位耗时）：TitaNet-S 10.5s、CAM++（英）12.9s、WeSpeaker ResNet34 15.5s、ERes2Net-base 19.6s——含分割开销、合成数据，仅作量级参考（B 级）https://creator-blog.plomus.com/2026/11/podcast-transcript-speaker-labels.html 。

**量级结论（C 级）**：1–2 核上 CAM++ 做 embedding 提取本身远低于实时（RTF 约 0.01–0.03 量级/窗聚合后），瓶颈不在它；ERes2NetV2 约 0.07–0.15 量级，离线批处理可接受、并发多路时先爆。两者都不是 Serverless 的决定项，决定项是窗口策略与并发数——但 CAM++ 留的余量可直接换成更密的分割窗或更多并发。

### 对聚类 DER 的实际影响（有无消融）

- **有同管线消融，结论是 embedding 换代收益小、聚类后端收益大。** EEND-VC 框架同分割、同 AHC 聚类下，CAM++ 宏平均 DER 14.4% vs ResNet34 14.6%（AliMeeting 同为 12.1%，AISHELL-4 10.6% vs 9.9% 互有胜负）；同一 ResNet34 换 SphereVBx 聚类宏平均降到 12.8% [A] https://arxiv.org/html/2610.25183 。即当前梯队内换 embedding 约 ±0.2–0.7 个百分点 DER，换聚类约 1.8 个百分点。
- **ERes2NetV2 vs CAM++ 的直接 DER 消融：查不到**（同分割同聚类只换此二者的公开表未检得）。最接近的证据是 SpeakerLM 中换 embedding 的 saCER 差：ERes2NetV2 15.57% vs CAM++ 17.23%（AliMeeting，B 级转述）https://en.papernotes.org/AAAI2026/multimodal_vlm/speakerlm_end-to-end_versatile_speaker_diarization_and_recognition_with_multimodal/ ——方向支持 ERes2NetV2，但那是 LLM 管线、非纯聚类 DER，不可直接搬。
- 3D-Speaker 官方整管线 DER：AISHELL-4 10.30%、AliMeeting 19.73%、Meeting-CN_ZH-1 18.91%/ZH-2 12.78%（协议细节 README 未全标，跨系统比较须谨慎）[A] https://github.com/modelscope/3D-Speaker 。这证明中文管线天花板在分割/重叠/聚类，不在 embedding 单点。

## 硬伤

1. **许可链条（商用硬门槛下最关键）**
   - 3D-Speaker 代码仓原文：「3D-Speaker is released under the Apache License 2.0」[A]。CAM++ zh-en 权重卡 Apache-2.0 有多家镜像转述与 API 核对记录 [B]，但**原卡本次未直达**；ERes2NetV2 zh-cn 权重卡许可**查不到**。200k 说话人训练数据的来源、授权、是否含 CN-Celeb/VoxCeleb 成分，官方未公开——Apache 声明覆盖权重分发，但数据权利链未核实。
   - WeSpeaker 代码 Apache-2.0，但权重随数据集：pyannote 转引原文「The pretrained model in WeNet follows the license of it's corresponding dataset. For example, the pretrained model on VoxCeleb follows Creative Commons Attribution 4.0 International License」[A] https://huggingface.co/pyannote/wespeaker-voxceleb-resnet34-LM/blob/main/README.md 。VoxCeleb 权重 CC-BY-4.0 可商用须署名；**CNCeleb 中文权重则继承 CN-Celeb 的禁商用**——数据集官网原文：「All the resources contained in the dataset are free for research institutes and individuals. The copyright remains with the original owners of the audio/video. No commerical usage is permitted.」[A] https://cnceleb.org/dataset 。
   - VoxCeleb 本身口径混乱：官网称 CC BY 4.0「for research purposes」、版权归原视频主；部分文档写「commercial/research purposes」。权重卡给了 CC-BY/Apache 不等于训练数据权利干净，属灰区，须法务定性（本文只报事实）。
   - TitaNet 训练集含 Fisher/Switchboard/SRE（LDC 许可数据），权重卡 CC-BY-4.0 与数据许可的关系 NVIDIA 未说明；NGC 卡与 HF 卡许可表述还不一致（随 NeMo 工具包 vs CC-BY-4.0）。
   - ECAPA SpeechBrain 卡 Apache-2.0，但训练数据 VoxCeleb，灰区同上；且卡上明言「does not provide any warranty on the performance achieved by this model when used on other datasets」。

2. **中文证据缺口**：WeSpeaker（Vox 版）、ECAPA、TitaNet 三个发布权重**均无官方中文 EER**，中文会议表现只能靠架构表外推或自测。把英文 VoxCeleb EER 0.66–0.87% 当中文预期是常见误读——中文协议 EER 量级是 6–8%（CN-Celeb 多体裁、跨信道），会议远场还会更差。

3. **短话轮全线崩塌**：见表 3。任何「逐短轮 embedding + 聚类」的设计在 <1s 轮次上必然大量串话；这与选哪个 embedding 无关。ERes2NetV2 的短时长卖点只在 2–3s 段成立。

4. **ERes2NetV2 的 CPU 成本与体积**：12.6G FLOPs、约 71MB ONNX，1–2 核 Serverless 冷启动加载与并发内存都吃亏；且无公开单线程 RTF 直测，预算只能靠自测。其 w24s4ep4 小配置存在，但精度/许可数据查不到，不列入排序。

5. **CAM++ 的上限**：3D-Speaker 多方言 trial EER 11.78%、多距离 9.84%——方言+远场会议它明显弱于 ERes2NetV2（11.30%/8.88%）。若客户以方言/远场为主且可接受离线慢速，排序 1/2 应互换。

6. **维度与后端绑定**：CAM++/ERes2NetV2/ECAPA/TitaNet 均为 192 维、WeSpeaker 256 维；换 embedding 必须重调聚类阈值/PLDA（如用），阈值不可跨模型搬运。WeSpeaker LM 版官方注「perform better on long audios, e.g. >3s」——短窗场景 LM 版未必优于非 LM 版。

## 未核实项

1. ERes2NetV2 zh-cn 200k 权重的 ModelScope 卡许可原文与自报 EER——本次查不到，商用与精度双核都缺，**上生产前必须直达原卡核**（内网环境需预先把卡面与 LICENSE 文件随权重一并落盘存档）。
2. CAM++ zh-en advanced 原卡直达核对（现为镜像转述 + API 记录，B 级）；其 5.98%/1.16% 的 trial 协议细节（是否 AS-Norm、注册时长）查不到。
3. 3D-Speaker 200k 中文训练数据的构成与授权链——官方未公开，查不到。
4. 五者在目标 Serverless 实例（1–2 核具体型号）上的单窗延迟/RTF/冷启动——无可比公开数据，须串行实测（尤其 ERes2NetV2 的 2D 卷积在弱核上的实际倍率）。
5. ERes2NetV2 vs CAM++ 同分割同聚类的中文会议 DER 消融——公开文献查不到，须自建 AISHELL-4/AliMeeting 或自有标注集 A/B。
6. TitaNet/ECAPA/WeSpeaker-Vox 权重在中文会议上的实际 EER/DER——查不到官方数。
7. VoxCeleb/CN-Celeb 训练权重用于商用的法务定性——事实已列，结论待法务，不在本文裁定。
8. 量化（int8/fp16）后各模型的 EER 退化与 CPU 提速——查不到同口径公开数据；CAM++ fp16 镜像存在（约 14MB）但精度退化未报。

## 一句话给管线选型

默认 **CAM++ zh-en advanced + 强聚类后端 + ≥1.5–2s 聚合窗**；把 **ERes2NetV2** 作为同管线 A/B 挑战者，先补许可核、再测 DER 差与 CPU 倍率，两项都过线才升为高精度档；WeSpeaker/ECAPA/TitaNet 在中文+商用+CPU 三约束下无入选理由。
