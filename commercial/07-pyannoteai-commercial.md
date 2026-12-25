# 07 pyannoteAI 商业版（Precision-2 / Live-1，及现行 Precision-3）

> 分区：第07路，只看商业版。核查日期：2026-12-25。证据分级：【官方】= pyannote.ai / docs.pyannote.ai / 官方模型卡·PyPI 页；【第三方】= 独立论文或媒体。DER 一律标口径；定价引官方定价页原文，查不到写查不到。
> 适用前提（cat哥）：Serverless 约 1–2 核、无 GPU、中文为主、商用硬门槛、关心公司内网不出网部署。

## 结论先行

1. **先纠正一个时效问题：Precision-2 已是上一代。** 官方文档（2026-12-16 更新）称 Precision-3 为 “Latest / Our most accurate”，Precision-2 为 “Previous-generation … and the current default”，即 API 不指定模型时仍默认 Precision-2、Precision-3 将接替默认；官方定价页现行价目表只列 Precision-3（与 Precision-2 同价，官方博客明言 “pricing is unchanged from Precision-2”）。所以今天采购应按 **Precision-3 同价、精度更好** 谈，Precision-2 数字只作同表对照基线。【官方】https://docs.pyannote.ai/models ；https://www.pyannote.ai/pricing ；https://www.pyannote.ai/blog/precision-3-benchmarks （均查于 2026-12-25）
2. **云 API 是这条线唯一与 cat哥 现有 Serverless 形态兼容的用法，且便宜到不值得为省钱自建**：Precision-3 €0.112/音频小时（Developer）/ €0.096（Starter），Live-1 €0.198 / €0.170，托管 Community-1 €0.035；套餐 €19/月、€99/月均含等额用量抵扣，30 天免费试用、无需信用卡。100 小时/月只要 €19（抵扣内），1,000 小时/月 €99 量级（见算术）。代价是**音频必须出网**到其 EEA 基础设施（可锁定 EU 处理区），与“内网不出网”硬冲突。
3. **on-prem 内网版对 cat哥 是双重不适配，不要指望它解决内网问题**：(a) 只在 Enterprise 档，价格 “Custom / Volume-based”，最低合同额**官方未公布（查不到）**，须走销售；(b) 现行 self-hosted 版**强制 NVIDIA GPU（CUDA 13.x、驱动 ≥580、Turing 及更新），官方 changelog 明言 “CPU-only deployments are not supported”**——1–2 核无 GPU 的 Serverless 根本跑不了。内网不出网若为硬门槛，商业版这条路实际等于“买 Enterprise + 另备 GPU 机器”，与现有生产形态脱钩。
4. **精度增益真实但中文分化极大**：同表（无 collar、重叠计分、全自动，2025-09）Precision-2 vs Community-1：AISHELL-4 仅 11.4 vs 11.7（几乎没增益），AliMeeting 15.2 vs 20.3、RAMC 10.5 vs 20.8（增益巨大）。即：干净中文会议买商业版不划算，远场/高重叠中文会议才值。Precision-3 再降约 10.4% 相对 DER（15 集均值 16.02→14.35，官方口径）。
5. **数据条款是同类里干净的**：官方承诺全档位不用客户音频/输出训练（无须 opt-out）、处理机副本完工即删、Media API 上传 48 小时删、任务输出 24 小时删、流式音频不落盘。但这解决的是“厂商拿去干嘛”，不解决“音频出境/出网”本身；默认任务处理区为 Any region（可出 EEA），须手动改 EU。

**判定**：若客户音频允许出网到 EU → Precision-3 云 API 是低量到中量（≤约 1,000–3,000 小时/月，见分界算术）下成本与精度同时最优的现成选项，Live-1 只在真需要实时标签时加。若内网不出网为硬门槛 → 商业版 on-prem 因 Enterprise 不透明报价 + 强制 GPU 出局，应回到开源管线自建（06 路 Community-1）或其它可 CPU 内网部署的方案；不要为“商业版更准”去迁就它。

## 证据

### 1. 精度宣称逐项（同表对比、口径）

#### 1.1 Precision-2 vs Community-1 同表【官方】

来源：pyannote.audio 官方 PyPI 页 benchmark 表（与 Community-1 模型卡同表），表头注明 “Benchmark (last updated in 2025-09)”；口径据模型卡：**fully automatic processing, no forgiveness collar, nor skipping overlapping speech**（全自动、无 collar、重叠语音计分——最严口径）。DER %，越低越好。https://pypi.org/project/pyannote-audio/4.1.0/ （查于 2026-12-25）

| Benchmark | legacy 3.1 | Community-1 | Precision-2 | P2 相对 C1 |
|---|---:|---:|---:|---:|
| AISHELL-4（中文会议） | 12.2 | 11.7 | 11.4 | −2.6% |
| AliMeeting ch1（中文远场会议） | 24.5 | 20.3 | 15.2 | −25.1% |
| RAMC（中文对话） | 22.2 | 20.8 | 10.5 | −49.5% |
| AMI IHM | 18.8 | 17.0 | 12.9 | −24.1% |
| AMI SDM | 22.7 | 19.9 | 15.6 | −21.6% |
| CALLHOME part2 | 28.5 | 26.7 | 16.6 | −37.8% |
| DIHARD 3 full | 21.4 | 20.2 | 14.7 | −27.2% |
| VoxConverse v0.3 | 11.2 | 11.2 | 8.5 | −24.1% |
| MSDWild | 25.4 | 22.8 | 17.3 | −24.1% |
| AVA-AVD | 49.7 | 44.6 | 37.1 | −16.8% |
| Ego4D dev | 51.2 | 46.8 | 39.0 | −16.7% |
| REPERE phase2 | 7.9 | 8.9 | 7.4 | −16.9% |

相对降幅为本路按上表计算。读法：除 AISHELL-4 外普遍降 17–50%；AISHELL-4 的 0.3 个百分点在噪声量级，**不能用“商业版中文更准”一概而论**，增益集中在远场、重叠、电话等难条件。

速度（同页，self-hosted，NVIDIA H100 80GB）：AMI 约 1 小时文件 Community-1 31s/音频小时 vs Precision-2 14s（2.2×）；DIHARD 3 37s vs 14s（2.6×）。注意这是 H100 数字，对无 GPU 场景无直接意义，只说明商业模型本身更轻。【官方】同上 URL。

#### 1.2 Precision-3（现行在售）【官方】

- 15 个 benchmark 集均值 DER：Precision-2 16.02 → Precision-3 14.35，相对 −10.4%；分量：false alarm 4.41→4.21、missed speech 6.90→6.32、speaker confusion 4.71→3.83（增益 53% 来自少认错人）。15 集含 AISHELL、AliMeeting、RAMC 三个中文集。https://www.pyannote.ai/blog/precision-3-benchmarks
- 8 集子集均值：Community-1 24.9 → Precision-2 18.8 → Precision-3 16.4（对开源 −34.2% 相对）。同上。注意 8 集与 15 集均值不可混比，且该文未在正文逐集列中文 DER（逐集图为图片），**Precision-3 的 AISHELL/AliMeeting 逐集 DER 本路未核实到文本数字，不编**。
- tcpWER 归因惩罚（带说话人转写相对纯转写的增幅，越低越好）：AliMeeting +2.1%、AISHELL +4.6%（官方称四集里三集最低）。同上。这是“分离+ASR”联合口径，不等于纯 DER。
- on-prem 三档模式（Accuracy/Balance/Speed）15 集均值 14.35/14.94/15.52，对应 Precision-2 的 16.02/16.31/16.91。https://www.pyannote.ai/blog/precision-3

#### 1.3 Live-1 流式【官方】

- DIHARD III 全语言 DER 19.8%（false alarm 4.8 / missed 7.7 / confusion 7.3）。https://docs.pyannote.ai/models （2026-12-16 更新）
- 规格：WebSocket、100ms chunk、16kHz mono、最多 8 说话人、单流最长 5 小时、宣称 <300ms 延迟；无声纹识别、无托管转写。同上。
- 口径警示：Live-1 的 19.8% 与上表 Precision-2 DIHARD 3 的 14.7% **不是同条件可比**——流式因果处理 vs 离线全文件，且 Live-1 公布页未在文档页注明 collar/重叠口径（指向其 benchmark 博文，本路未逐项核实该文口径）。只能得出“流式明显弱于离线商业版”的量级判断。另：self-hosted changelog 已出现 Live-2（StreamingPipeline，可配延迟 2s/10s/28s 三档），说明 Live-1 是云端流式代际、本地流式已换代，采购时须问清。【官方】https://docs.pyannote.ai/self-hosted/changelog ；https://docs.pyannote.ai/self-hosted/documentation

#### 1.4 第三方独立证据【第三方】

ETH Zurich《Benchmarking Diarization Models》（arXiv:2509.26177，196.6 小时、五语言；口径：pyannote.metrics、**0.25s collar、skip_overlap=False**，与官方无 collar 口径不同，绝对值不可与上表混比）：pyannoteAI（Precision-2 云 API）总 DER 11.2% 为五系统最佳（次席 DiariZen 13.3%）；但**普通话单项 pyannoteAI 10.0%，输给 Sortformer v2 的 9.2%**；其强项在英语 6.6%、德语 8.3%。开源 pyannote 3.1 普通话 19.8%（注意：该论文开源对照是 3.1 不是 Community-1）。https://arxiv.org/pdf/2509.26177 （查于 2026-12-25）

### 2. 定价（官方定价页原文）【官方】

来源：https://www.pyannote.ai/pricing （查于 2026-12-25，页面原文摘录）：

- Developer：“€19.00/month”“Includes €19 of usage credit /month”，1 workspace seat。
- Starter：“€99.00/month”“Includes €99 of usage credit /month”，3 users per workspace。
- Enterprise：“Custom”“Volume-based pricing”“On-premise available”。
- “Start free for 30 days. No credit card required.”
- 价目表（Developer / Starter / Enterprise）：Diarization - Precision-3 [Batch] **0.112€/h / 0.096€/h / Volume-based**；Diarization - Hosted Community-1 [Batch] **0.035€/h / 0.035€/h / Volume-based**；Diarization - Live-1 [Streaming] **0.198€/h / 0.170€/h / Volume-based**；STT Orchestration 0.168 / 0.144 €/h；Bring-your-own-STT 0.146 / 0.125 €/h；Voice Print **0.015€**/个。
- 限额：API rate limit 100 req/min（Dev/Starter）、500（Enterprise）；Streaming concurrency 10 / 10 / Custom。语言覆盖表述：“All languages”（diarization）、STT “99 languages”、Streaming Latency “300 ms”。
- 官方产品页称 “Developer covers up to 170 hours per month, Starter up to 1,030”——与抵扣÷Precision 单价吻合（19/0.112≈170，99/0.096≈1,031），即抵扣内含的 Precision 小时数，超额按单价续费（套餐费是抵扣型、非叠加型）。https://www.pyannote.ai/speaker-diarization-api

查不到/未公布：Enterprise/on-prem 的任何具体价格、最低合同额、最低用量承诺、年付折扣、税费口径（是否含 VAT）——定价页均未写，**禁止按云单价外推 on-prem 价格**。Precision-2 单价已不在现行价目表（被 Precision-3 同价替代，官方博客明言同价）。

### 3. on-prem 内网部署条件【官方】

- **档位门槛**：Precision-2/3 的 self-hosted 均 “available on Enterprise plans”；数据留存文档：“We offer on-premise and self-hosted versions as part of our Enterprise plans.” Developer/Starter 无 on-prem。https://docs.pyannote.ai/models ；https://docs.pyannote.ai/data-retention
- **硬件硬门槛（关键）**：self-hosted 文档前置条件 Python ≥3.10、ffmpeg 4–9、**CUDA 13.x、cuDNN 9.x、NVIDIA driver ≥580**；changelog 明言 “**GPU (CUDA) is now required. CPU-only deployments are not supported in this release**”、移除 `force_cpu`、Turing 之前 GPU（V100/P100/GTX 10xx）不再支持。https://docs.pyannote.ai/self-hosted/documentation ；https://docs.pyannote.ai/self-hosted/changelog （2026-12-17 更新）
- **激活/计量方式**：两把 API key——一把 “Download packages” 权限下包、一把 “Run jobs” 权限实例化 pipeline（文档要求两把不同）。官方主权部署博文称 on-prem 包**只回传技术元数据**用于鉴权与计费：API key、package version、OS/architecture、job type、job identifier、audio duration；“Audio, transcripts, and speaker embeddings are never included.” https://www.pyannote.ai/blog/sovereign-voice-ai-infrastructure
- **是否真离线**：官方另有 air-gapped 营销文称模型可 “inside the perimeter … with no callback to the vendor”、版本化离线导入。https://www.pyannote.ai/blog/voice-ai-behind-the-wire-speaker-intelligence-for-classified-and-disconnected-environments ——这与标准 on-prem“回传计量元数据”并存，合理解读是：**标准 Enterprise on-prem 需要出网回传计量（音频不出网，但不是零出网）；真 air-gapped 是需单独谈的部署形态**，其许可激活方式（离线 license 文件/机器绑定/有效期）、断网宽限期、计量对账方式**官方公开文档未写（查不到）**，必须在合同里逐项钉死，不能凭营销文验收。
- 形态：Python 包 `pyannoteai.local`，可作库调用或起 REST（:7926）/gRPC（:7927）服务，每 GPU 一个 inference worker；batch_size 默认 8。https://docs.pyannote.ai/self-hosted/documentation

### 4. 数据条款（出网/留存/训练）【官方】

来源：https://docs.pyannote.ai/data-retention （2026-12-09 更新）及 https://www.pyannote.ai/data-security

- **训练**：“We never use your audio data, outputs produced by jobs or streams, or any other customer data to train our AI models.”全档位、无须 opt-out；仅当用户主动报障并明确同意时才用于 validation/testing。
- **留存**：处理机本地副本完工立即删；URL 输入不留副本；Media API 上传文件临时存储 **48 小时**自动删（可提前调删除接口）；任务输出 **24 小时**后删；流式音频块与流输出**不落盘**，只留流元数据（模型、时长）计费排障。请求 payload 与任务元数据保留至协议期满后 18 个月（博文口径），声纹内容 96 小时内 redact。
- **地域**：核心服务在 EEA；流式（Live-1）恒在 EEA；**批任务默认 Any region、可在 EEA 外处理**，须在 dashboard 改为 EU 才锁定 EEA。Enterprise 可签自定义 DPA/BAA；其它档位 DPA 含在 Terms of use 内。
- **self-hosted**：“audio files and job results remain entirely within your own environment”（但计量元数据回传见上节，两条要一起读）。

### 5. 中文支持证据

- 【官方】定价页 diarization 语言覆盖 “All languages”；Precision-3 页称模型基于声学/说话人特征、不绑语言词表，benchmark 含普通话 AISHELL、AliMeeting。https://www.pyannote.ai/pricing ；https://www.pyannote.ai/precision-3
- 【官方数字】中文三集同表见 1.1：AISHELL-4 增益≈0，AliMeeting/RAMC 增益大。结论：**中文不是商业版的短板，但增益取决于声学条件而非语言本身**；干净近讲中文会议用 Community-1 已接近商业版。
- 【第三方】ETH 论文普通话 pyannoteAI 10.0%（0.25s collar 口径），非该语种最佳（Sortformer v2 9.2%），但远优于开源 3.1 的 19.8%。https://arxiv.org/pdf/2509.26177
- 未见官方公布的中文方言（粤语/吴语等）单独 DER；“All languages”是语言无关架构宣称，不等于方言实测。查不到，不编。

### 6. 与自建开源管线的成本分界（算术）

先算云商业版的绝对账（抵扣型套餐，超额按单价；Precision-3 单价，Live-1 括号内）：

| 月量（音频小时） | Precision-3 月费 | Live-1 月费 | 托管 Community-1 |
|---:|---:|---:|---:|
| 100 | €19（抵扣内，名义 100×0.112=11.2） | €19.8→实际 max(19, 19.8)=€19.8 | €19（抵扣内） |
| 500 | €56（500×0.112，仍在 Dev 档逻辑内） | €99（500×0.198） | €19（500×0.035=17.5，抵扣内） |
| 1,000 | €96–112（Starter 0.096×1000=96，≈€99 套餐） | €170（Starter 价） | €35 |
| 5,000 | €480（按 Starter 单价外推，实际应谈 Enterprise） | €850 | €175 |
| 10,000 | €960（同上外推） | €1,700 | €350 |

注：5,000+ 的外推只作量级，官方称该量级属 Enterprise volume 定价，实际单价查不到。

自建开源（Community-1 等）边际成本公式（本路未实测 CPU RTF，以下为参数化算术，假设须明示）：

- 边际算力成本/音频小时 `c = RTF × 核数 × Serverless 单核小时价 q`。以 2 核计：c = 2·RTF·q。商业版单价 p=€0.096（Starter）。
  - 自建边际更便宜 ⟺ RTF < 0.096/(2q)。若 q=€0.03/核·时（示例假设，非 cat哥 实际账单价），临界 RTF=1.6；若 q=€0.06，临界 RTF=0.8。即只要 CPU 管线 RTF 能做到 <0.8–1.6，纯算力账自建赢；做不到则云 API 连算力都更便宜。**cat哥 实际 q 与 Community-1 在 1–2 核的 RTF 均未在本路核实，分界点须代入实测后定版。**
- 计入固定成本 F（工程维护、队列/重试/监控、版本迁移摊销，€/月）后，分界月量 `H* = F/(p−c)`（p>c 时）：
  - F=€100/月、c=€0.02 → H*=100/0.076≈**1,316 小时/月**；
  - F=€300/月、c=€0.02 → ≈**3,947 小时/月**；
  - F=€100/月、c=€0.05 → ≈**2,174 小时/月**；
  - F=€0（工程时间不计价、只算算力）→ 自建从第 1 小时就便宜（若 c<p）。
- 官方自己的 build-vs-buy 文（立场偏向卖云，引用须打折）称自托管工程税约 0.1–0.5 名工程师/月——按此 F 远大于上例，分界会被推到数万小时/月；但 cat哥 本人就是 ASR 专家、管线可复用现有 Serverless 基建，F 应按其真实边际工时估，不能套厂商口径。【官方·厂商立场】https://www.pyannote.ai/blog/build-vs.-buy-the-real-cost-of-self-hosting-diarization

**分界结论**：月量 <约 1,000 小时，商业云 API 总账 ≤€99/月，自建省下的钱覆盖不了任何真实工程投入，买云（前提是允许出网）；1,000–4,000 小时是灰区，取决于 cat哥 的 q、实测 RTF 与 F 取值；>约 4,000 小时/月且音频条件以干净中文为主（商业增益≈0 的 AISHELL 型），自建开源开始划算；若音频以远场高重叠为主（AliMeeting/RAMC 型，商业版 DER 降 25–50%），精度差本身有产品价值，分界还要再往后推。Live-1 因单价约 1.8× Precision 且开源无等价流式管线，分界更靠后，实时需求存在时优先买。

## 硬伤

1. **on-prem 与 cat哥 形态正面冲突**：Enterprise-only + 价格不透明 + 现行版强制 CUDA GPU（CPU-only 不支持）。“内网部署商业版”对 1–2 核无 GPU Serverless 不是贵一点的问题，是跑不了 + 报价不可预期。
2. **云版音频必出网且默认可出 EEA**：批任务默认 Any region，须手动锁 EU；即便锁 EU，音频仍出境到法国厂商基础设施。客户若要求数据不出公司内网/不出境，条款再干净也不过关。
3. **标准 on-prem 非零出网**：计量元数据回传（API key、时长、job id 等）；真 air-gapped 只有营销文宣称，激活/对账机制无公开文档，验收风险在买方。
4. **中文干净会议增益≈0**：AISHELL-4 11.4 vs 11.7，为这类音频付 €0.096–0.112/小时买的是运维省心，不是精度；且第三方普通话单项它不是最佳。
5. **代际更替快、默认模型会变**：Precision-2→3 一年一代，API 默认即将切换，self-hosted 已换 Precision-3/Live-2；不 pin 模型版本会静默变行为，pin 了又面临旧版下线（下线时间表未公布）。
6. **Live-1 规格上限**：8 说话人、单流 5 小时、DER 19.8%（DIHARD III）明显弱于离线版；多人长会实时场景要预留会后 Precision 复算的双跑成本（Live+Precision 合计约 €0.27–0.31/小时）。
7. **定价页 FAQ 抓取内容异常**（多个问题共用同一试用文案），超额计费、退款、税费等细节在定价页查不到，须以合同/Terms 为准——本路未逐条核 Terms 原文。

## 未核实项

- Enterprise/on-prem 最低合同额、年费/用量计费方式、air-gapped 激活与离线对账机制：官方未公布，须询价。
- Precision-3 逐集中文 DER（AISHELL-4/AliMeeting/RAMC 文本数字）：官方正文未列（图内），未核实。
- Live-1 DER 的 collar/重叠口径与中文流式 DER：文档页未注明，未核实其 benchmark 博文细节。
- Community-1 在 cat哥 1–2 核 Serverless 的实测 RTF 与其实际单核价 q：不在本路范围，分界公式已给出，待实测代入。
- Terms of use / DPA 原文逐条（责任上限、SLA、数据删除证明、子处理商清单）：仅核了数据留存文档与博文转述，未逐条核合同文本。
- 中国大陆访问 api.pyannote.ai 的连通性/延迟、欧元结算与发票合规：未核实，商用落地前须实测。
