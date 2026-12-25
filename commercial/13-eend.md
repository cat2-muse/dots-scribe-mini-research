# 13 EEND 家族商用可用性（纯说话人分离选型）

- 日期：2026-12-25
- 硬门槛：商用可用（权重+代码许可原文可核）、中文为主、Serverless 约 1–2 核无 GPU
- 证据分级：**A**=官方仓库/模型卡/论文原文；**B**=第三方转述/转换仓；**C**=搜索未见（查不到，不等于不存在）

## 结论先行

**EEND 家族全员出局，无一可直接进商用生产。** 不是精度问题，是商用落地三道门全卡：

1. **有精度、无权重**：EEND-EDA（Hitachi）、EEND-GLA、EEND-TA（Fano Labs）、EEND-M2F、NTT EEND-VC 均未查到官方公开预训练权重，只有论文/训练代码。要用就得自己找数据重训——那已不是「选型」，是自研项目。
2. **有权重、许可非商用**：DiariZen（EEND-VC 路线，WavLM+Conformer 局部分割）权重明文 CC BY-NC 4.0，且官方写明因训练数据含 research-only/非商用集，权重不得商用。中文 DER 恰恰是它最好（AISHELL-4 9.8%、AliMeeting 12.5%、RAMC 11.0%），但商用硬门槛一票否决。
3. **有权重、许可不明+数据传导脏**：LS-EEND/FS-EEND（西湖大学）是全家族唯一「有权重+CPU 极快」的候选（单线程 RTF 0.028），但上游仓库根目录无 LICENSE 文件、README 无许可章节；「MIT」说法只见于第三方 CoreML 转换仓转述，非上游原文。且其预训练模拟数据源自 Switchboard-2/Cellular、NIST SRE 等 LDC 语料，CALLHOME/DIHARD 微调变体再叠 LDC 数据——即便拿到 MIT 代码授权，权重的数据传导仍需作者书面澄清。按硬门槛「许可不明即出局」，**暂出局，保留为唯一值得发邮件向作者要书面授权的候选**。

附带结构性短板（即使许可解决也要面对）：经典 EEND 系多为 8 kHz 前端（LS-EEND、EEND-EDA 模拟/CALLHOME 体系），中文生产音频多 16 kHz，需重采样且高频信息丢失；除 DiariZen/EEND-TA/M2F 论文外，家族基本无中文 DER 证据；人数上 EDA/GLA 理论灵活但训练人数外性能陡降（如 EEND-EDA 模拟集 4 人 DER 9.26%→5 人 23.11%）。

## 逐项判定表

| 候选 | 公开权重 | 权重许可原文 | 代码许可 | 训练数据传导 | 中文 DER | 人数上限 | CPU 证据 | 判定 |
|---|---|---|---|---|---|---|---|---|
| SA-EEND / EEND-EDA（Hitachi） | 无（README 只有训练 recipe）[A] | 无权重可谈 | 至少部分源文件头注 `Licensed under the MIT license`（Hitachi, Ltd.）[A]；仓库级 LICENSE 未核到 | 模拟混合源自 Switchboard/SRE/CALLHOME 等 LDC 语料（论文）[A]，重训需自备 LDC 授权 | 无 | EDA 灵活生成 attractor，实际受训练人数约束（1–4 人 recipe）；超训练人数陡降 | README 要求 NVIDIA CUDA GPU+Kaldi+Chainer/CuPy，老栈，无 CPU 证据 [A] | **出局：无权重+死栈** |
| EEND-GLA（Hitachi/JHU） | 未查到官方权重/代码仓 [C] | — | 未查到 | 同 EDA 体系 LDC 模拟数据 | 无 | 号称 unlimited（global+local attractor+聚类），块内人数有界 | 论文 RTF 约 0.16–0.38（Small+BW-STB，硬件口径见原文）[B] | **出局：无权重** |
| EEND-TA / EEND-M2F（Fano Labs） | 未查到官方权重/代码发布 [C] | — | 未查到 | 论文用公开集（含 AliMeeting/RAMC 等）；2025 后续作称 80k 小时模拟预训练，数据构成未公开核实 | 论文有：AliMeeting 上 EEND-TA+FT 约 11.41%、M2F 约 13.20%（第三方论文转引）[B] | TA 输出上限固定为 S（论文明示）；M2F 并行 attractor | TA 称比 EDA 快 1.28×，无 Serverless CPU 实测 | **出局：无权重（精度再好也拿不到）** |
| NTT EEND-VC（CHiME 系） | 未查到 NTT 官方权重发布 [C]；仅见强制对齐标签仓等周边 | — | 未查到 | LibriSpeech 模拟+CHiME 微调（论文）[A] | 无（CHiME 为英文远场） | 块内 max 4 人+向量聚类拼全局，理论任意 | 无公开 CPU 证据 | **出局：无权重** |
| DiariZen（BUT Speech@FIT，EEND-VC+WavLM） | 有，HF 多档（base/large s80）[A] | **CC BY-NC 4.0**，模型卡原文：`Model weights: CC BY-NC 4.0 (non-commercial)`，理由为部分训练集 research-only/非商用 [A] | MIT（模型卡原文）[A] | AMI/AISHELL-4/AliMeeting/NOTSOFAR-1/MSDWild/DIHARD3/RAMC/VoxConverse 混合，官方自认传导致 NC [A] | **有且强**：AISHELL-4 9.8%、AliMeeting 12.5%、RAMC 11.0%（collar=0）[A] | 局部分割同时重叠上限 3 人（原版）/4 人（v2），全局靠聚类不限 | 剪枝后 WavLM-Large 63.3M 参数、3.8 GMAC/s，1–2 核 CPU 偏重但可跑性未在本路实测 | **出局：权重 NC，明文禁商用** |
| LS-EEND / FS-EEND（西湖大学） | 有，GitHub README 链 Google Drive ckpt：simu_1-8spk 及 CALLHOME/DIHARD II/III/AMI 四个微调变体 [A] | **上游无原文**：仓库根目录仅 FS-EEND/LS-EEND/RS-EEND 三目录+README，无 LICENSE，README 无许可章节 [A，2026-12-25 核]；第三方 CoreML 仓称「upstream MIT-licensed」[B]，不可作商用依据 | 同左，不明 | 预训练模拟混合源自 Switchboard-2、Switchboard Cellular、NIST SRE 2004–2008（LDC）+MUSAN/RIR [A]；微调再用 CALLHOME/DIHARD（LDC）或 AMI（CC BY 4.0）[A]。LDC 数据商用需 for-profit 会员/授权，非会员仅非商用研究 [B]——AMI 变体也洗不掉预训练的 LDC 传导 | 无（CALLHOME 12.11%、DIHARD III 19.61%、AMI Eval 20.76%，均为英文/多域；8 kHz 前端）[A] | 训练至 8 人，attractor 序列长固定 8；微调变体配置上限 AMI 4/CALLHOME 7/DIHARD 10（第三方导出元数据）[B]；超训练人数陡降 | **强**：AMD EPYC 7742 单线程 RTF 0.028，无 GPU [A]；流式 frame-in-frame-out、约 1s 延迟。1–2 核 Serverless 算力上绰绰有余 | **暂出局：许可不明+数据传导，唯一值得向作者索书面授权者** |
| ESPnet EEND/EEND-EDA recipe | 未查到官方 diarization 预训练权重（Model Zoo 未核到对应条目）[C] | — | ESPnet 代码 Apache-2.0 [B]（代码许可不覆盖权重/数据） | recipe 数据自备 | 无 | 随 recipe | PyTorch CPU 可跑属推断，无证据 | **出局：无现成权重** |
| BUTSpeechFIT/EEND（PyTorch 复现 EDA） | README 只有训练/微调/推理命令，未见权重下载 [A] | — | 未核到 LICENSE 原文 [C] | 模拟会话数据自备（EEND_dataprep） | 无 | 同 EDA | 无 | **出局：无权重** |

### 证据链要点

- **Hitachi EEND-EDA**：官方 README 全文为 Kaldi+Chainer 训练 recipe（mini_librispeech、CALLHOME 1–4 人 EDA），Requirements 明写 NVIDIA CUDA GPU、CUDA 8.0–10.1，无任何预训练模型下载链接。源文件头有 MIT 注记，说明代码可参考，但「能商用的权重」不存在。
  https://raw.githubusercontent.com/hitachi-speech/EEND/master/README.md （2026-12-25 核）
- **LS-EEND**：官方仓 README 给出全部 ckpt 的 Google Drive 链接与 DER 表，但通篇无 License 章节，根目录文件清单无 LICENSE。第三方 `aoiandroid/ls-eend-coreml` 模型卡称上游 MIT 并据此以 MIT 发布 CoreML 导出，同时自认「underlying evaluation and fine-tuning datasets still have their own access and usage terms」——转述不能替代上游授权，且它自己也提示了数据条款问题。
  https://github.com/Audio-WestlakeU/FS-EEND ；https://huggingface.co/aoiandroid/ls-eend-coreml ；论文 https://arxiv.org/html/2410.06670v2 （均 2026-12-25 核）
- **LS-EEND 数据传导**：论文 IV-A 明示模拟混合用 Switchboard-2（Phase I/II/III）、Switchboard Cellular、2004–2008 NIST SRE；真实集 adaptation 用 CALLHOME Part 1、DIHARD II/III Dev、AMI Train。CALLHOME/DIHARD/Switchboard 均为 LDC 分发，LDC 标准条款下非营利/非会员仅限非商用研究，商用需 for-profit 授权；AMI 为 CC BY 4.0 可商用。权重是否构成 LDC 数据的 derivative work 在业界无定论，但 DiariZen 官方正是因同类传导主动把权重定为 NC——这就是本路按硬门槛从严判定的依据。
- **DiariZen**：HF 模型卡 License 节原文三行：源码 MIT、权重 CC BY-NC 4.0、理由为部分训练集 research-only/非商用故权重不能商用。无歧义出局；其代码（MIT）与训练 recipe 可作自研参考，但权重一克都不能进生产。
  https://huggingface.co/BUT-FIT/diarizen-wavlm-large-s80-md （2026-12-25 核）
- **EEND-TA/M2F/GLA/NTT**：本路以「官方权重/代码发布」为关键词多轮检索，只见论文与第三方转引，未见官方权重仓。按「查不到写查不到」记为 C 级未查到；若 Fano Labs/NTT 私下有商业授权渠道，那是商务谈判而非公开选型，不在本路证据范围。

## 未核实项

1. LS-EEND 上游子目录（LS-EEND/、FS-EEND/）内是否存在 LICENSE 文件——本路只核到仓库根目录清单与 README；即便子目录有 MIT，权重的数据传导问题仍在，需作者（西湖大学李晓飞团队）书面确认权重商用授权及 LDC 数据传导立场。
2. Hitachi EEND 仓库级 LICENSE 全文未核（仅核到单个源文件 MIT 头注）；因无权重，不影响判定。
3. ESPnet Model Zoo 是否有未被检索到的 diarization 预训练条目；BUTSpeechFIT/EEND 的 LICENSE 原文。均因无权重不影响判定。
4. EEND-TA/M2F（Fano Labs）、EEND-GLA、NTT EEND-VC 是否存在非公开商业授权——查不到，未核实。
5. LS-EEND 在中文音频（16 kHz 重采样至 8 kHz）上的 DER：无任何公开证据；若未来拿到授权，必须先自测中文 DER 再谈上线，其英文 CALLHOME 12.11% 不能外推中文会议。
6. DiariZen 代码 MIT 部分与自训权重组合的合规路径（用其 recipe+商用干净数据自训）属自研方案，不在本路判定内，仅提示存在。

## 一句话给汇总

EEND 家族商用选型结论：**无可用者**。DiariZen 权重 NC 明文出局；EEND-EDA/GLA/TA/M2F/NTT 无公开权重出局；LS-EEND 算力与形态最适配 Serverless（单线程 RTF 0.028、流式、≤8 人），但上游无许可原文+预训练 LDC 数据传导，硬门槛下暂出局——它是全家族唯一值得发一封邮件向作者要书面商用授权的候选，拿到授权后还须补中文 DER 自测（现为零证据、8 kHz 前端）。
