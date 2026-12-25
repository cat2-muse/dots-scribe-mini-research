# 15 SortFormer 等端到端 diarization 对比（纯说话人视角）

> 范围：cat哥只测纯说话人（diarization），ASR 精度不比。本路对照 NeMo Sortformer（离线/流式）、DiariZen、经典 EEND/EEND-EDA/EEND-TA 与 dots.scribe-mini，只看 DER、重叠、人数上限、体积、RTF 量级、许可，及生成式 SA-ASR 与判别式 diarization 的结构性差异。本路未跑模型、未下载权重。
>
> 证据分级：**A**=官方模型卡/论文原文；**B**=第三方转述/转换仓/二手汇总；**C**=本文推断或算术。所有 URL 均于 2026-12-25 访问/检索。DER 跨系统比较前必须先看 collar、是否计重叠、参考标注处理——本文件每个 DER 都标注口径，口径不同者**不可直接相减**。

## 结论先行

1. **纯说话人用途下，判别式端到端分离在成本结构上碾压 mini，mini 赢的是协议内 DER 与重叠**【A+C】。Sortformer 流式版约 117M 参数、DiariZen 剪枝后 WavLM 主干 63.3M 参数，mini 约 2.35B——参数量差约 20–37 倍（算术，DiariZen 总参还含 Conformer 头与声纹模型，未全计）。判别式模型逐帧出活动概率、不生成文本；mini 无纯说话人开关，为拿段落必须整段自回归生成含 `text` 的 JSON。
2. **mini 官方 DER 6.26% 不能与 Sortformer/DiariZen 的公开 DER 直接比**【A】。mini 是 DER@0.25s collar、计重叠、六个双语会议 split（AMI/AliMeeting/AISHELL-4 短+长共 2,359 条）宏平均，且六 split 用 `final600`（单说话人段内 600ms 停顿归一化）处理参考；DiariZen 公开表是 collar=0s；Sortformer DIHARD III 是 collar=0s、CALLHOME/CH109 是 0.25s。collar 从 0 放宽到 0.25s 本身就会吃掉大量边界误差。
3. **即便考虑 collar，mini 在 NOTSOFAR-1 上的差距也大得值得实测复核**【A+C】。同一数据集名下：mini DER@0.25s 6.26%（160 场盲测单通道、官方未改参考、计重叠）vs DiariZen DER@collar0 16.7%。10 个百分点差不太可能全由 collar 解释（C 推断），但两者训练数据、参考版本、后处理均不同，未同协议重跑前不能断言 mini 纯分离强 10pp。
4. **人数与流式是判别式的结构性短板/长板分界**【A】。Sortformer 硬上限 4 人，5+ 人 DER 崩塌（DIHARD III ≥5 人 42.61% vs ≤4 人 13.32%，流式 1.04s 延迟档）；DiariZen 本地 powerset 头支持至多 4 人同时重叠、全局靠 VBx 聚类不限总人数；mini 官方卡未给人数上限（30B 报告称主攻 2–8 人、外推 12+，**不可直接迁移到 mini**），但长会议官方自承 label 可能漂移。流式只有 Sortformer 家族原生支持（0.32–30.4s 输入缓冲延迟档位）；DiariZen 是离线管线；mini 是整段离线生成、无流式。
5. **许可上 mini 反而最干净**【A】。mini 权重 Apache-2.0 可商用；Sortformer v2 权重 CC-BY-4.0 可商用需署名（v2.1 换 NVIDIA Open Model License，须核原文）；DiariZen 代码 MIT 但**权重 CC BY-NC 4.0 禁商用**——纯说话人商用选型里 DiariZen 直接出局，Sortformer v2 与 mini 可用。

## 对照表

### 主表：体积 / 人数 / 重叠 / 流式 / 许可 / RTF 量级

| 系统 | 类型 | 参数/体积 | 人数上限 | 重叠处理 | 流式 | 许可（权重） | RTF 量级 |
|---|---|---|---|---|---|---|---|
| **dots.scribe-mini** | 生成式 SA-ASR（Qwen3-ASR-1.7B 蒸馏自 30B） | 约 2.35B（含音频编码器）；BF16 4.70GB；CPU FP32 权重约 9.4GB【A】 | 官方卡未声明上限；20min/次（speech.cpp）、40min（离线 vLLM）【A】 | 段级双出；SOR@0.6s 六 split 81.42%、NOTSOFAR-1 93.02%；overlap F1 77.10%（六 split）【A】 | 否，整段离线生成 | **Apache-2.0**【A】 | 官方无 CPU/GPU RTF 数字【A：卡上无】；含文本生成成本，不可与判别式同口径比（成本拆解见 08 路） |
| **NeMo Sortformer 离线 v1**（diar_sortformer_4spk-v1） | 判别式 E2E，FastConformer+Transformer，sort loss 按到达序排槽 | 123M【A】 | **硬上限 4**（4 个 sigmoid 槽）【A】 | 逐帧多标签，天然可重叠；评估计重叠【A】 | 否（离线版） | 未在本路核实 v1 原文（见未核实项） | 未核实官方数字 |
| **NeMo Streaming Sortformer v2**（diar_streaming_sortformer_4spk-v2） | 判别式 E2E + AOSC 到达序说话人缓存 + FIFO | 约 117M【B】；社区 GGUF F16 237MB / Q8_0 139MB（v2.1 转换）【B】 | **硬上限 4**，5+ 人急剧退化【A】 | 逐帧多标签（80ms 帧、4 路独立活动概率），计重叠【A/B】 | **是**，输入缓冲延迟 0.32/1.04/10/30.4s 多档【A】 | **CC-BY-4.0**【A/B】；v2.1 改 NVIDIA Open Model License【B，转换仓转述】 | GPU（RTX 6000 Ada，batch1）：1.04s 延迟档 RTF 0.093，10s 档 0.005【A】；CPU 官方数字未核实，第三方称 117.7M 在 CPU 上偏慢【B】 |
| **DiariZen**（diarizen-wavlm-large-s80-md-v2） | 混合式：本地 EEND（WavLM-Large 剪枝+Conformer powerset 头）+ WeSpeaker 声纹 + VBx 聚类 | WavLM 主干 316.6M→**63.3M**（80% 结构化剪枝），3.8 GMAC/s 音频【A】；总参含头与声纹未公布；社区 CoreML FP16 分割 152MB+声纹 13MB【B】 | 本地至多 **4 人同时重叠**（16 类 powerset）；全局聚类**不限总人数**【A/B】 | powerset 头原生建模至多 4 人同帧活动【A/B】 | 否，离线管线（16s chunk+全局聚类）【B】 | 代码 MIT；**权重 CC BY-NC 4.0 禁商用**【A】 | 官方 RTF 未核实；由 3.8 GMAC/s 推断 GPU 远快于实时、CPU 需实测【C，弱】 |
| **EEND-EDA / EEND-GLA-Large**（经典学术线） | 判别式 E2E + attractor 生成可变人数 | 6.4M / 10.7M【A，Sortformer 论文表转引】 | attractor 理论不限人数，实际随人数退化【A】 | 逐帧多标签，PIT 训练，原生重叠【A】 | 基础版否；有流式变体（LS-EEND 等）【A】 | 多为论文系统，无本路核实的公开权重许可 | 未核实；参数量级决定其算力远低于上三者【C】 |
| **EEND-TA**（Interspeech 2025） | 判别式 E2E，8 人模拟预训练 8 万小时+ | 未核实 | 预训练模拟至 8 人【A】 | 原生多标签【A】 | 非自回归单模型，流式未声明【A】 | 论文系统，权重/许可未核实 | 论文称推理高效，无本路核实数字 |

来源：mini 官方模型卡 https://huggingface.co/dots-studio/dots.scribe-mini （2026-12-23/24 更新，2026-12-25 访问）；Sortformer 论文 https://arxiv.org/pdf/2409.06656 ；Streaming Sortformer 论文 https://arxiv.org/html/2507.18446v1 及 Interspeech 2025 版 https://www.isca-archive.org/interspeech_2025/medennikov25_interspeech.pdf ；Sortformer v2 模型卡 https://huggingface.co/nvidia/diar_streaming_sortformer_4spk-v2/blob/main/README.md ；DiariZen 模型卡 https://huggingface.co/BUT-FIT/diarizen-wavlm-large-s80-md-v2 （2026-12-25 访问）；DiariZen CoreML 转换卡 https://huggingface.co/nikioth/diarizen-wavlm-large-s80-md-v2-coreml ；EEND-EDA https://arxiv.org/html/2005.09921 ；EEND-TA https://www.isca-archive.org/interspeech_2025/broughton25_interspeech.pdf 。

### DER 表（口径逐行标注，不可跨行直接相减）

| 系统 | 数据集 | DER | collar | 计重叠 | 备注 |
|---|---|---|---|---|---|
| mini | 六双语 split（AMI/AliMeeting/AISHELL-4，2,359 条，短≤60s+长约10min） | **6.26%** | 0.25s | 是 | `final600` 参考归一化；vLLM BF16+XGrammar+AntiRep【A】 |
| mini | NOTSOFAR-1（160 场盲测单通道） | **6.26%** | 0.25s | 是 | 官方未改参考【A】 |
| Streaming Sortformer（论文档，1.04s 延迟+后处理） | DIHARD III Eval ≤4 人 | 13.32% | 0s | 是 | ≥5 人 42.61%、全集 18.97%【A】 |
| Streaming Sortformer（同上） | CALLHOME-part2 全集 | 10.79% | 0.25s | 是 | 2 人 6.43%、4 人 12.40%、6 人 27.78%【A】 |
| Streaming Sortformer（同上） | CH109（2 人） | 5.09% | 0.25s | 是 | 中文电话场景【A】 |
| Sortformer 离线 v1（sort loss+后处理） | DIHARD III ≤4 人 / CALLHOME-part2 2 人 | 17.10% / 6.52% | 0s / 0.25s | 是 | 论文表；同表 EEND-EDA 15.55%/7.83%（6.4M）、EEND-GLA-Large 13.64%/7.11%（10.7M）【A】 |
| DiariZen large-s80-v2 | AMI / AISHELL-4 / AliMeeting | 13.9% / 10.1% / 10.8% | **0s** | 模型卡未明示 | 同表 pyannote v3.1 为 22.4/12.2/24.4【A】 |
| DiariZen large-s80-v2 | NOTSOFAR-1 / DIHARD3 / VoxConverse / MSDWild / RAMC | 16.7% / 14.5% / 9.1% / 15.8% / 11.0% | **0s** | 同上 | 训练集含这些语料的公开集（AMI、AISHELL-4、AliMeeting、NOTSOFAR-1、MSDWild、DIHARD3、RAMC、VoxConverse 远场单通道）【A】 |
| EEND-TA | DIHARD III / AMI-SDM / AMI-Mix | 14.49% / 15.16% / 11.04% | 摘要未明示 | 未明示 | AliMeeting-near 8.55%、far 11.41%、RAMC 10.43%【A，口径待核】 |

**读表纪律**【C】：mini 的 6.26% 占了三重协议便宜——0.25s collar、六 split 用 final600 抹平短停顿、且是自家选的会议 split 宏平均；DiariZen/Sortformer 的 DIHARD/AMI 数字是 collar=0 的硬口径。反过来，DiariZen 训练语料与评测语料同源（不同 split），mini 训练数据不公开，两边都有「见过同分布」的嫌疑、程度不可比。唯一近似同名对照是 NOTSOFAR-1（mini 6.26%@0.25s vs DiariZen 16.7%@0s）：差距足够大，值得在实测路用**同一 collar（0 与 0.25 双报）、同一参考**重跑判定，而不是引用任一方的表。

附注【B】：NVIDIA 已有 Sortformer 后继 Nemotron-3-Diarization（约 100M、8 人、流式+离线，2026-09-23 发布，二手报道称 DIHARD III 全集 DER 12.73%、CALLHOME-part2 9.10%、AMI SDM 11.14%，collar 口径 DIHARD/AMI 为 0s、CALLHOME 为 0.25s，许可 OpenMDW 1.1）。本路仅见二手转述（https://thinkscribe.ai/en/blog/nvidia-nemotron-3-diarization-explained ，2026-12-25 检索），未核官方卡，不进主表；若属实，判别式一侧的 4 人硬上限已被 8 人档补上，选型时应优先核它而非只看 Sortformer v2。

## 结构性差异：生成式 SA-ASR vs 判别式 diarization

| 维度 | mini（生成式 SA-ASR） | Sortformer / EEND（判别式 E2E） | DiariZen（混合式） |
|---|---|---|---|
| 输出形态 | 自回归生成 JSON 段表（speaker/start/end/text），段是生成出来的【A】 | 逐帧（80ms）每槽活动概率，阈值+后处理成段【A/B】 | 本地 powerset 概率+声纹聚类成段【A/B】 |
| label 身份锚点 | 靠上下文记忆维持编号，官方自承长会议可能漂移【A】；无声纹向量可事后校正 | Sortformer 按到达序定槽、AOSC 缓存帧级嵌入锚定身份【A】；槽位即身份，漂移形态是槽位混淆而非编号游走【C】 | 声纹 embedding+VBx 全局聚类，身份有显式向量、可查可调阈值【B】 |
| 人数上限 | 无硬槽位上限，软上限由 context/输出 token 预算与漂移决定【A/C】 | 硬槽位上限（Sortformer 4），超限不是变差而是结构性装不下【A】 | 本地重叠上限 4、全局人数不限【A/B】 |
| 长音频 | 单遍上限 20/40min，超限切段则编号清零、跨段需外部对齐；截断/早停/重复会整段丢尾【A】 | 流式版状态有界（缓存+FIFO），理论时长不限；离线版受显存/分块约束【A/C】 | 分块+全局聚类，时长靠聚类规模扩展，离线任意长【C】 |
| 流式/延迟 | 无；整段生成完才有结果，延迟=全长生成时间【A/C】 | 原生流式，0.32s 起输入缓冲延迟【A】 | 无原生流式【B】 |
| 失败形态 | 全有全无：JSON 不闭合/截断→整条段表不可用；重复段刷屏【A/C】 | 局部错误：某帧概率错只伤局部，DER 平滑退化【C】 | 局部+聚类错误：聚类阈值错会整人合并/拆分【C】 |
| 置信度/可调性 | 无逐帧概率、无 embedding、无阈值可调（人数先验除外）【A/C】 | 有逐帧概率，可调阈值/后处理换 miss/FA 平衡【A】 | 有概率+聚类参数（AHC/VBx 阈值）可调【B】 |
| 边界精度来源 | TM2S 时间标记（每 2s）锚定后生成秒数，边界是「写」出来的【A】 | 帧级分类边界，分辨率=帧移（Sortformer 80ms、DiariZen 20ms）【B】 | 同左 |
| 文本税 | 纯说话人也要付全部文本 decode 成本，无关文本开关【A】 | 无文本，成本只与音频时长成正比【C】 | 无文本【C】 |
| 语言依赖 | 中英会议训练，非中英纯分离质量无承诺【A/C】 | Sortformer 以英文语料为主，模型卡提示非英文可能退化【B】；CH109 中文 2 人 DER 5.09%@0.25s 是反例锚点【A】 | 训练含 AISHELL-4/AliMeeting/RAMC 中文远场集【A】 |

一句话【C】：判别式把 diarization 当逐帧分类，身份、概率、阈值都是显式可控的工程量，代价是槽位/聚类结构上限；生成式把 diarization 当「写段表」，用语言模型式上下文换重叠双出与软人数上限，代价是 label 漂移、截断全损、无概率可调、且纯说话人要替文本买单。

## 与纯说话人七问的关系

按改向后的七问（DER / 重叠 / 人数 / label 稳定 / 能否关文本只出说话人 / 文本生成成本占比 / 与纯分离管线对比）逐条落点：

1. **DER**：本路主答——公开数字口径互不兼容（collar 0 vs 0.25s、final600、split 选择），mini 6.26% 不能直接宣称胜过 DiariZen/Sortformer；NOTSOFAR-1 同名差距（6.26 vs 16.7）是唯一值得同协议复测的强信号。
2. **重叠**：三方都原生支持重叠（mini 段级双出 SOR 81–93%【A】；Sortformer/EEND 逐帧多标签【A】；DiariZen powerset 至多 4 人同帧【A】）。mini 的重叠指标是自创 SOR 口径，与判别式无共同标尺，实测须统一用 overlap 区域 DER/召回。
3. **人数**：Sortformer 硬顶 4 人是纯分离选型的硬伤（5+ 人 DER 42%+【A】）；DiariZen 全局不限人数；mini 无硬顶但长会漂移。cat哥场景若常超 4 人，Sortformer v2 直接排除（或核 8 人后继 Nemotron-3-Diarization，见附注）。
4. **label 稳定**：判别式身份有显式锚（槽位+AOSC 缓存 / 声纹聚类），mini 靠生成记忆、官方自承漂移【A】。长音频 label 一致性是 mini 相对判别式的结构性弱项，须按时长分桶测。
5. **能否关文本**：判别式天生只有说话人；mini 无开关【A】。这是纯说话人用途下 mini 相对本路全部对照的根本劣势。
6. **文本成本占比**：本路只给量级锚——判别式 63–123M 参数逐帧前向 vs mini 2.35B 自回归生成，参数差 20–37 倍【A+算术】；文本 decode 占 mini 延迟的比例归 08 路拆解。
7. **与纯分离管线对比**：本路即此问的端到端一侧；结论是「商用+≤4 人+要流式→Sortformer v2（CC-BY-4.0）；商用+多人+离线→mini 是少数 Apache 选项但要付文本税与漂移风险；DiariZen 精度强但权重禁商用，只作研究标尺」。与 sherpa/pyannote 聚类管线的对比归其他路。

## 未核实项

- Sortformer v1 权重许可原文未核（检索片段出现 cc-by-nc-sa-4.0 字样但与 v2 卡混排，不敢采信）；v2.1 的 NVIDIA Open Model License 仅见转换仓转述【B】，商用前须读原文。来源：https://huggingface.co/handy-computer/diar_streaming_sortformer_4spk-v2.1-gguf/blob/main/README.md （2026-12-25 检索）。
- DiariZen 总参数量（含 Conformer 头、WeSpeaker 声纹）、官方 RTF（CPU/GPU）、DER 表是否计重叠：模型卡未明示，本路未编数字。
- DiariZen/Sortformer 在中文会议（AliMeeting/AISHELL-4）与 mini 同 collar、同参考的 DER：无公开同协议数据，须实测路自跑（注意 DiariZen 权重禁商用、Sortformer 4 人上限对会议集的影响）。
- EEND-TA 的 collar/重叠口径、权重是否公开、许可：仅核到论文摘要数字。
- Nemotron-3-Diarization（8 人后继）全部数字与许可仅二手来源【B】，未核 NVIDIA 官方卡；若后续选型引用，必须先核原文。
- mini 人数上限、非中英音频纯分离 DER、GGUF/CPU 路径 DER 与 BF16 vLLM 口径的差：官方卡未给，本路不推测。
- Sortformer CPU RTF 官方数字未核实；社区 GGUF 卡的 `rtf_m4` 字段数值（cpu 76.34/metal 141.79）疑为实时倍数而非 RTF，口径不明，未采用。来源：同上 GGUF 转换卡【B】。
