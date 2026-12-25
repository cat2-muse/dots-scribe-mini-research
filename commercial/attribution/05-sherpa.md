# 05 sherpa-onnx 说话人分离管线：逐件许可清单与署名模板

> 分区：「署名即可商用的说话人分离模型」深研第 05 路。cat哥愿意页脚署名。
> 核查日期：2026-12-25。纯桌面研究，未跑模型；性能数字引用 commercial/03、17 与 REPORT 基线。
> 证据分级：A = 官方仓库/模型卡/许可原文直达；B = 官方渠道转述、第三方镜像/API 记录；C = 推断。查不到写「查不到」。
> 代码与权重分开核。DER 必标口径。

## 结论先行

1. **这条管线是全场署名成本最低的一条：没有一件是 CC-BY 式「署名才可商用」，更没有 NC 件（前提是选对件）。** 本体代码 Apache-2.0、pyannote 分割权重 MIT、CAM++/ERes2Net 中文权重卡面 Apache-2.0——三者都是宽松许可，商用不以署名为条件；义务只有「再分发时保留版权/许可声明」。cat哥愿意给的页脚署名属于超额履行，一份合并文案即可全覆盖（模板见 §3）。
2. **真正的风险不在许可文本，在三处未闭环**：① ModelScope 原卡本路未能直达抓取（页面无可提取文本），CAM++/ERes2Net 权重 Apache-2.0 是 B 级证据（多家镜像 + ModelScope API 记录），上生产前应把原卡截图/API 返回与 LICENSE 随权重落盘存档；② 200k 说话人训练数据的构成与授权链官方未公开，有第三方镜像称含 VoxCeleb+CN-Celeb 成分、与「厂商自有数据」说法冲突，无法核实（见 §2.3）；③ 同一货架上混放着 NC 件（Reverb 分割、WeSpeaker 中文权重），选错件即踩雷，清单见 §4。
3. **体积/中文/人数复核**：推荐组合 seg fp32 5.7MB + CAM++ zh-en advanced 28.3MB ≈ 34MB；中文 embedding 是这条管线的强项（200k 说话人中文训练），但 sherpa 官方从未公布整管线 DER，精度证据只有 17 号沙箱合成 fixture（DER@0 18.1% / @0.25 10.4%，合成口径不可外推）；人数无硬顶但自动定数靠聚类阈值一刀切，是硬伤（17 号 thr 0.5→0.7 DER 18.1%→33.9%@0）。

## 1. 管线构成（选件范围）

sherpa-onnx 离线分离 = 分割模型（pyannote powerset）+ embedding 模型（可换）+ 凝聚聚类（FastClustering）+ 后处理（min_duration_on/off）。官方文档示例组合为 seg + ERes2Net-base 中文或 NeMo TitaNet-S【A】https://k2-fsa.github.io/sherpa/onnx/speaker-diarization/models.html （2026-12-25 抓取）。本路按中文场景核四件：本体代码、pyannote 分割 ONNX、CAM++（中文/中英）、ERes2Net 家族；同货架其他可选件在 §4 作避雷清单。

## 2. 逐件许可清单

### 2.1 sherpa-onnx 本体代码（推理+聚类+后处理）

- **许可**：Apache License 2.0【A】。仓库根 LICENSE 为标准 Apache-2.0 全文，关键句原文：「each Contributor hereby grants to You a perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable copyright license to reproduce, prepare Derivative Works of, publicly display, publicly perform, sublicense, and distribute the Work and such Derivative Works in Source or Object form.」再分发条件（§4）：附许可副本、改动文件标注、保留版权/归属声明、NOTICE 文件（如有）随附。https://github.com/k2-fsa/sherpa-onnx/blob/v1.12.14/LICENSE （2026-12-25 抓取）
- **署名义务**：无页脚署名义务。纯 SaaS/Serverless 自用（不分发二进制）时 Apache-2.0 几乎无动作项；分发 App/镜像/二进制时须在包内附 LICENSE 全文与版权声明。页脚署名是自愿的。
- **官方自警**：sherpa 文档明说代码许可不覆盖模型——原文：「Note about the license: The code of Next-gen Kaldi is using Apache-2.0 license. However, we support models from different frameworks. Please check the license of your selected model.」【A】https://k2-fsa.github.io/sherpa/onnx/speaker-diarization/apk-cn.html （2026-12-25 搜索核）——这正是本清单逐件核的原因。
- **打包依赖（预编译包内含，非本体代码）**【B，第三方 NOTICE 清单转述】：ONNX Runtime MIT（© Microsoft）、kaldi-native-fbank/kaldi-decoder/kaldifst/OpenFst/simple-sentencepiece Apache-2.0、nlohmann/json MIT、hclust-cpp（聚类实现）BSD-2-Clause、Eigen MPL-2.0、KissFFT/pybind11 BSD-3-Clause。均为宽松许可，再分发保留声明即可。**一个真雷**：官方全量预编译包为 TTS 内嵌 espeak-ng（GPL-3.0-or-later）【B】https://github.com/olerast67/voice-teleprompter-android/blob/HEAD/THIRD_PARTY_NOTICES.md ——只做分离也背着它；Serverless 自用不分发则 GPL 义务不触发，一旦分发客户端/镜像须单独处置（关 TTS 自编译或履行 GPL）。本路未直达官方构建脚本核 espeak-ng 的默认开关，标 B，待法务/构建侧确认。

### 2.2 pyannote segmentation ONNX 件（sherpa-onnx-pyannote-segmentation-3-0）

- **来源**：由 `pyannote/segmentation-3.0` 转换，转换脚本在 sherpa 仓内；发布包内含 LICENSE 与 README，model.onnx 5.7MB、model.int8.onnx 1.5MB【A】https://k2-fsa.github.io/sherpa/onnx/speaker-diarization/models.html （2026-12-25 抓取）。17 号实测包内 LICENSE 为 MIT/CNRS，与下条一致。
- **许可原文**【A】：MIT License，Copyright (c) 2023 CNRS；「Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software…」唯一条件：「The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.」https://huggingface.co/pyannote/segmentation-3.0/blob/main/LICENSE （2026-12-25 抓取，页面缓存 2026-11-22）
- **署名义务**：商用明确允许（sell 在原文内）；义务仅为副本中保留版权+许可声明。页脚写一行即可超额满足，包内再附 LICENSE 文件即完全闭环。
- **注意 gated ≠ NC**：HF 官方渠道下载需接受 user conditions 留资（模型卡原文大意「Though this model uses MIT license and will always remain open-source, we will occasionally email you about premium models…」【B】https://huggingface.co/pyannote/segmentation-3.0/blob/main/README.md ）。这是下载门、不是使用限制；用 sherpa 官方 release 的 ONNX 件可绕开 gated 流程，许可仍是 MIT。不要与 community-1 混淆：后者是 CC-BY-4.0（署名义务更重），本件是更宽松的 MIT。

### 2.3 CAM++ 中文 / 中英权重（3D-Speaker）

两件同架构（7.2M 参数、192 维），sherpa release 文件与体积【B，HF 镜像文件清单】https://huggingface.co/csukuangfj/speaker-embedding-models/tree/main ：

| 件 | sherpa 文件 | 体积 | 上游 ModelScope id |
|---|---|---|---|
| CAM++ 中文 | `3dspeaker_speech_campplus_sv_zh-cn_16k-common.onnx` | 28.3MB | `iic/speech_campplus_sv_zh-cn_16k-common` |
| CAM++ 中英 advanced（推荐默认，03 号） | `3dspeaker_speech_campplus_sv_zh_en_16k-common_advanced.onnx` | 28.3MB（28,281,377 B） | `iic/speech_campplus_sv_zh_en_16k-common_advanced` |

- **权重许可**：Apache License 2.0【B】。证据链：多家镜像一致转述原卡声明，其中一家记录 2026-12-21 核 ModelScope API `Data.License == "Apache License 2.0"`、上游权重文件 `campplus_cn_en_common.pt` 及 SHA256 https://huggingface.co/En3a/meeting-copilot-diar-campplus （2026-12-25 搜索核）。**本路直达 ModelScope 原卡抓取失败（页面无可提取文本），未取得 A 级原文**——与 03/01 号结论一致，属「声明干净、原卡未直达」。上生产前补：有网环境打开原卡存档 + API 返回落盘。
- **代码许可（与权重分开）**【A】：3D-Speaker 仓库 README 原文「3D-Speaker is released under the Apache License 2.0.」https://github.com/modelscope/3D-Speaker （2026-12-25 抓取，commit 065629c）。注意此句覆盖工具包代码；权重以 ModelScope 卡声明为准，两者恰好同为 Apache-2.0，但不可互相替代引用。
- **署名义务**：同 Apache-2.0，再分发附许可+保留声明；无页脚强制义务。
- **未闭环（训练数据）**：200k 说话人数据构成官方未公开【03 号】；有第三方镜像称 zh-en advanced 训练于「VoxCeleb + CNCeleb + 3D-Speaker corpus」【B】https://huggingface.co/welcomyou/campplus-3dspeaker-200k-onnx ——若属实，CN-Celeb 的禁商用条款（03 号已核原文「No commerical usage is permitted」）与 Apache 权重声明之间存在权利链张力。此说未经官方证实、也未被官方否认，本路判定为**未闭环项**：权重卡 Apache 声明是分发方的明确授权，实务上按声明使用；但法务定性前不要宣称「数据链完全干净」。

### 2.4 ERes2Net 权重家族（3D-Speaker）

sherpa 货架上的中文件【B，文件清单同上】：

| 件 | sherpa 文件 | 体积 | 备注 |
|---|---|---|---|
| ERes2Net-base（3D-Speaker 集训练） | `3dspeaker_speech_eres2net_base_sv_zh-cn_3dspeaker_16k.onnx` | 39.6MB | sherpa 官方文档示例默认件 |
| ERes2Net-base 200k | `3dspeaker_speech_eres2net_base_200k_sv_zh-cn_16k-common.onnx` | 39.6MB | 200k 说话人中文 |
| ERes2Net（200k，完整版） | `3dspeaker_speech_eres2net_sv_zh-cn_16k-common.onnx` | 221MB | 体积异常大，Serverless 不推荐 |
| ERes2NetV2（200k） | `3dspeaker_speech_eres2netv2_sv_zh-cn_16k-common.onnx` | 71.4MB | 中文 EER 最好（03 号），算力约 CAM++ 7 倍 |
| ERes2Net-large | `3dspeaker_speech_eres2net_large_sv_zh-cn_3dspeaker_16k.onnx` | 116MB | — |

- **权重许可**：Apache-2.0【B】。03 号时 ERes2NetV2 卡面「查不到」；本路新核到第三方 2026-11-05 的 ModelScope API 实测表：`iic/speech_eres2netv2_sv_zh-cn_16k-common` 与 CAM++ 中文件 License 字段均为 Apache-2.0 https://xuqi2024.github.io/2026/11/05/2026-11-05-audio-25-speaker-diarization-three-ways/ （2026-12-25 搜索核）。仍非原卡直达，等级 B，与 CAM++ 同等对待：可用，存档待补。3D-Speaker README 确认这些件为官方发布（「ERes2NetV2 trained on 200k labeled speakers」）【A】https://github.com/modelscope/3D-Speaker 。
- **署名义务**：同 Apache-2.0。
- **选型提示**：ERes2NetV2 精度上限最高（CN-Celeb EER 6.14% vs CAM++ 6.78%，架构同表口径【A，03 号引官方 benchmark】），但 71.4MB + 约 7.3 倍 FLOPs，1–2 核 Serverless 只宜作离线高精度档 A/B；默认仍 CAM++ zh-en advanced。注意 sherpa 文档示例默认的 ERes2Net-base 是 3D-Speaker 数据集训练版，与 200k 版不是同一权重，引用性能时勿混。

## 3. 页脚署名模板（合并版一份，中英）

适用组合：sherpa-onnx 本体 + pyannote segmentation-3.0 ONNX + CAM++（或 ERes2Net，替换对应行）。页脚放短版，开源声明页/NOTICE 放长版+许可全文链接；分发二进制时包内附三份 LICENSE 全文（Apache-2.0、MIT）才算义务闭环，页脚本身不替代包内声明。

**中文版（页脚短版）**

> 说话人分离由开源组件驱动：sherpa-onnx（Apache-2.0）、pyannote segmentation-3.0（© 2023 CNRS，MIT）、3D-Speaker CAM++（Apache-2.0）、ONNX Runtime（MIT）。许可全文见「开源声明」页。

**English version (footer, short)**

> Speaker diarization powered by open-source components: sherpa-onnx (Apache-2.0), pyannote segmentation-3.0 (© 2023 CNRS, MIT), 3D-Speaker CAM++ (Apache-2.0), and ONNX Runtime (MIT). Full license texts are available on the Open Source Notices page.

**开源声明页长版（中英合并，一份）**

> 本服务的说话人分离功能使用了以下开源组件，各组件依其自身许可使用，本服务与各组件作者无隶属或背书关系：
> · sherpa-onnx（k2-fsa / Next-gen Kaldi）— Apache License 2.0 — https://github.com/k2-fsa/sherpa-onnx
> · pyannote segmentation-3.0（© 2023 CNRS，pyannote.audio 项目；ONNX 转换：k2-fsa）— MIT License — https://huggingface.co/pyannote/segmentation-3.0
> · 3D-Speaker CAM++ 中英模型 `iic/speech_campplus_sv_zh_en_16k-common_advanced`（阿里巴巴通义实验室 3D-Speaker 项目；ONNX 转换：k2-fsa）— Apache License 2.0 — https://github.com/modelscope/3D-Speaker
> · ONNX Runtime（© Microsoft Corporation）— MIT License — https://github.com/microsoft/onnxruntime
> This service's speaker diarization uses the open-source components listed above, each under its own license. No affiliation with or endorsement by the respective authors is implied. Full license texts (Apache-2.0 / MIT) are reproduced below / linked above.

若换 ERes2NetV2，把第三行换为「3D-Speaker ERes2NetV2 中文模型 `iic/speech_eres2netv2_sv_zh-cn_16k-common`（同上）— Apache License 2.0」。若自编译关 TTS，espeak-ng 一行无需出现；若分发官方全量预编译包，须另加 espeak-ng GPL-3.0-or-later 声明并履行其义务（见 §2.1）。

## 4. 隐藏 NC / 未闭环件（同货架避雷）

sherpa 的 release 货架是混合许可超市，官方已警告逐件查（§2.1）。分离相关件中：

| 件 | 许可 | 判定 |
|---|---|---|
| `sherpa-onnx-reverb-diarization-v1` 分割件（与 pyannote 件同目录、同接口） | 非商用。Rev 官方原文：「These models are accessible under a non-commercial license.」【A】https://www.rev.com/blog/introducing-reverb-open-source-asr-diarization ；sherpa 转换包 README 亦标注「Note that it is accessible under a non-commercial license.」【B】https://huggingface.co/csukuangfj/sherpa-onnx-reverb-diarization-v1 | **禁商用，勿选**。名字与接口都像平替，是本管线最像「隐藏 NC」的件 |
| WeSpeaker 中文权重 `wespeaker_zh_cnceleb_resnet34.onnx`（同 embedding 货架） | 随 CN-Celeb 数据集禁商用（03/10 号已核原文） | **禁商用，勿选** |
| CAM++/ERes2Net 的 VoxCeleb 英文件（`*_sv_en_voxceleb_16k.onnx`） | 卡面宽松，但训练数据 VoxCeleb 权利链灰区（03 号） | 中文场景本就不用；勿因同名误选 |
| NeMo TitaNet-S `nemo_en_titanet_small.onnx`（官方文档示例件之一） | CC-BY-4.0，商用须署名（03 号核原文）；英文训练、中文无官方数 | 可商用但须真署名，且中文不占优，不选 |
| pyannote community-1（非 sherpa 件，易混淆） | CC-BY-4.0 + gated | 与本管线的 segmentation-3.0（MIT）是两回事，勿把 CC-BY 义务错记到本管线头上 |
| 官方全量预编译包内嵌 espeak-ng | GPL-3.0-or-later【B】 | 自用无碍；分发须处置（§2.1） |

**未闭环汇总**：① CAM++/ERes2Net 权重原卡 A 级原文未直达（B 级证据充分、存档待补）；② 200k 训练数据构成与授权链未公开，第三方「含 CN-Celeb」说法未证实未否认；③ espeak-ng 在目标部署形态（官方 wheel/自编译）中的实际包含情况本路未直达构建脚本核；④ sherpa release 包内除 seg 件外，embedding 件不附 LICENSE 文件（B 级第三方记录），许可依据全在上游卡面，固化权重时应自行补齐声明文件。除此之外，本管线无 NC、无 CC-BY 强制署名、无激活出网、无 gated 依赖（用 sherpa release 件）。

## 5. 体积 / 中文表现 / 人数硬伤复核

**体积**：推荐组合 seg fp32 5.7MB + CAM++ zh-en advanced 28.3MB ≈ **34MB**（int8 seg 可压到约 29.8MB，但 int8 精度退化官方未报、17 号用 fp32，本路不推荐为省 4MB 换未知退化）。ERes2NetV2 组合 ≈ 77MB。运行时本体（wheel/共享库）体积随平台，本路查不到统一官方数，不编。

**中文表现**（口径分开，不可拼读）：
- embedding 层【A/B，03 号】：CAM++ zh-en advanced 权重 CN-Celeb test EER 5.98%（原卡数经镜像转述）；架构同表 CAM++ CNCeleb 6.78%、ERes2NetV2 6.14%（各架构在 CNCeleb 上分别训练的口径，非发布权重成绩）。多方言 trial CAM++ EER 11.78%——方言会议按此预期。
- 整管线层：**sherpa 官方 DER 查不到**（从未公布）。唯一同栈实测是 17 号合成 fixture：seg fp32 + CAM++ 中文件、未知人数、聚类阈值 0.5，DER@0 **18.1%** / DER@0.25 **10.4%**，11 例人数全对 8 例；合成拼接 gold 使绝对值系统性抬高，只作相对排序，不可与官方会议 DER（如 community-1 AISHELL-4 11.7%@无 collar 全自动）排名。3D-Speaker 官方 AISHELL-4 10.30%/AliMeeting 19.73% 是其自家编排+外挂 pyannote 分割的合体数、口径未声明（01 号），也不是 sherpa 管线成绩，勿借用。
- 速度/内存【17 号实测】：短音频 1 线程 RTF 0.068（14.7x，不含约 0.6s 加载）、RSS 215MB；10 分钟长音频 RTF 0.171、RSS 793–813MB——长音频内存随窗口 embedding 累积是结构性硬伤，Serverless 小内存档须分片/限长。

**人数硬伤**：
- 无全局人数硬顶（聚类不限），但自动定数 = 单个距离阈值一刀切：17 号 thr 0.5→0.7，DER@0 18.1%→33.9%、多人并成 2 人。给准 `num_clusters` 可绕过阈值（官方文档【A】），生产能拿到参会人数先验就给；给错人数的代价官方未公布，查不到。
- 局部分割上限：powerset 10s 窗内 ≤3 个局部说话人、每帧 ≤2 人同说（06 号复核）；3 人同帧、窗内第 4 人无类可表。17 号实测三重叠例只出 2 人、短抢话例无双出，与此一致。
- <1s 短话轮 embedding 全线崩（03 号：1s EER 20–24% 区），须聚合窗 ≥1.5–2s，短轮靠归属推断——这是设计约束不是选件问题。

## 6. 一句话判定

在「愿意页脚署名」的约束下，sherpa 分离管线（segmentation-3.0 MIT + CAM++ zh-en advanced Apache-2.0 + 本体 Apache-2.0）是**署名义务最轻、体积最小、中文 embedding 现成**的一条，页脚一份合并文案即超额履行；它输给首选方案的地方不在许可，在长音频内存、阈值定人数与官方 DER 缺位。商用放行条件：选对件（避开 Reverb/WeSpeaker 中文）、权重与原卡声明落盘存档、分发形态处置 espeak-ng——三件做完即可闭环。
