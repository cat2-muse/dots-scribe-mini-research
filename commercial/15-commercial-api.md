# 15 商业 API 与 on-prem 厂商：纯说话人分离对照系

> 日期：2026-12-25。范围：AssemblyAI、Deepgram、Rev、讯飞、腾讯云、阿里云，并补 Speechmatics、pyannoteAI 两个对「纯分离 / 真内网」判定不可缺的对照。只做公开证据调研，未跑模型、未下权重、未注册付费账号询价。
>
> 证据分级：**A**=厂商官方定价/文档/条款页原文；**B**=厂商官方博客/对比页（自家口径、可能贬竞品）；**C**=第三方整理/实测（只作线索，定价不以 C 为准时明确标注）。查不到写「查不到」，不编。汇率不换算，避免假精度；各币种原样保留。

## 结论先行

1. **纯说话人（只要 who-spoke-when、不要转写）能单独买的，公开价目里只有 pyannoteAI 一家。** 其 `/diarize` 本身就是产品：托管 Community-1 €0.035/音频小时、Precision-2/3 €0.096–0.112/小时、流式 Live-1 €0.170–0.198/小时，转写是可选的 STT Orchestration 另计（A/B，见下）。其余所有厂商——AssemblyAI、Deepgram、Rev、Speechmatics、讯飞、腾讯、阿里——**说话人分离都是 ASR 的参数/附加项，必须捆转写付费**：要么分离费单列但基座 ASR 费照付（AssemblyAI 批处理 +$0.02/hr、Deepgram 流式 +$0.0020/min），要么分离「免费含在内」但整单 ASR 价照付（Deepgram 批处理、Speechmatics、Rev、国内三家）。对 cat哥「只要纯说话人」的场景，这意味着：走商业 API 要么选 pyannoteAI，要么为不要的文本付 85–95% 的账单（分离附加费只占总价约 9%（AssemblyAI 批）到约 29%（Deepgram 流式），其余是 ASR）。
2. **成本对照系（批处理、含分离总价/音频小时）**：国内云最便宜——阿里 Qwen 文件转写约 ¥0.79/hr、腾讯中国站大模型 2.0 实时约 ¥1.00/hr、讯飞录音转写套餐低至约 ¥1.2/hr（后两者为 C 级）；海外 API 约 $0.16–0.41/hr（Speechmatics Melia $0.16 含分离但带训练 opt-in 条件、AssemblyAI $0.17–0.23、Rev 外语 $0.30、Deepgram 批约 $0.26–0.31）；pyannoteAI 纯分离 €0.035–0.112/hr 反而是全场最便宜的「只要标签」选项。**结论：商业 API 的分离边际成本极低，自研/开源纯分离的价值不在省 API 费，而在不出网与不捆文本。**
3. **内网不出网、真能进机房的排序**（公开证据强度）：
   - **Speechmatics**：官方宣称 true on-prem、CPU 可跑、可 air-gapped（断网隔离），分离含在内——形态上最贴合「公司内网 + 无显卡」；但 on-prem 价查不到（Enterprise 询价），中文分离精度无公开数字。
   - **pyannoteAI**：Precision 模型 on-prem 在 Enterprise 档（A：文档明说），纯分离进机房名正言顺；价格/硬件门槛查不到，GPU 依赖未核实。
   - **Deepgram**：Enterprise 自托管容器进 VPC/机房是真的（A 文档），但**强制 NVIDIA GPU**（≥16GB 显存档）+ 容器要向 Deepgram License Server 回报用量（音频/转写不回传）——「不出网」是「内容不出网、计量出网」，且与无显卡/CPU Serverless 前提冲突。
   - **腾讯云 / 讯飞**：腾讯官方 FAQ 一句「ASR supports on-premises deployment. If you need this, submit a ticket」（A）——有，但无公开 SKU、价、硬件；讯飞政企私有化/离线 SDK 是其传统强项（C 级证据为主），但「带角色分离的转写私有化」具体 SKU 与报价查不到。两家都是商务询价制，门槛未知。
   - **阿里云**：百炼专属版/AI Stack 一体机是整套大模型私有化（八卡/十六卡级），为纯分离上这套是杀鸡用牛刀，且 ASR/分离是否含在授权内查不到。
   - **AssemblyAI / Rev**：无真 on-prem 公开证据（Speechmatics 对比页称 AssemblyAI 仅 self-hosted streaming 有限版，B 级竞品口径；Rev 查不到）。云端处理地在境外（AssemblyAI AWS 美西/欧盟），中文音频出境 + 声纹生物特征合规是硬伤。
4. **中文支持**：国内三家中文/方言/中英混说证据最强且便宜；海外家中文多为「语言列表里有 zh」级别——Deepgram Nova-3 有简/繁/粤语代码（A）但 `multi` 代码切换模式**不含中文**（C 级实测警告，中文会被硬映射到其它语言且不报错）；AssemblyAI 旗舰 STT-3.7 的 32 语言是否含中文查不到（Universal-2 99 语言大概率含，但分离精度口径是英文数据集）；Rev 外语档含 Chinese、非英上限 6 人（C 引 FAQ）。**没有任何一家公布中文 DER**——精度宣称清一色英文/多语平均，中文分离效果只能自测。
5. **与生产 Serverless 的关系**：云 API 天然适配 Serverless（无状态、按秒计费），但与「内网不出网」互斥；on-prem 全部是 Enterprise 询价 + 年费/授权制，与按量 Serverless 成本模型相反。商业路线实质是二选一：**出网换便宜（¥0.8–2/hr 级）或进机房换合规（价格不透明、起步即企业合同）**，没有「便宜 + 不出网 + 按量」的商业选项——这正是开源纯分离的生态位。

## 对照表

### 定价与「能否纯分离单买」

| 厂商 | 批处理含分离总价（原文） | 分离计费方式 | 纯分离单买？ | 证据 |
|---|---|---|---|---|
| pyannoteAI | Community-1 托管 €0.035/hr；Precision-2/3 €0.112（Developer €19/月含等额额度）/ €0.096（Starter €99/月）；Live-1 流式 €0.198/€0.170 | 本体计费；转写 STT Orchestration 另计、开启后分离含在内 | **能，唯一** | A/B：官方博客价目（2026-08 口径）https://www.pyannote.ai/blog/build-vs.-buy-the-real-cost-of-self-hosting-diarization ；计费文档 https://docs.pyannote.ai/llms-full.txt |
| AssemblyAI | Universal-2 $0.15/hr、STT-3.7 $0.21/hr，分离 +$0.02/hr → $0.17/$0.23；流式 $0.30/hr + 分离 $0.12/hr = $0.42 | 附加项单列，但必须买 ASR 基座 | 不能 | A/B：官方分离页 https://www.assemblyai.com/explore/speaker-diarization ；官方对比页 https://www.assemblyai.com/blog/assemblyai-vs-nvidia-parakeet-canary |
| Deepgram | Nova-3 批处理单语 $0.0043/min（$0.258/hr）、多语 $0.0052/min；流式 $0.0048/min（促销价，标价 $0.0077） | 批处理分离含在内（B：AssemblyAI 对比页称 included）；流式分离 +$0.0020/min（$0.12/hr，A 定价页）——两处口径需下单前复核 | 不能 | A：https://deepgram.com/pricing ；B：https://www.assemblyai.com/blog/assemblyai-vs-deepgram |
| Speechmatics | Melia 1 批 $0.16/hr（带 model-training opt-in，opt-out 价查不到）；Enhanced $0.50/hr；实时 Linden 1 $0.20/hr 起 | 分离含在内、无附加费 | 不能 | A：https://www.speechmatics.com/pricing |
| Rev（rev.ai API） | Reverb 英文 $0.20/hr；外语（含 Chinese）$0.30/hr；Whisper Large $0.005/min；人工 $1.99/min（与纯分离无关） | 分离默认开启、价目未单列 | 不能 | C 引官方价目：https://www.assemblyai.com/blog/assemblyai-vs-rev-ai （B）；https://resources.rework.com/tools/ai-data-infra/best-speech-to-text-apis |
| 阿里云（百炼 Qwen-Audio-ASR-Flash-Filetrans） | 3.0 版 0.00022 元/秒 ≈ ¥0.792/hr（华北2）；3.1 版 token 计费（入 0.8/出 2.7 元/百万 token） | 分离为 3.1 功能、含在转写内；开分离建议 ≤2 小时、仅单声道 | 不能 | C 引阿里云开发者社区：https://developer.aliyun.com/article/1793642 |
| 腾讯云 | 中国站：大模型 2.0 实时 ¥1.00/hr、标准 ¥3.20/hr（C）；国际站：录音文件 $1/hr、实时 $1.4/hr 起阶梯（A） | 分离为引擎功能（`16k_zh_en_speaker_2.0`），含在 ASR 价内 | 不能 | A：https://www.tencentcloud.com/document/product/1118/43352 ；C：https://www.lecsync.com/blog/lecsync-vs-tencent-cloud-realtime-asr-api |
| 讯飞开放平台 | 录音文件转写套餐低至约 ¥1.2/hr；大模型版 2000 小时套餐原价 ¥4000（≈¥2/hr，促销 7 折） | 角色分离为参数（roleType/roleNum），含在套餐内 | 不能 | C：https://www.tokenfind.cn/blog/ai-speech-api-stt-tts-pricing-comparison-guide-2026 ；https://zhuanlan.zhihu.com/p/2109606011606659383 |

注：国内三家官方定价页多为控制台/套餐页、公开索引抓不到原文，以上为 C 级转引，**采购前必须以控制台实时价为准**；海外四家为 A/B 级官方原文。

### 中文、人数上限、精度口径

| 厂商 | 中文证据 | 人数上限 | 精度宣称口径 |
|---|---|---|---|
| pyannoteAI | 分离本身语言无关；Precision 基准含中文 RAMC 集（C 引：Precision-3 10.5% vs Community-1 20.8% DER）——全场唯一沾中文 DER 的数字 | 不设限或可传人数（B：官方对比页） | Precision-3 平均 DER 14.35%（15 个公开基准，A：https://www.pyannote.ai/precision-3 ）；口径为厂商自测、无 collar 等细节需看基准页 |
| AssemblyAI | Universal-2 99 语言；STT-3.7 32 语言**是否含中文查不到** | 流式宣称 up to 10 speakers（B）；批处理上限查不到 | DER 10.7%，六个**英文**会话数据集平均，厂商自测（B：https://www.assemblyai.com/blog/assemblyai-vs-nvidia-parakeet-canary ）；流式 NOTSOFAR 6.30%/CallHome 10.46%（B） |
| Deepgram | Nova-3 支持 zh/zh-CN/zh-Hans、zh-TW/zh-Hant、粤语 zh-HK（A：https://developers.deepgram.com/changelog/2026/3/31 ）；但 `multi` 代码切换子集不含中文（C 警告） | 查不到官方上限（C 称 best with up to 10） | 中文只有相对 WER 降幅宣称（简体批处理较 Nova-2 相对降 65.21%，B），无 DER、无绝对 CER |
| Speechmatics | 55+ 语言单模型（A）；中文是否在列、中文分离效果查不到 | 查不到 | 无公开 DER；只有 G2 评分式宣称（B） |
| Rev | 外语档含 Chinese（C）；流式含 Mandarin（C） | 英文 8 人 / 非英 6 人（C 引 FAQ） | AI 准确率 96%+（英文 Reverb，B/C）；无 DER |
| 阿里云 | 中文主场，方言/热词宣称（C） | 查不到 | 无公开 CER/DER（C） |
| 腾讯云 | 中文/粤语/约 30 方言、中英混说（C 引文档）；分离引擎 speaker_id 0–9（即上限 10 人，C） | 10（据 speaker_id 范围推断，C） | 无公开 DER |
| 讯飞 | 中文主场，202 方言宣称（听写大模型，C）；转写支持角色分离、可传人数或盲分（C 实测：告知 3 人全对、盲分把两位女声并成一人） | roleNum 可传、0=盲分；上限查不到 | 无公开 DER；C 级实测提示盲分对同性别相近音色弱 |

### 数据出网、留存、on-prem 门槛

| 厂商 | 处理地 / 出网 | 留存与训练 | on-prem / 内网 |
|---|---|---|---|
| pyannoteAI | 云 API 为欧盟数据驻留宣称（C）；on-prem 则不出网 | 宣称客户音频不用于训练、按档公布留存（B）；细节查不到 | **有**：Precision on-prem 在 Enterprise 档（A：https://docs.pyannote.ai/models/migrating ）；价格、硬件、是否需联网授权查不到 |
| AssemblyAI | AWS US West 2 / EU West 1，无中国区（C 引官方文档）；中文音频必出境 | 付费档可自助 opt-out 训练 + TTL 1 小时–30 天（A：https://www.assemblyai.com/docs/data-controls ）；免费档不能 opt-out；流式 opt-out 后零留存（A：https://www.assemblyai.com/docs/data-retention-and-model-training ） | 查不到真 on-prem；竞品称仅 self-hosted streaming 有限版（B，Speechmatics 口径） |
| Deepgram | 云 API 出境；EU endpoint 可选（C） | 查不到细则（未深挖） | **有但重**：Enterprise 容器进 VPC/机房，强制 NVIDIA GPU（计算能力 ≥7.5、16GB 显存档起）、Linux x86-64；容器向 License Server 回报用量、典型部署不回传音频/转写（A：https://developers.deepgram.com/docs/self-hosted-deployment-environments ；C 汇总 https://videotoknowledgebase.com/guides/self-hosted-speech-api-vendors/ ）；Enterprise 价格查不到 |
| Speechmatics | 云或本地二选一 | $0.16 低价以训练 opt-in 为条件（A 定价页）；opt-out 价查不到 | **有且最轻**：官方宣称 CPU/GPU 容器、air-gapped 可部署（B：https://www.speechmatics.com/how-we-compare/assemblyai-alternative ）；on-prem 价格/授权模式查不到（Enterprise 询价） |
| Rev | 境外云；人工档音频经真人转写员 | Enterprise 档 ASR 训练 opt-out（A/C：https://support.rev.com/hc/en-us/articles/18893487380365-Rev-Pricing-AI-and-Human-Transcription-Plans-and-Rates ） | 查不到 |
| 阿里云 | 国内地域（华北2 等），数据不出境但出公司网 | 查不到 ASR 专属留存条款 | 百炼专属版/AI Stack 一体机（八卡/十六卡级，C：https://www.perfcloud.cn/item/aliyun-ai-stack ）；ASR/分离是否含授权、能否纯 CPU、断网授权校验均查不到 |
| 腾讯云 | 国内云，数据不出境但出公司网 | 查不到 ASR 专属留存条款 | 官方 FAQ：「ASR supports on-premises deployment. If you need this, submit a ticket for assistance.」（A：https://www.tencentcloud.com/document/product/1118/43372 ）；SKU/价/硬件全查不到 |
| 讯飞 | 国内云；转写结果保存 72 小时、每单限查 100 次（C 引文档） | 查不到训练/留存细则 | 政企私有化与离线 SDK 为传统业务（C）；「带角色分离转写」的私有化 SKU、价、硬件查不到 |

## 硬伤

1. **捆绑税是结构性的**：除 pyannoteAI 外，分离在商业世界不是独立商品。只要标签也要买整套 ASR，且 ASR 的语言/模型选择反过来绑架分离质量（如 Deepgram 中文必须走单语模式、`multi` 会静默毁掉中文；AssemblyAI 便宜档 Universal-2 与旗舰档分离模型不同）。纯分离需求用 ASR API 实现，等于用转写系统的边界条件管分离的边界条件。
2. **精度宣称不可比、且全无中文 DER**：AssemblyAI 10.7%（英文六集）、pyannoteAI 14.35%（15 基准平均）口径完全不同（数据集、collar、重叠计分均未对齐），不能横向排名；国内三家干脆不公布 DER。任何「商业 API 分离更准」的说法在中文场景目前无公开证据，只能拿自有音频实测——而实测要先把音频送出网，与内网诉求自相矛盾（pyannoteAI/Speechmatics 的 on-prem PoC 是例外，但要先签企业合同）。
3. **「不出网」分三等，销售话术混为一谈**：(a) 数据不出境但出公司网（国内云 API）——满足数据主权、不满足内网隔离；(b) 内容不出网但计量/授权出网（Deepgram License Server 回报；讯飞离线 SDK 首次联网激活 license，C）；(c) 真 air-gapped（Speechmatics 宣称、阿里专有云宣称、pyannoteAI on-prem 未核实）。验收时必须逐项问：授权校验、用量上报、模型更新、日志回传各走不走外网，并做断网测试，不能只听「私有化」三个字。
4. **on-prem 门槛与 cat哥 现状错位**：Deepgram 强制 NVIDIA GPU、阿里一体机八卡起，与「无显卡、CPU Serverless、按量付费」前提正面冲突；Speechmatics CPU 可跑、pyannoteAI 硬件未知、腾讯/讯飞全询价——即便进机房，也是年费授权 + 实施费的企业采购节奏，不是 Serverless 按秒计费。量小（日均几十音频小时以内）时，on-prem 授权费摊到每小时大概率远高于 ¥1–2/hr 的云 API 或开源自托管。
5. **低价都有条件**：Speechmatics $0.16 绑训练 opt-in；Deepgram 流式价是促销价（标价高约 60%）；讯飞 ¥1.4/hr 是 2000 小时套餐促销价、预付锁定；腾讯中国站 ¥1/hr 与国际站 $1/hr 同产品差约 7 倍，主体/地域选错即多付。预算须按 opt-out 价、标价、实际主体价复核。
6. **人数与盲分是隐藏上限**：Rev 非英 6 人、腾讯 speaker_id 0–9、AssemblyAI 流式 10 人——多人会议（>10 人）商业 API 同样没底；讯飞 C 级实测显示盲分会把相近女声合并、告知人数才准。人数未知的大会议，商业 API 不构成保险。

## 未核实项

- AssemblyAI STT-3.7 32 语言是否含中文、批处理人数上限、self-hosted streaming 的确切形态与门槛（仅有竞品 B 级说法）。
- Deepgram 批处理分离「含在内」与定价页附加费表的关系（批/流是否区别计费），下单前须在定价页/控制台复核；Enterprise 自托管年费、离线授权（断网宽限期）条款。
- Speechmatics 中文支持与中文分离效果、opt-out 训练后的价格、on-prem 授权价与 CPU 规格/吞吐。
- pyannoteAI on-prem 价格、硬件（CPU 能否跑 Precision、RTF）、授权是否需联网、留存细则原文；Precision-3 中文 RAMC 数字为 C 级转引，未核官方基准页原文。
- Rev rev.ai 官方定价页原文（本路以 B/C 转引）、premium diarization 是否另收费、数据留存细则。
- 讯飞/腾讯/阿里官方控制台实时套餐价（本路国内价均为 C 级）、三家 ASR 数据留存/训练条款原文、腾讯/讯飞私有化 SKU 与报价、阿里百炼专属版是否含 ASR 分离能力。
- 全部厂商的中文 DER/CER 公开基准：查不到，判定为不存在公开口径；如需精度对照，只能自备中文多人音频实测（注意出网合规）。

## 给选型的用法

- 只作**成本锚**：纯分离商业价 €0.035–0.112/hr（pyannoteAI）、捆 ASR ¥0.8–2/hr（国内）/ $0.16–0.31/hr（海外批）。开源自托管的边际成本只要低于此锚且满足不出网，即已胜出，不必与 API 比单价。
- 若公司内网是硬约束且要买商业：询价顺序建议 Speechmatics（CPU/air-gapped 宣称最贴合）→ pyannoteAI Enterprise on-prem（纯分离本体）→ 讯飞/腾讯私有化（中文主场、商务制）；Deepgram/阿里一体机因 GPU 门槛与现状不符，除非已有 GPU 机房。询价时按硬伤 3 的清单逐项要书面答复。
- 若允许出网且只要标签：pyannoteAI 托管是唯一不捆文本的；若顺带要文本，国内云 ¥1/hr 级最便宜，海外 API 无价格优势、只有生态/流式延迟理由。
