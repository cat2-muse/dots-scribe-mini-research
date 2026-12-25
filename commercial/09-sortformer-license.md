# 09 Sortformer 全系许可终核

> 分区：商用纯说话人分离选型第 09 路。对象：`nvidia/diar_sortformer_4spk-v1`、`nvidia/diar_streaming_sortformer_4spk-v2`、`nvidia/diar_streaming_sortformer_4spk-v2.1`。cat哥约束：商用硬门槛、中文为主、Serverless 约 1–2 核无 GPU。
> 证据分级：**A**=HF 官方模型卡 / 许可原文 / 官方论文；**B**=第三方转换仓与社区实测；**C**=本文推断。全部 URL 于 **2026-12-25** 访问/检索。本路未跑模型、未下载权重。
> 前置附注（`research/15-sortformer-compare.md`）的说法经终核**全部属实**：v1 确为 NC、v2 确为 CC-BY-4.0、v2.1 确为 NVIDIA Open Model License。各家说法冲突的根源不是谁记错，而是**三个版本用了三套完全不同的许可**，加上转换仓互相抄错（见 §2.4）。

## 结论先行

1. **v1 商用出局，终核定案。**【A】官方卡 YAML `license: cc-by-nc-4.0`，卡尾 Licence 节原文：*"License to use this model is covered by the CC-BY-NC-4.0."* CC BY-NC 4.0 原文 Section 2(a)(1) 只授权 *"for NonCommercial purposes only"*，Section 1(i) 定义 NonCommercial 为 *"not primarily intended for or directed towards commercial advantage or monetary compensation"*。cat哥的付费 Serverless 服务正落在被排除区，无灰色地带。**v1 不进候选，含其任何量化/转换衍生。**
2. **v2 商用过，许可是三者中最「标准」的一个。**【A】官方卡 YAML `license: cc-by-4.0`，卡尾原文：*"License to use this model is covered by the CC-BY-4.0."* CC BY 4.0 无 NC 限制，可商用、可改、可再分发、无 copyleft、授权不可撤销；唯一义务是**分享（Share）权重或其改版时**按 Section 3 署名（保留创作者标识、版权与许可通知、注明修改、附许可链接）。纯内部部署跑 SaaS、不分发权重时署名义务不被触发【C，对原文的直读】，但产品文档里放一行致谢成本为零，建议照放。
3. **v2.1 商用过，但许可是 NVIDIA 自家协议，带撤销与单方更新条款。**【A】官方卡 YAML `license: other` / `license_name: nvidia-open-model-license`，卡尾原文：*"Use of this model is governed by the NVIDIA Open Model License Agreement."* 协议原文（Last Modified: October 24, 2025）明示 *"Models are commercially usable."*、可卖可分发、输出不主张所有权；再分发义务只有给副本 + Notice 文件写固定署名句。但授权是 **revocable**：Section 2.1 规定 NVIDIA 可随时更新协议，使用者须 *"either comply with any updated license or cease Your copying, use, and distribution"*；另有专利/版权诉讼终止、Guardrail 绕过终止、Trustworthy AI 条款并入、赔偿（Indemnity）与特拉华州法律/加州管辖。无收入上限、无用户数上限（通读原文未见此类条款）。对 cat哥这种内网/自有服务部署，实际风险低，但它**不是** CC/Apache 那种不可撤销的标准宽松许可，法务洁癖程度决定接受与否。
4. **4 人是结构性硬上限，超限不是变差是崩塌。**【A】三版输出均为 T×4（80ms 帧 × 4 个 sigmoid 槽）。v2 @1.04s 缓冲档、带后处理：DIHARD III ≤4 人 DER 13.24%（collar 0s、计重叠）vs ≥5 人 **42.56%**；CALLHOME-part2（collar 0.25s、计重叠）4 人 12.44% → 5 人 21.68% → 6 人 28.74%。v2.1 同口径 ≥5 人 41.42%。官方无任何超限兜底（无聚类回退、无分窗链接），卡上 Technical Limitations 只写 *"performance degrades on recordings with 5 and more speakers"*——实际数字比这句话狠得多。
5. **中文：v2.1 有真实中文评测且明显强于 v2；但两者的中文数字都弱于后继 Nemotron-3。**【A】先纠正一个前置研究的错误：**CH109 不是中文**，是 CALLHOME American English Speech（CHAES）109 场双人英文电话子集（模型卡 dataset type 写明 `call_home_american_english_speech` / `CHAES_2spk_109sessions`），research/15 把它标成「中文电话场景」是错的，本路更正。真中文数字只有 AliMeeting Test（普通话、2–4 人、20 条、强制对齐参考、collar 0s、计重叠）：v2.1 @30.4s 近场 11.73% / 远场 13.55%，@1.04s 12.60% / 15.60%；v2 同表 @30.4s 近场 **19.63%** / 远场 **21.09%**——差约 8 个百分点。训练侧三版都含 AISHELL-4，v2/v2.1 另含 AliMeeting-train，但卡上共同警告 *"trained on publicly available speech datasets, primarily in English… Performance may degrade on non-English speech."* 无 AISHELL-4 评测、无中文电话、无中文 >4 人评测（查不到）。
6. **CPU：能跑的证据链存在，1–2 核 x86 的直接证据不存在。**【A+B】官方卡速度只有 GPU（RTX 6000 Ada，batch1：30.4s 档 RTF 0.002、1.04s 档 0.093、0.32s 档 0.180，v2 卡）。v2 官方仓带 Q8_0 GGUF（147MB）+ 官方 NeMo-Speech.cpp 本地运行时，CPU 路径是官方支持的；v2.1 官方卡无 GGUF（查不到），靠社区 transcribe.cpp GGUF（Q8_0 139MB）。社区 M4 CPU 字段 `rtf_m4.cpu: 76.34` 口径未披露（疑为实时倍数、线程数与延迟档均未写），**不能**迁移到 1–2 核 Serverless。关键工程点：低延迟档计算量约为 30.4s 离线档的 46 倍（GPU RTF 0.093/0.002，算术），cat哥离线批处理必须用 30.4s 档，1–2 核上不要承诺流式档。
7. **与后继 Nemotron-3（8 人 / OpenMDW-1.1）相比，对 cat哥几乎没有选 Sortformer 的理由。**【A+C】Nemotron-3 在人数（8 vs 4）、中文（AliMeeting 近/远 6.40%/10.47%，collar 0s、计重叠、强制对齐参考、30.4s 档，见 04 路）、许可干净度（OpenMDW 无撤销/单方更新条款）、官方 GGUF+CPU 证据链上全面占优。Sortformer 仅剩三个窄理由：①只要 ≤4 人且法务只认 CC 这类不可撤销标准许可 → v2（代价是中文 DER 差约 8pp）；②已有 NeMo/Riva/CoreML/ONNX 既有集成不想动；③作 Nemotron-3 的对照基线/备胎。v2.1 被 Nemotron-3 全面支配，v1 被许可直接淘汰。

一句话判定【C】：**许可终核结论是 v1 出局、v2 与 v2.1 商用均可；但选型上 Sortformer 全系只配作备胎/基线，主线应押 Nemotron-3——除非 cat哥对「CC 标准许可」有硬偏好且场景严格 ≤4 人，那时选 v2 并接受中文精度代价。**

---

## 逐版本核查表

### 总表

| | v1 `diar_sortformer_4spk-v1` | v2 `diar_streaming_sortformer_4spk-v2` | v2.1 `diar_streaming_sortformer_4spk-v2.1` |
|---|---|---|---|
| 形态 | 离线（non-streaming） | 流式（AOSC+FIFO） | 流式（AOSC+FIFO） |
| 架构 | 18 层 FastConformer(NEST) + 18 层 Transformer，4 sigmoid 输出【A】 | 17 层 FastConformer(NEST) + 18 层 Transformer，4 sigmoid 输出【A】 | 同 v2【A】 |
| 参数量 | 123M【A，论文表】 | 约 117M【B，论文/二手；卡未写】 | 约 117M【B；卡未写】 |
| **HF license 字段** | **`cc-by-nc-4.0`**【A】 | **`cc-by-4.0`**【A】 | **`other` / `nvidia-open-model-license`**【A】 |
| **商用** | **否（NC）** | **是** | **是（带撤销/更新条款）** |
| 署名义务 | Share 时按 CC §3（但商用已出局） | Share 权重/改版时按 CC §3 | 分发时给协议副本 + Notice 固定句 |
| 再分发 | 仅非商用 | 可，含商用；不得加额外限制 | 可，含出售；可为自有修改另设条款 |
| 输出权利 | 许可未对输出作特别规定 | 同左 | 明示不主张输出所有权 |
| 人数上限 | 4 硬槽位 | 4 硬槽位 | 4 硬槽位 |
| 中文训练 | AISHELL-4 | AISHELL-4 + AliMeeting | AISHELL-4 + AliMeeting（强制对齐 RTTM） |
| 中文评测 | 无 | AliMeeting 近 19.63 / 远 21.09（@30.4s） | AliMeeting 近 11.73 / 远 13.55（@30.4s） |
| 官方 CPU 路径 | 无（卡为 NeMo+GPU 口径） | 官方 Q8_0 GGUF 147MB + NeMo-Speech.cpp | 卡上无；社区 GGUF Q8_0 139MB |
| 官方卡 | https://huggingface.co/nvidia/diar_sortformer_4spk-v1/blob/main/README.md | https://huggingface.co/nvidia/diar_streaming_sortformer_4spk-v2/blob/main/README.md | https://huggingface.co/nvidia/diar_streaming_sortformer_4spk-v2.1/blob/main/README.md |

三张卡现均挂同一公告：*"A new version of Sortformer diarization model Nemotron-3-Diarization has been released, supporting 8 speakers and greatly improved accuracy."*【A】——NVIDIA 官方已把三者都定位为被后继替代的旧版。

### 2.1 v1：CC-BY-NC-4.0，商用出局【A】

- 卡 YAML：`license: cc-by-nc-4.0`；卡尾 Licence 节：*"License to use this model is covered by the CC-BY-NC-4.0. By downloading the public and release version of the model, you accept the terms and conditions of the CC-BY-NC-4.0 license."*
- 许可原文（https://creativecommons.org/licenses/by-nc/4.0/ ，2026-12-25 访问）关键条款：
  - Section 1(i)：*"NonCommercial means not primarily intended for or directed towards commercial advantage or monetary compensation."*
  - Section 2(a)(1)：授权仅限 *"(A) reproduce and Share the Licensed Material, in whole or in part, for NonCommercial purposes only; and (B) produce, reproduce, and Share Adapted Material for NonCommercial purposes only."*
  - Section 3(a)：Share 时须保留创作者标识、版权通知、许可与免责通知、原文链接，注明修改并附许可文本/链接。
- 判定【C】：付费 API/Serverless 服务 = 以货币补偿为目的，明确越界。内部免费自用、研究评测可以；**任何进入 cat哥收费链路的用法（含蒸馏/微调后的衍生权重再分发）都不行**。无需再看它的精度。
- 附带硬伤（即便不谈许可）：离线版单条时长受显存限制，卡上写 RTX A6000 48GB 约 12 分钟上限；无流式；无中文评测数字。DER（计重叠）：DIHARD3-Eval ≤4 人 14.76%（collar 0s，DH3-dev 优化后处理；无后处理 16.28%）；CALLHOME-part2 2/3/4 人 5.85%/8.46%/12.59%（collar 0.25s，CallHome-part1 优化后处理）；CH109（英文双人）6.27% 无后处理 / 6.86% 带后处理（collar 0.25s）。RTFx 仅 GPU（RTX A6000 48GB，batch1，不含后处理）：415–1053×，随数据集而变。

### 2.2 v2：CC-BY-4.0，商用可，中文弱【A】

- 卡 YAML：`license: cc-by-4.0`；卡尾 Licence 节：*"License to use this model is covered by the CC-BY-4.0. By downloading the public and release version of the model, you accept the terms and conditions of the CC-BY-4.0 license."*
- 许可原文（https://creativecommons.org/licenses/by/4.0/ 及 deed https://creativecommons.org/licenses/by/4.0/deed.en ，2026-12-25 访问）关键条款：
  - Section 2(a)(1)：授权 *"reproduce and Share the Licensed Material, in whole or in part"* 与 *"produce, reproduce, and Share Adapted Material"*，**无 NonCommercial 限定**；deed 明示 *"for any purpose, even commercially"*，且 *"The licensor cannot revoke these freedoms as long as you follow the license terms."*
  - Section 3(a) Attribution：**If You Share** 权重（含改版）时须保留创作者标识、版权通知、许可通知、免责通知、原文 URI（合理可行范围内），注明是否修改，并附许可文本或链接；署名方式合理即可，不得暗示 NVIDIA 背书。
  - No additional restrictions：不得施加法律/技术措施限制他人行使许可权利；无 copyleft，自有代码与服务可闭源收费。
- 落地义务清单【C】：①镜像/仓库里随权重放 LICENSE 与署名（"Streaming Sortformer 4spk v2 by NVIDIA, CC BY 4.0" + 原卡链接 + 注明量化等修改）；②产品文档/关于页放一行致谢（非强制但零成本）；③不使用 NVIDIA 商标暗示背书。
- 精度（全部计重叠；DIHARD III collar 0s，CALLHOME/CH109 collar 0.25s；v2 卡表为优化后处理口径）：
  - @1.04s 档：DIHARD III ≤4 人 13.24%、≥5 人 42.56%、全集 18.91%；CALLHOME-part2 全集 10.70%（2 人 6.57%、4 人 12.44%、5 人 21.68%、6 人 28.74%）；CH109（英文）4.88%。
  - @30.4s 档：DIHARD III ≤4 人 13.45%、≥5 人 41.40%；CALLHOME 全集 9.54%；CH109 4.61%。
  - 中文（引自 v2.1 卡的对照表，强制对齐参考、collar 0s、计重叠、后处理口径卡未明示）：AliMeeting 近/远 @30.4s 19.63%/21.09%，@1.04s 19.98%/22.09%。**这是 v2 对 cat哥的最大问题：许可最干净，中文最差。**
- CPU：官方仓文件含 `diar_streaming_sortformer_4spk-v2.q8_0.gguf`（147MB）与 `.nemo`（471MB），卡上给 NeMo-Speech.cpp 本地运行命令（`nemo-speech diarize --model …q8_0.gguf`）【A】。官方 CPU RTF/内存数字：**查不到**。

### 2.3 v2.1：NVIDIA Open Model License，商用可但可撤销【A】

- 卡 YAML：`license: other`、`license_name: nvidia-open-model-license`、`license_link: https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/`；卡尾 Licence 节：*"Use of this model is governed by the NVIDIA Open Model License Agreement."*
- 协议原文（上址，Last Modified / Version Release Date: October 24, 2025，2026-12-25 访问）逐条：
  - 前言确认：*"Models are commercially usable."* / *"You are free to create and distribute Derivative Models."* / *"NVIDIA does not claim ownership to any outputs generated using the Models or Derivative Models."*
  - §2.2 License Grant：*"perpetual, worldwide, non-exclusive, no-charge, royalty-free, revocable (as stated in Section 2.1) license to publicly perform, publicly display, reproduce, use, create derivative works of, make, have made, sell, offer for sale, distribute (through multiple tiers of distribution) and import the Model."*——可卖、可多层分发，但 **revocable**。
  - §2.1 终止/更新：对模型提起版权/专利诉讼则授权终止；绕过 Guardrail 则权利自动终止；*"NVIDIA may update this Agreement to comply with legal and regulatory requirements at any time and You agree to either comply with any updated license or cease Your copying, use, and distribution of the Model and any Derivative Model."*——**单方更新 + 不同意就停用**，这是与 CC/OpenMDW 的本质区别。
  - §2.3 AI Ethics：使用须符合 NVIDIA Trustworthy AI 条款（https://www.nvidia.com/en-us/agreements/trustworthy-ai/terms/ ，2026-12-25 访问）：禁止违法用途，包括 *"illegal surveillance"*、*"illegal collection or processing of biometric information without the consent of the subject where required under applicable law"* 等。正常会议分离服务不触线，但「声纹/生物信息合规」被协议显式挂钩，cat哥产品侧本来就要处理。
  - §2.4：NVIDIA 拥有模型本体；使用者拥有自有 Derivative Models；*"NVIDIA claims no ownership rights in outputs."*
  - §3 Redistribution：可任意介质复制分发（含修改），条件为 §3.1 分发时给协议副本并在 "Notice" 文本文件含固定句 *"Licensed by NVIDIA Corporation under the NVIDIA Open Model License"*；§3.2 的 "Built on NVIDIA Cosmos" 只针对 Cosmos 模型，与 Sortformer 无关；§3.3 可为自有修改加自有版权声明与不同许可条款（前提是整体合规）。
  - §5 商标不授权（合理描述来源除外）；§6 AS IS 无担保；§8 使用者赔偿 NVIDIA；§10 特拉华州法律、加州 Santa Clara 县法院专属管辖；§11 出口管制合规。通读未见收入/用户数/领域上限。
- 判定【C】：商用硬门槛**过**。残余风险是协议层面的：可撤销 + 单方更新意味着长期产品押注的确定性弱于 CC BY（v2）与 OpenMDW-1.1（Nemotron-3）；若 cat哥只做自有服务、不再分发权重，实际义务仅剩合规使用本身。
- 精度（全部计重叠；collar：CALLHOME/CH109 0.25s，DIHARD/AliMeeting/AMI/NOTSOFAR1 0s；AliMeeting/AMI 为强制对齐参考；下表为 v2.1 卡对照表口径，后处理未明示）：
  - @30.4s：DIHARD III ≤4 人 14.84%、≥5 人 38.90%、全集 19.49%；CALLHOME 全集 10.10%（5 人 22.35%、6 人 22.26%）；CH109（英文）5.04%；AliMeeting 近/远 11.73%/13.55%；AMI IHM/SDM 15.90%/17.80%；NOTSOFAR1 SC ≤4 人 15.95%、≥5 人 34.81%、全集 27.07%。
  - @1.04s：DIHARD III ≤4 人 15.09%、≥5 人 41.42%；CALLHOME 全集 11.19%；CH109 5.09%；AliMeeting 近/远 12.60%/15.60%；AMI IHM/SDM 16.67%/20.57%；NOTSOFAR1 SC 全集 28.75%。
  - 注意口径差：Nemotron-3 卡上 v2.1 基线数字更好（如 DIHARD ≤4 人 @30.4s 13.98%，见 04 路），应为优化后处理口径——**同模型两套数字，引用必须标后处理口径，不可混比**【C】。
- CPU：官方卡无 GGUF、无 NeMo-Speech.cpp 章节（与 v2 卡不同，查不到官方 CPU 包）；社区 transcribe.cpp GGUF：F32 471MB / F16 237MB / Q8_0 139MB，AMI IHM test DER（强制对齐 RTTM、collar 0s、计重叠、30.4s 档、dihard3-dev 后处理）F32 14.59% / F16 14.23% / Q8_0 14.73%，同协议 NeMo 参考 14.83%【B】——证明 Q8 量化 DER 漂移小，但这是英文 AMI、非中文、非 1–2 核。

### 2.4 许可说法为什么冲突（溯源）

- 三个官方版本三套许可（NC / CC-BY / NVIDIA 自家协议），任何「Sortformer 是 CC-BY」或「Sortformer 禁商用」的笼统说法都只对其中一版成立【A】。
- 转换仓抄错实证【B】：FluidInference 的 v2.1 CoreML 转换仓元数据标 CC BY 4.0，其镜像仓 humintlabs 明确纠正为应随原模型 NVIDIA Open Model License；反之 v2 的 CoreML/ONNX 转换仓正确标 CC-BY-4.0 并特意声明「不是 v2.1」。只看转换仓必然得出冲突结论。
- 官方卡自身也有复制粘贴错误【A】：v2.1 卡 "How to Use" 示例里 `from_pretrained("nvidia/diar_streaming_sortformer_4spk-v2")` 写的是 v2。引用时以 YAML license 字段 + 卡尾 Licence 节为准，并建议**钉死 commit/revision 并留存许可文本快照**，防上游再改卡【C】。
- 检索中出现过 `cc-by-nc-sa-4.0` 与 v2 名称混排的缓存片段【B】，与当前 main 卡不一致，本路判定为旧缓存/混排，不采信；其历史来源未核实（见未核实项）。

### 2.5 4 人硬上限与超限退化（汇总）【A】

| 口径 | ≤4 人 | 超限 |
|---|---|---|
| v2 @1.04s 带后处理，DIHARD III，collar 0s，计重叠 | 13.24%（219 条） | ≥5 人（5–9 人，40 条）**42.56%** |
| v2 @30.4s 带后处理，同上 | 13.45% | ≥5 人 **41.40%** |
| v2.1 @1.04s，DIHARD III，collar 0s，计重叠 | 15.09% | ≥5 人 **41.42%** |
| v2.1 @30.4s，NOTSOFAR1 SC，collar 0s，计重叠 | 15.95%（3–4 人） | ≥5 人（5–7 人）**34.81%** |
| v2 @1.04s 带后处理，CALLHOME-part2，collar 0.25s，计重叠 | 4 人 12.44% | 5 人 21.68%、6 人 28.74%（样本仅 5/3 条，小样本） |

结构原因：输出固定 4 槽，第 5 人起无槽位，只能被合并/漏检，DER 以 confusion+miss 形式崩塌而非报错。长会议「全程累计 >4 个不同说话人、任一时段 ≤4 人」时 AOSC 缓存淘汰旧身份后 label 是否漂移，官方未说明（查不到），须自测【C】。cat哥若有 >4 人场景，Sortformer 全系直接排除，不存在调参空间。

### 2.6 中文表现（口径标注）【A】

- **CH109 更正**：CALLHOME American English Speech 双人英文电话 109 场，DER（collar 0.25s、计重叠）v1 6.27%（无后处理）、v2 4.61%（@30.4s 带后处理）、v2.1 5.04%（@30.4s）。这是英文电话数字，**不能**作中文证据；research/15 的「CH109 中文 2 人」表述作废。
- 真中文官方数字只有 AliMeeting Test（普通话 2–4 人、20 条、强制对齐参考、collar 0s、计重叠）：v2.1 @30.4s 近 11.73% / 远 13.55%，@1.04s 近 12.60% / 远 15.60%；v2 @30.4s 近 19.63% / 远 21.09%。训练集含 AliMeeting-train 与 AISHELL-4，属同分布评测，真实中文业务音频大概率更差【C】。
- 无 AISHELL-4 DER、无中文电话、无方言、无中文 >4 人数字（查不到）。三卡共同警告以英文为主、非英文可能退化。
- 对照 Nemotron-3（04 路官方卡）：AliMeeting @30.4s 近 6.40% / 远 10.47%（同为 collar 0s、计重叠、强制对齐参考）——比 v2.1 再好约 5.3/3.1 个百分点。中文为主的 cat哥场景下，这是决定性的差距。

### 2.7 CPU 运行可行性证据【A+B+C】

- 官方口径只有 GPU：v2/v2.1 卡 RTF 表（RTX 6000 Ada，batch1）30.4s 档 0.002、1.04s 档 0.093（v2 另有 10s 档 0.005、0.32s 档 0.180）。延迟为输入缓冲延迟，不含计算时间。**官方 CPU RTF/内存：三版均查不到。**
- 路径存在性：v2 有官方 Q8_0 GGUF（147MB）+ 官方 NeMo-Speech.cpp（有 Linux CPU 预编译包，见 04 路核查）；v2.1 有社区 transcribe.cpp GGUF（Q8_0 139MB）与多家 ONNX/CoreML 转换；v1 只有 NeMo/PyTorch 路径且许可出局，不讨论。
- 社区速度数字（均不可直接迁移到 1–2 核 x86 Serverless）：
  - handy-computer GGUF 卡字段 `rtf_m4: {cpu: 76.34, metal: 141.79}`【B】：字段名叫 rtf 但数值 >1，疑为实时倍数（RTFx）；线程数、延迟档、音频均未披露。只能证明「M4 上很快」，不作选型数字。
  - FluidInference CoreML：M4 Max RTFx 低延迟档约 5.7×、30.4s 档约 125.3×【B】——Apple Silicon + CoreML，与 x86 无关，但再次印证延迟档之间计算量差一个量级以上。
  - 某社区 ggml 引擎自述 tuned CPU 约 1305 秒/音频小时（RTF≈0.36）、内存 558MB 平坦【B，单方自述、硬件与线程未明】——量级上提示 F32 路径在弱 CPU 上并不便宜，Q8_0 + 30.4s 档应显著更好，但无实测不下结论【C】。
- 判定【C】：约 117M 参数 + Q8 GGUF 约 140MB，体积与冷启动适合 Serverless 镜像；**可行性大概率成立，但 1–2 核 x86 的真实 RTF 与并发路数必须自测**，且只测 30.4s 离线档（低延迟档计算量约 46 倍，GPU 口径比值）。这与 Nemotron-3 的处境相同（05 路），但 Nemotron-3 的社区 CPU 证据链更厚（单线程 ONNX int8 RTF 0.026 等），Sortformer 这边更薄。

### 2.8 与 Nemotron-3 对比：还有无选 Sortformer 的理由【A+C】

| 维度 | Sortformer v2 | Sortformer v2.1 | Nemotron-3-Diarization（04/05 路） |
|---|---|---|---|
| 许可 | CC-BY-4.0（不可撤销） | NVIDIA Open（可撤销+单方更新） | OpenMDW-1.1（宽松、无撤销条款） |
| 人数 | 4 | 4 | **8** |
| AliMeeting 近/远 @30.4s（collar 0s、计重叠、强制对齐） | 19.63 / 21.09 | 11.73 / 13.55 | **6.40 / 10.47** |
| 参数/官方 GGUF | 约 117M / 147MB | 约 117M / 无官方 | 约 99–100M / 107MB |
| 输出分辨率 | 80ms | 80ms | 10ms 可配 |
| 官方定位 | 已被后继替代公告 | 已被后继替代公告 + 官方基线 | 现行主线 |

剩余理由仅三条窄的：①**许可洁癖**：只要 ≤4 人、且要求 CC 这类不可撤销标准许可、并能接受中文 DER 差约 8pp（对 v2.1）/约 13pp（对 Nemotron-3 近场）→ v2；②**既有集成**：已在用 Riva/NeMo/CoreML Sortformer 管线，迁移成本高于收益；③**对照基线/备胎**：评测 Nemotron-3 时作同范式参照。除此之外，v2.1 被全面支配、v1 被许可淘汰、v2 只剩许可一个卖点。**对 cat哥（中文为主、商用、1–2 核）建议：主线 Nemotron-3，Sortformer v2 仅在「CC 许可硬要求」出现时启用。**

---

## 硬伤

1. **v1 NC 是绝对硬伤**【A】：商用链路零容忍，且衍生权重同样受限；任何「先用 v1 上线再说」都是许可事故。
2. **4 人硬槽位 + 超限 DER 40%+**【A】：不是精度曲线问题，是结构装不下；官方无兜底方案。会议/播客/客服多方通话场景随时踩线，且崩塌形态是静默的（不报错、段表照出、label 全错位）。
3. **中文证据薄且 v2 中文差**【A】：唯一中文官方评测 AliMeeting 20 条同分布小样本；v2 近场 19.63% 对中文业务基本不可用；CH109 是英文，前置研究曾误读，选型时勿再引用为中文证据。
4. **v2.1 许可可撤销 + 单方更新**【A】：§2.1 的 comply-or-cease 条款使长期产品确定性弱于 CC/OpenMDW；另有赔偿、特拉华法律/加州管辖、Trustworthy AI 并入条款。不是不能用，是要知情接受。
5. **CPU 无官方数字、社区数字口径残缺**【A+B】：1–2 核 x86 Serverless 的 RTF、内存、并发全部未知；低延迟档计算量约 46 倍于离线档（GPU 比值），误用流式档会在弱核上直接跌破实时。
6. **同模型多套 DER 口径**【A】：v2 卡带后处理、v2.1 卡对照表后处理未明示、Nemotron-3 卡 v2.1 基线又是另一套；跨卡引用不标口径必然得出错误结论。官方卡还有复制粘贴错误（v2.1 示例写 v2），上游文档质量一般，须钉 revision。
7. **无声纹出口、无人数先验输入**【A】：只有 4 路逐帧概率，身份靠到达序槽位+AOSC 缓存；跨文件/跨段身份对齐、已知人数约束都无官方支持，需自研后处理。

## 未核实项

- v2/v2.1 精确参数量：官方卡未写，本路「约 117M」来自论文/二手【B】；v1 123M 为论文表【A】。
- `cc-by-nc-sa-4.0` 缓存片段的历史来源：未核实是旧版卡、镜像混排还是检索污染；当前 main 三卡字段已终核，历史版本许可是否曾不同、以及「在旧许可下取得的副本」权利状态，本路查不到，不下结论。
- 官方 CPU RTF/内存/并发（三版）、Q8_0 GGUF 在中文集上的 DER 漂移、1–2 核 x86 实测：均查不到，须自测（建议与 Nemotron-3 同机串行交错测 30.4s 档）。
- 长会议累计 >4 人（任一时段 ≤4 人）时 AOSC 淘汰与 label 漂移行为：官方未说明，查不到。
- AISHELL-4 / 中文电话 / 方言 DER：官方未公布，查不到。
- v2.1 是否被 NVIDIA 标注为 Special-Purpose Model（协议 §2.1 相关）：模型卡未见标注，查不到明确声明。
- NeMo 框架代码本身许可与 Riva 部署条款不在本路范围（本路只核权重许可）；若走 NeMo/Riva 路径须另核。
- 本文件为工程选型核查，非法律意见；v2.1 协议的撤销/更新/赔偿条款若进入正式产品，建议法务过目原文。
