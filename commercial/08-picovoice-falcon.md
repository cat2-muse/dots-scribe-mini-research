# 08 Picovoice Falcon：商用纯说话人分离选型

> 调研日期：2026-12-25。对象：Picovoice Falcon Speaker Diarization（离线 SDK，纯分离、与 ASR 解耦）。
> 适配前提：cat哥，Serverless 约 1–2 核、无 GPU、中文为主、商用硬门槛、关心内网不出网。
> 证据分级：**A**=官方原文（picovoice.ai / 官方 GitHub）；**B**=独立同行评测/论文；**C**=第三方转述官方定价页（官方定价页本次抓取无可提取文本，未能逐字核对，见未核实项）；**D**=基于 A/C 的推论，已标注。

## 结论先行

**判定：技术形态几乎为 cat哥 量身定做，但许可与出网两条硬伤使它不能直接进生产主线；列为「谈判型候选」，先谈后用，不谈不用。**

1. **算力/体积是全场最优档（A）**：官方基准单核 0.02 core-hour 处理 1 小时音频（即单核 RTF≈0.02、约 50 倍实时），峰值内存 0.1 GB，无 GPU 要求，Linux x86_64 有 Python/C SDK。1–2 核 Serverless 跑它绰绰有余，冷启动与内存都不是问题。
2. **纯分离、批处理、人数无上限、宣称语言无关（A）**：输入完整音频文件，输出 `{speaker_tag, start_sec, end_sec}` 段列表；不做转写、不吃文本税；官方称无需预知人数、无人数上限、语言无关且中途换语言可分。**但中文无任何公开 DER 证据**（官方基准只有 VoxConverse 英文子集；独立评测也未测中文集），中文效果是「原理上应成立、数字上空白」。
3. **精度宣称与独立评测打架（A vs B）**：官方 VoxConverse 英文 DER 10.3%、JER 19.9%，仅次于 pyannote 的 9.0% DER 且 JER 反超；但独立 SDBench（Interspeech 2025）测 Falcon v1.0.1 为参测系统里 DER 最高。版本差（v1.0.1 vs 现 v2.1.0）可能解释一部分，但「官方数字不可全信、必须自测」是结论。
4. **内网不出网：不成立（A，硬伤）**。推理 100% 本地、音频不出机；但 AccessKey 校验**需要联网连 Picovoice license servers**，且条款写明用量数据先存本机、联网时推送回 Picovoice 服务器。纯内网/气隙部署按现行公开条款跑不起来，除非企业合同另行给出离线许可（公开渠道查不到此选项）。
5. **Serverless 弹性扩容：大概率不按实例爆费，但按分钟封顶（C+D）**。公开计划口径是「年费 + 每月分钟配额」（Foundation $6,000/年、Enterprise $30,000/年，Falcon 均 25,000 分钟/月，第三方转述），不是按席位/设备/实例计价；多实例共用同一 AccessKey 应是聚合扣分钟。真正的爆点是配额天花板：25,000 分钟/月≈416 小时/月，超额怎么收费公开渠道查不到；且每个新实例冷启动都要过一次联网校验，校验频率/宽限期/并发上限均未公开。
6. **商用门槛是年费制且不便宜（C）**：Free 仅限非商用（Falcon 250 分钟/月）；Foundation $6,000/年有初创资格限制（成立 ≤5 年、≤20 人、融资 <$50M，第三方转述）；Enterprise $30,000/年起、定制条款。配额用满时等效 $0.02/分钟（Foundation）或 $0.10/分钟（Enterprise）；用量低时固定年费摊薄极差。

一句话：**Falcon 是「引擎完美、商务别扭」的典型**——若 cat哥 的量级在每月数百小时内、且能接受实例出网校验、且谈得下企业条款（含超额价与 SaaS 转供许可），它是纯分离的最省算力方案；若内网不出网是硬约束或量级远超 416 小时/月，直接排除，不必再测精度。

## 证据

### 1. 形态：离线 SDK、平台、CPU、体积、人数、流式（A）

- **定位**：on-device speaker diarization engine，与转写完全解耦，可配任意 STT；输出带时间戳的说话人段。官方原文："Falcon is decoupled from transcription entirely… outputs timestamped speaker segments"（https://picovoice.ai/platform/falcon/ ，2026-12-25 查）。
- **平台**（官方 GitHub README，v2.1.0，2026-12-21 发布）：Linux (x86_64)、macOS (x86_64, arm64)、Windows (x86_64, arm64)、Raspberry Pi (3, 4, 5)、Android、iOS、Chrome/Safari/Firefox/Edge（https://github.com/Picovoice/falcon ，2026-12-25 查）。SDK 有 Python（`pip3 install pvfalcon`）、C、Web、iOS、Android。
  - **注意**：Linux 只列 x86_64，**未列 Linux arm64**（树莓派是单独条目）。Serverless 若用 ARM 实例（如 Graviton），公开支持矩阵里没有对应条目——属未核实项，选型时按「不支持」处理直至官方确认。
- **CPU 要求**：官方称无需 GPU、标准硬件即可（含树莓派）；v2.0.0（2025-12-09）新增可选 GPU/多核支持，单核可跑（同上 GitHub Releases）。具体指令集要求（AVX2 等）公开渠道查不到。
- **算力与内存**（官方开源基准仓，Ubuntu 24.04 + Ryzen 7 5700X）：Falcon 2 core-hour 处理 100 小时音频（pyannote 442），峰值内存 0.1 GB（pyannote 1.5 GB）（https://github.com/Picovoice/speaker-diarization-benchmark/ ，2026-12-25 查）。折算单核 RTF≈0.02。官方博客同口径："It can process 100 hours of audio within 2 hours using a single CPU core"（https://picovoice.ai/blog/speaker-diarization/ ，2025-10-24 发布，2026-12-25 查）。
- **模型体积**：官方未公开 `falcon_params.pv` 模型文件大小（查不到，不编）。可确认的只有运行时峰值内存 0.1 GB（A）；个别官方 beta 页图表标注 116.8 MB，语境为内存对比而非模型文件（C，不作模型体积引用）。
- **人数上限**：官方原文 "There is no limit on the number of speakers… works with an unlimited number of speakers"，且无需预先输入人数（https://picovoice.ai/platform/falcon/ FAQ，2026-12-25 查）。API 层面公开示例只有 `process_file(audio_path)`，未见 min/max speakers 参数文档——即**没有可调的人数先验入口**（查不到，见未核实项）；已知 2 人客服场景想强制 num_speakers=2，公开 API 做不到。
- **流式与否**：**批处理，非流式**。官方原文："Falcon Speaker Diarization is a batch engine — it processes completed audio files." 流式是另一个产品 Bluebird（宣称 <250ms），不在本路范围、需另行采购评估（同上 FAQ）。
- **音频格式/时长**：WAV、MP3、FLAC、Ogg、WebM；无硬性时长上限（官方博客 FAQ，A）。采样率要求公开页未明示（查不到）。
- **跨文件 label**：官方明确不跨文件传递信息，同一人在不同文件里 tag 可不同（产品页 FAQ，A）——纯分离的正常语义，跨会议身份需另配 Eagle 声纹识别（另一付费引擎）。

### 2. 精度：官方宣称 vs 独立评测（A vs B）

**官方（A，自家基准仓）**：VoxConverse **英文子集** test 集：

| 引擎 | DER | JER |
|---|---|---|
| pyannote.audio | 9.0% | 27.4% |
| **Picovoice Falcon** | **10.3%** | **19.9%** |
| Amazon Transcribe | 11.1% | 29.8% |
| Azure STT | 15.7% | 30.1% |
| Google Enhanced | 24.0% | 57.6% |
| Google Cloud | 50.2% | 83.4% |

来源：https://github.com/Picovoice/speaker-diarization-benchmark/ （2026-12-25 查）。口径注意：基准仓 README 未写 DER 的 collar/overlap 处理细节（是否计重叠语音、容忍窗多少，查不到），与 pyannote 官方口径（通常 DER@0.25s collar）不可直接横比；且这是厂商自测自家产品，权重打折。

**独立（B）**：SDBench（Argmax，Interspeech 2025，arXiv:2507.16136）测 **Falcon v1.0.1**（M2 Ultra）：参测 6 系统中 **DER 最高**、速度第二；因免费层用量限制只测了 13 个数据集中的 CALLHOME 与 AMI-IHM 两个（https://arxiv.org/html/2507.16136v2 及 https://www.isca-archive.org/interspeech_2025/durmus25_interspeech.pdf ，2026-12-25 查）。论文定性："proprietary systems such as Picovoice improve efficiency for practical on-device deployment at the cost of accuracy"。

**怎么读这两组数字（D）**：官方 10.3% 是单数据集（VoxConverse 英文、会议/访谈类）+ 自家口径；独立评测是电话（CALLHOME）+ 会议（AMI-IHM）且版本旧一整代（v1.0.1，2023 年底 vs 现 v2.1.0，v2.0 宣称 "Improved engine performance"）。两者不直接矛盾，但共同指向：**Falcon 的卖点是效率不是精度天花板，真实 DER 大概率随场景在 10%–25%+ 间漂移**，采购前必须用 cat哥 自己的中文音频自测（免费层 250 分钟/月足够做一轮 DER 自测，但注意免费层非商用、且 SDBench 的教训是免费配额测不了大集）。

### 3. 中文支持证据（A 宣称，数字空白）

- 官方宣称语言无关："a transcription-engine-agnostic and language-independent Speaker Diarization engine"；"it works even when speakers switch languages mid-conversation"（https://picovoice.ai/blog/speaker-diarization/ ，A）。官方 beta 页甚至点名 Mandarin："whether they're speaking English, Mandarin, Arabic, or switching languages mid-conversation"（https://pv-beta.net/blog/speaker-diarization-vs-speaker-recognition-identification/ ，2026-12-25 查；beta 域名，证据等级按 A- 处理）。
- **但没有任何中文 DER/JER 公开数字**：官方基准只有 VoxConverse 英文子集（基准仓原文："we specifically employ the English subset"）；SDBench 含中文集 AliMeetings/AISHELL-4，但 Falcon 因配额只测了 CALLHOME/AMI-IHM，中文集未测（B）。
- 原理上分离靠声纹特征而非语言内容，中文不应有系统性劣势（D）；风险在训练数据分布（电话/会议英文为主时，中文的韵律与停顿模式可能影响切分）。**结论：中文「宣称支持、无数字背书」，自测是采购前置条件。**

### 4. 定价模式（C 为主，官方页未能逐字核对）

官方定价页 https://picovoice.ai/pricing/ 本次抓取无可提取文本；官方 llms.txt 只确认结构："Foundation Plan: Subsidized startup plan for new customers"、"Enterprise Plan: Custom plans for enterprises…"（https://picovoice.ai/llms.txt ，2026-12-25 查，A）。以下数字为多个第三方 2026 年转述官方定价页的一致口径（C），引用时须注明非官方逐字核对：

| 计划 | 年费 | Falcon 配额 | 资格/性质 |
|---|---|---|---|
| Free | $0 | 250 分钟/月 | 严格非商用（个人项目） |
| Foundation | $6,000/年 | 25,000 分钟/月 | 初创限定：成立 ≤5 年、≤20 人、融资 <$50M；商用 |
| Enterprise | $30,000/年起 | 25,000 分钟/月（转述称与 Foundation 同配额，差异在 SLA/定制/支持） | 定制条款，联系销售 |

来源（均为 2026-12-25 查）：https://www.exploreai.directory/tools/picovoice ；https://www.activepieces.com/blog/picovoice-pricing-2026-free-foundation-enterprise ；https://picovoice.software.informer.com/（该镜像列明 Free/Foundation/Enterprise 三档 Falcon 分别 250 / 25K / 25K 分钟每月）。

- **计价单位**：年费订阅 + 按引擎的月度分钟配额，**不是按席位、不是按设备、不是按调用次数**（Falcon 按音频分钟计；Porcupine/Rhino 等唤醒类引擎按月活用户计，与 Falcon 无关）。配额用满等效单价：Foundation $6,000/(25,000×12)=**$0.02/分钟**；Enterprise **$0.10/分钟**（D，算术）。
- **超额价查不到**：配额用完是硬停、降级还是按量加收，公开渠道无一手说法；SDBench 只测 2/13 数据集的事实（B）暗示免费层超额即不可用。商用超额条款必须进合同问清。
- **免费层存续有冲突信号（C）**：部分 2026 年第三方称 Free Tier AccessKey 已于 2026-06-30 后停用、无非商用替代档；另一些仍列 Free $0。官方 GitHub README 现行措辞已改为 "To continue using Picovoice after your trial… reach out to our Enterprise Sales Team"（A），与「免费转试用+销售」方向一致。**按「免费仅供短期评估、不可依赖」处理。**
- 仓库 Apache-2.0 只是 SDK 绑定/demo 代码许可，引擎二进制与模型是专有许可、靠 AccessKey 授权——**不要误读为可商用开源**（A：GitHub License 字段 Apache-2.0 + README AccessKey 章节并存）。

### 5. 关键核查一：激活/许可校验是否需出网（A，硬伤实锤）

官方 GitHub README 原文（https://github.com/Picovoice/falcon ，2026-12-25 查）：

> "You would need internet connectivity to validate your AccessKey with Picovoice license servers even though the speaker recognition is running 100% offline. AccessKey also verifies that your usage is within the limits of your account."

条款侧（官方 Terms，beta 镜像 https://pv-beta.net/docs/terms-of-use/ ，Last updated Mar 18, 2026，2026-12-25 查；官方 llms.txt 指向 https://picovoice.ai/docs/terms-of-use/ 为正式地址）：

> "Picovoice may collect data strictly necessary for purposes of usage reporting, billing, and fraud prevention and detection."
> "Services may automatically store usage data on the device on which it is embarked until it next connects to the Internet. If and when the device is connected to the Internet, the usage data will be pushed to a Picovoice server."

解读（D）：

- **音频不出机**（隐私叙事成立），**但用量元数据出机、且初始化校验要出网**。对「内网不出网」是两层伤：①气隙/纯内网实例无法完成校验，大概率初始化即失败（失败模式——硬失败还是宽限期——公开渠道查不到）；②即使放行出网，也等于在客户内网里埋一个向加拿大厂商回传用量数据的通道，政企/合规场景很难过审。
- 校验频率（每次初始化？每日？每次 process？）、断网宽限时长、校验失败行为，**全部查不到**。历史 FAQ 措辞（2022 年 HN 引官方定价页 FAQ，C）："Picovoice engines call home servers to stay active and report the consumption for billing purposes only"——"stay active" 暗示不是一次性激活，而是持续保活型校验。
- 公开渠道**查不到离线许可文件/私有 license server/气隙部署选项**。企业合同能否谈出离线授权，只能问销售，不能假设。

### 6. 关键核查二：Serverless 弹性扩容下许可怎么算（C+D）

- **不按实例计费（大概率）**：计价单位是账户级月度分钟配额（见第 4 节），AccessKey 是账户凭证；N 个 Serverless 实例共用同一 AccessKey 处理音频，应聚合扣减同一配额池，不会因扩容实例数乘上年费。这是与「按设备/按席位」型 SDK 的本质区别，对 Serverless 是利好（D，基于 C 的计价结构推论；官方无 Serverless/容器专项条款公开文本，合同须确认）。
- **真正的扩容风险在别处**：
  1. **配额天花板**：25,000 分钟/月≈416 小时/月。cat哥 若月处理量超此数，公开计划无路可走，只能企业谈判扩配额，价格未知——这是量级生死线，先算自己的月分钟数再谈其他。
  2. **冷启动校验**：每个新实例初始化都要联网校验（A）。Serverless 高频冷启动 = 高频出网校验：延迟、校验服务可用性、并发初始化限流，全部未公开；校验服务挂了等于分离功能全挂（单点外部依赖，与「离线 SDK」的直觉相反）。
  3. **密钥分发**：AccessKey 须注入每个实例且官方要求保密（A："You must keep your AccessKey secret"）；密钥泄露=配额被盗刷。
  4. **转供/SaaS 条款**：Terms 限制 "sublicensing, renting, leasing, transferring to third parties, or allowing third parties to use the Services on your behalf without Picovoice's written consent"（A-，beta 镜像条款）。cat哥 若把分离作为自有服务的一部分卖给终端客户，是否触发此条、是否需要书面同意，**必须在合同里写清**，不能默认可以。
  5. **平台**：Linux 仅 x86_64（A）；ARM Serverless 实例无公开支持。
- 算力侧无风险：单核 RTF≈0.02（A），1–2 核实例处理 1 小时音频约 1–2 分钟量级（D，含 IO 估算），内存 0.1 GB，Serverless 规格随便给都够；瓶颈永远是配额与校验，不是 CPU。

## 硬伤清单（按杀伤力排序）

1. **出网校验与内网不出网直接冲突（A）**：初始化需连 Picovoice license servers，用量数据回传。气隙部署公开无解；合规内网需为它单开出网通道并接受元数据外发。
2. **配额天花板低且超额价黑箱（C）**：商用档 25,000 分钟/月封顶，超额收费/行为查不到；量级超 416 小时/月即被迫企业谈判，无公开价锚。
3. **年费门槛高、与用量脱钩（C）**：$6,000/年（且有初创资格门）或 $30,000/年起；低用量时等效单价远超云 API 按分钟价，纯分离为它付这个固定费要算账。
4. **中文零数字（A/B）**：语言无关是宣称，中文 DER 无任何公开实测；官方数字仅 VoxConverse 英文且口径不全，独立评测（旧版）DER 垫底。
5. **黑盒不可调（查不到）**：人数先验、切分阈值、重叠语音处理、collar 口径均无公开控制面；效果不合预期时没有调参手段，只能换引擎。重叠说话人输出形态（是否支持同一时刻多 tag）公开文档未明示。
6. **Linux arm64 缺席（A）**：Serverless ARM 实例无公开支持条目。
7. **免费层不可依赖（C 冲突信号）**：可能已转试用制；评估窗口与配额（250 分钟/月）只够小样本自测。

## 未核实项（查不到，禁止编，采购前逐项问销售/自测）

- 官方定价页逐字原文（本次抓取无可提取文本）：$6,000/$30,000 年费、25,000 分钟配额、Foundation 资格条件均为第三方转述（C），签约前以官方报价单为准。
- 超额计费：配额用完硬停还是加收、加收单价、配额扩容阶梯价。
- AccessKey 校验细节：频率、断网宽限期、失败模式、并发初始化上限、校验服务 SLA；企业合同是否有离线许可/私有校验选项。
- Serverless/容器专项条款：多实例共用 AccessKey 是否合规、是否按实例另计「设备数」、SaaS 转供终端客户的书面同意口径。
- 模型文件体积、采样率要求、CPU 指令集要求、Linux arm64 支持计划。
- API 可调参数：min/max speakers、阈值、重叠语音输出形态、段最小长度。
- 中文（普通话/方言/中英混说）DER/JER——无公开数据，只能自测；建议用免费/试用配额跑 cat哥 真实场景音频（会议、客服、访谈各取样），与现有方案同集对比后再谈钱。
- v2.x 精度改进幅度：v2.0.0 只写 "Improved engine performance"，无新基准数字公开；SDBench 的 v1.0.1 垫底结论对 v2.1.0 的适用性未知。

## 来源索引（均 2026-12-25 查）

- A 官方产品页：https://picovoice.ai/platform/falcon/
- A 官方博客：https://picovoice.ai/blog/speaker-diarization/（2025-10-24 发布）
- A 官方 GitHub：https://github.com/Picovoice/falcon ；基准仓 https://github.com/Picovoice/speaker-diarization-benchmark/
- A 官方 llms.txt（计划结构）：https://picovoice.ai/llms.txt
- A- 条款（beta 镜像）：https://pv-beta.net/docs/terms-of-use/ ；中文点名页 https://pv-beta.net/blog/speaker-diarization-vs-speaker-recognition-identification/
- B 独立评测：SDBench arXiv:2507.16136 https://arxiv.org/html/2507.16136v2 ；Interspeech 2025 https://www.isca-archive.org/interspeech_2025/durmus25_interspeech.pdf
- C 定价转述：https://www.exploreai.directory/tools/picovoice ；https://www.activepieces.com/blog/picovoice-pricing-2026-free-foundation-enterprise ；https://picovoice.software.informer.com/
