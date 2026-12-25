# 18 成本与选型矩阵（商用纯说话人分离选型）

> 分区：第 18 路（成本与选型矩阵）。cat哥场景：生产付费 Serverless 约 1–2 核、无 GPU、中文为主、商用硬门槛、内网不出网。
> 证据分级：**【A】**官方原文/官方定价页；**【B】**第三方实测/转述；**【C】**本路推断/算术（假设明示，可复算）。引用前置结论标注来源路号（01–12 路文件已落盘复核；13–17 路文件截至本路写作时尚未出现在 `commercial/` 目录，本路未引用其未落盘结论）。
> 全部 URL 访问日期：**2026-12-25**。查不到写查不到，不编。汇率假设【C】：USD/CNY=7.1、EUR/CNY=8.3，仅为换算锚，非实时牌价。

---

## 1. 结论排名先行

### 1.1 三个场景的首选与备选

| 场景 | 首选 | 备选 | 一句话理由 |
|---|---|---|---|
| **A. Serverless 生产**（1–2 核无 GPU、按量付费） | **Nemotron-3-Diarization 官方 Q8 GGUF + NeMo-Speech.cpp**（04/05 路） | **sherpa 分离管线**（segmentation-3.0 + CAM++，现生产栈同运行时） | Nemotron 许可最干净（OpenMDW-1.1）、107MB、纯分离无文本税、中文有训练+评测、推断每音频小时算力费仅 ¥0.01–0.14（§2）；sherpa 是已在生产栈内的零新运行时备胎，贵约一个量级但确定性最高 |
| **B. 内网离线**（不出网、气隙） | **Nemotron-3-Diarization（预置 GGUF+二进制）** | **sherpa / 3D-Speaker 零件自拼（ONNX）** | 两者均可完全离线、许可费 ¥0；Falcon 激活需出网（08 路）、pyannoteAI on-prem 强制 GPU+Enterprise 不透明报价（07 路），内网场景双双出局 |
| **C. 精度标尺**（离线参照、调参对表，不上生产） | **pyannote community-1**（06 路） | **pyannoteAI Precision-3 云 API**（仅当音频可出网，07 路） | community-1 官方 DER 严格口径（collar=0、计重叠、全自动）、VBx 聚类，是目前最可信的开源参照系；但 PyTorch 形态 CPU RTF 折算 1–2 核约 0.9–1.8【C，06 路】，只配做标尺不配做生产引擎 |

### 1.2 总判定（五句话）

1. **算力账上 Nemotron-3 与其余自建方案不在一个量级**：推断核心 RTF 0.03–0.15（05 路）→ 每音频小时 ¥0.01–0.14；pyannote community-1 原生 PyTorch 为 ¥0.93–1.85/音频小时，贵约 10–100 倍，且已贴近/跌破实时。**但 Nemotron 的 1–2 核 RTF 无一条直接实测**（04/05 路），排名第一的前提是 spike 实测过关（触发条件 §4.1）。
2. **云 API（pyannoteAI Precision-3，€0.096–0.112/音频小时≈¥0.80–0.93【A，07 路】）比自建 pyannote 还便宜**，精度在远场中文上还更好；它唯一的死因是音频出网。内网是硬门槛则直接排除，不是硬门槛则它是低中量（≤约 1,000–3,000 小时/月，07 路分界算术）下最优现成选项。
3. **Falcon 是「算力最省、商务最贵」**：单核 RTF≈0.02【A，08 路】算力费可忽略，但年费 $6,000–30,000 + 416 小时/月配额封顶，用满配额等效 $1.20–6.00/音频小时（§2.3），且激活校验需出网——与内网硬门槛正面冲突，列谈判型候选、不进主线。
4. **法务上真正干净的只有三条**：Nemotron-3（OpenMDW-1.1，04 路）、pyannote community-1（CC-BY-4.0，06 路）、sherpa/3D-Speaker 零件（Apache-2.0/MIT，01 路）。其余或禁商用（Sortformer v1、WeSpeaker 中文权重）、或许可可撤销（Sortformer v2.1）、或未证明可商用（NeMo MSDD）——详见 §3 法务风险表。
5. **FunASR 不进纯分离排名**：它是 ASR 句级标注非纯分离（02 路）；若生产 ASR 已在跑，其 CAM++ 句级标签边际成本近零，可作「顺带标签」，但不能当纯说话人时间轴卖。

---

## 2. 成本表

### 2.1 单核价假设（明示，可复算）

Serverless 按量计费的两个公开锚点：

- **阿里云函数计算 FC（中国大陆）**【B】：CU 单价 ¥0.00011/CU（月前 2 亿 CU 档，第三方按 2026-12-20 公开单价的算例转述）；换算系数 1 vCPU·秒=1 CU、1 GB·秒=0.15 CU【A，官方文档国际站同系数：CU 标准价 $0.000020/CU、促销 $0.0000160/CU，1 vCPU·s=1 CU、1 GB·s=0.15 CU】。由此：1 核 2GB 实例 ≈(1+2×0.15)×3600×0.00011=**¥0.51/实例小时**；2 核 4GB ≈(2+4×0.15)×3600×0.00011=**¥1.03/实例小时**。
  - https://www.alibabacloud.com/help/en/functioncompute/pay-as-you-go-billing-methods （2026-12-25）
  - https://twwy.net/blog/agent-sandbox-vs-functions/ （2026-12-25，第三方算例，大陆 CU 价出处）
- **AWS Lambda（us-east-1）**【A】：x86 $0.0000166667/GB·秒，1,769MB≈1 vCPU。2GB 配置 ≈2×3600×0.0000166667=**$0.12/实例小时≈¥0.85**；4GB≈$0.24/小时≈¥1.70。
  - https://aws.amazon.com/lambda/pricing （2026-12-25）

**本路统一假设【C】**：含内存分摊的**单核价 q = ¥0.40（低，FC 轻内存）/ ¥0.55（中）/ ¥0.90（高，Lambda 档或小实例溢价）每核·小时**。cat哥实际 Serverless 单价本路查不到（不在公开信息内），所有结论以 q 的函数形式给出，代入真实账单价即可复算。

**成本公式【C】**：每音频小时算力费 = 核心 RTF（核·小时/音频小时）× q。其中核心 RTF = 墙钟 RTF × 占用核数。墙钟 RTF 只在标明核数时才可比——这是各路数字不可直接相减的主因。

### 2.2 每音频小时成本区间（自建方案）

| 方案 | RTF 证据（标硬件/核数） | 核心 RTF【C 折算】 | 每音频小时算力费（q=0.40–0.90） | 证据等级 |
|---|---|---|---|---|
| **Nemotron-3 GGUF Q8 + NeMo-Speech.cpp**（offline 预设） | 官方无 CPU 数字【A，04 路】；第三方：ONNX int8 i9-13900HX 单线程 RTF 0.026、官方运行时 6 核 i5-8500 整机 0.051、M2 Pro 59×（线程未披露）【B，05 路】；05 路推断 1–2 vCPU 墙钟 RTF 0.03–0.10 | 0.03–0.15（保守取墙钟上限×核数并留共享 vCPU 折损） | **¥0.01–0.14** | RTF【B+C】，无 1–2 核实测 |
| **sherpa 分离**（seg-3.0 + CAM++，现生产栈） | 第三方 4 vCPU Xeon 合成音频墙钟 RTF 0.08–0.16【B，research/14 路】；真实会议与 1.5 核下更高 | 0.30–0.60（按 4 核占用折算，未计线程利用率不足，偏保守） | **¥0.12–0.54** | 【B+C】 |
| **3D-Speaker 零件 ONNX 自拼**（FSMN-VAD + CAM++ + 谱聚类，±seg-3.0 重叠） | 官方 RTF 0.03 无硬件口径不可采信【01 路】；CAM++ embedding 单线程量级 0.07–0.10【C，01 路算术】 | 0.10–0.25（embedding+VAD+聚类+可选重叠分割） | **¥0.04–0.23** | 【C】为主，无整管线实测 |
| **pyannote community-1 原生 PyTorch** | 官方无 CPU RTF【A，06 路】；第三方 M3 墙钟 0.52（平均占 3.43 核、含加载、RSS 3.79GiB）【B，06 路】；折算 1–2 核墙钟约 0.9–1.8【C，06 路】 | 1.8–3.6 | **¥0.93–1.85**（按 2 核 4GB ¥1.03/实例小时×墙钟 RTF 直算，与核心折算一致） | 【B+C】 |
| **Picovoice Falcon**（仅算力，不含许可） | 官方单核 0.02 核·小时/音频小时【A，08 路】 | 0.02 | ¥0.01–0.02（算力可忽略；总账见 §2.3 许可摊销） | 【A】官方基准，中文无 DER |
| **FunASR 句级标注**（非纯分离，仅对照） | ASR 必跑（02 路）；CAM++ 7.2M 参数/约 29MB【02 路】 | ASR 已在跑时边际≈CAM++ 一项；独立跑则付全套 ASR | 边际近零 / 独立不成立 | 【A+C】 |
| **Sortformer v2**（CC-BY-4.0，09 路） | 官方仅 GPU 速度；v2 官方 Q8 GGUF 147MB【09 路】；1–2 核 CPU RTF 查不到 | 与 Nemotron 同量级推断【C】，但 4 人硬顶+中文弱（AliMeeting 近 19.63% vs Nemotron 6.40%，口径同为强制对齐/collar0，09/04 路） | 不单独报价——精度与人数已被后继全面压制，成本无优势可言 | 【A+C】 |

读表纪律【C】：Nemotron 与 3D-Speaker 自拼的区间含推断成分，sherpa 为合成音频第三方数，pyannote 为跨硬件折算——**四者都不是同宿主实测**。量级结论（Nemotron/Falcon ≪ 零件管线 ≪ sherpa < pyannote PyTorch）对 q 与 RTF 误差不敏感；精确倍率必须同宿主串行实测后定版。

### 2.3 买现成的总账（许可/订阅摊销）

| 方案 | 计价【来源】 | 每音频小时等效 | 月量敏感性 |
|---|---|---|---|
| pyannoteAI Precision-3 云 API | €0.112（Developer）/€0.096（Starter）每音频小时；€19/€99 月套餐含等额抵扣【A，07 路】https://www.pyannote.ai/pricing （2026-12-25） | **¥0.80–0.93** | 线性，无封顶；100 小时/月≈€19、1,000 小时/月≈€99 量级【07 路算术】 |
| pyannoteAI 托管 Community-1 | €0.035/音频小时【A，07 路】 | ¥0.29 | 线性；精度=开源版，只买运维 |
| pyannoteAI Live-1（实时） | €0.198/€0.170【A，07 路】 | ¥1.41–1.64 | 仅真需实时标签时 |
| Picovoice Falcon Foundation | $6,000/年、25,000 分钟/月（≈416 小时/月）【C 级第三方转述，08 路】 | 用满配额 **$1.20/音频小时≈¥8.5**；用 100 小时/月则 $5.00/小时≈¥35.5 | 固定年费+配额封顶；超额价查不到【08 路】；有初创资格限制 |
| Picovoice Falcon Enterprise | $30,000/年起、同配额【C，08 路】 | 用满 **$6.00/音频小时≈¥42.6** | 同上；离线许可条款公开渠道查不到 |
| pyannoteAI on-prem | Enterprise 自定义报价，最低合同额查不到；强制 NVIDIA GPU（CUDA 13.x）【A，07 路】 | 无法报价 | 与 1–2 核无 GPU 形态脱钩 |

**分界算术【C，承 07 路公式】**：自建边际更便宜 ⟺ 核心 RTF < p/q（p=云单价）。对 Precision-3（p≈¥0.85）：q=0.55 时临界核心 RTF≈1.55——Nemotron（0.03–0.15）、零件管线、sherpa 全部远在临界内，pyannote PyTorch（1.8–3.6）在临界外。即**自建 Nemotron 的算力账比买云便宜约 6–70 倍，自建 pyannote 原生形态比买云还贵**。计入固定工程成本 F 后分界月量 H*=F/(p−c)：c 取 Nemotron 中值 ¥0.05、p=¥0.85，F 若按每月 ¥2,000 摊销（【C】示例，非 cat哥实际工时价），H*≈2,500 小时/月以下买云总账更低——但此分界只在「允许出网」时成立；内网硬门槛下云选项不存在，分界讨论自动失效。

### 2.4 月量级总账示例（算力/订阅费，不含工程人力）

| 月音频量 | Nemotron 自建 | sherpa 自建 | pyannote PyTorch 自建 | Precision-3 云 | Falcon Foundation |
|---|---|---|---|---|---|
| 100 小时 | ¥1–14 | ¥12–54 | ¥93–185 | ≈€19（¥158） | ¥3,550（固定，配额内） |
| 1,000 小时 | ¥10–140 | ¥120–540 | ¥930–1,850 | ≈€99（¥822） | 超配额，价格查不到 |
| 10,000 小时 | ¥100–1,400 | ¥1,200–5,400 | ¥9,300–18,500 | €960–1,120（¥8,000–9,300） | 超配额，价格查不到 |

【C】由 §2.2/§2.3 单价乘月量；Falcon 月摊 $6,000/12=$500≈¥3,550。结论：**在 cat哥 流量量级（同价 Serverless 体验优先、非包月机）下，自建 Nemotron 的分离算力费是噪音级；选型真正的成本变量是工程接入与精度，不是算力账单。**

### 2.5 冷启与体积对 Serverless 的影响

| 方案 | 权重体积 | 运行时体积/内存 | 冷启形态【C 推断为主】 |
|---|---|---|---|
| Nemotron-3 GGUF | 107MB 官方 Q8【A，05 路】 | C++ 二进制+ggml，体积查不到（官方预编译包）；内存官方无数字 | 镜像增量约百 MB 级；mmap 加载，冷启以秒计推断；与 sherpa 同为「原生二进制」档 |
| sherpa 分离 | 34–46MB（seg 5.99/int8 1.54MB + CAM++ 28.3MB）【research/14 路】 | 已在生产镜像内，增量≈权重 | 零新运行时，冷启增量最小 |
| 3D-Speaker ONNX 自拼 | CAM++ ONNX 约 28.3MB + VAD 约 0.5–2MB【01/02 路】 | onnxruntime 级 | 同上，零件档 |
| pyannote community-1 | 权重约 32.8MB【B，06 路】 | CPU torch wheel 下载约 210MB、展开约 0.9GB；误装 CUDA 版约 3GB/5GB【B，06 路】；RSS 实测 3.79GiB【B，06 路】 | 镜像 GB 级、import+加载以十秒计推断、内存须按 4GB 档配——**配额与冷启双杀**：4GB 配置在 Lambda 档 ¥1.70/实例小时，是 2GB 的 2 倍 |
| Falcon | SDK 小、峰值内存 0.1GB【A，08 路】 | 原生 SDK | 冷启最优档；但每次冷启过联网激活校验【08 路】，校验延迟/宽限期未公开 |
| dots.scribe-mini（对照，已出局） | BF16 4.70GB | 生成式全量解码、文本税 55–75% | 与上述不在同一成本物种（前置研究结论） |

冷启计费量化【C】：冷启本身按实例时长计费，30 秒冷启×¥1.03/小时≈¥0.009/次，钱是小头；真正的代价是**短音频的等效 RTF 膨胀**——1 分钟 clip 摊 30 秒冷启，等效墙钟 RTF +0.5，延迟与超时风险先于账单爆炸。推论：短 clip 高频场景选原生二进制档（Nemotron/sherpa/Falcon），PyTorch 档只适合长音频批处理或常驻实例（常驻即放弃 Serverless 弹性，与 cat哥 形态相悖）。

### 2.6 内网离线部署成本

| 项 | Nemotron-3 | sherpa / 零件自拼 | pyannote community-1 | Falcon | pyannoteAI on-prem |
|---|---|---|---|---|---|
| 许可费 | ¥0（OpenMDW-1.1） | ¥0（Apache/MIT） | ¥0（CC-BY-4.0，署名） | 年费且离线条款查不到 | Enterprise 自定义，查不到 |
| 硬件 | 现有 CPU 即可；吞吐公式：每 2 核 worker 日处理≈24/墙钟RTF 音频小时（RTF 0.03–0.10 推断→240–800 小时/日/2 核，须实测打折）【C】 | 同左，RTF 更高、吞吐低约 3–5 倍【C】 | CPU 可跑但慢（RTF~1 量级）；官方 GPU 向 | CPU 极省（0.02 核 RTF） | **强制 NVIDIA GPU**【A，07 路】，须另购卡 |
| 出网点清理 | 预置 GGUF+二进制、关自动拉取【04 路】 | 预置 ONNX 权重 | 预置 gated 权重、关遥测 `PYANNOTE_METRICS_ENABLED=0`【A，06 路】 | **激活校验需联网，气隙跑不起来**【A，08 路】 | 本地部署但合同/GPU 双门槛 |
| 运维 | 钉死 NeMo-Speech.cpp 版本（曾出现预编译版落后 main 加载不了 v3【B，05 路】） | 聚类阈值按场景标定 | torch 版本钉、gated 权重人工接受一次 | 配额监控、校验可用性依赖厂商 | 厂商支持（付费） |

硬件采购价本路不报价：cat哥 现有 X99+18 核 E5 与 Serverless 已付费为既定前提，内网增量硬件需求取决于目标吞吐，公式已给；具体机型价格查证超出本分区且易过期，标查不到/不编。

---

## 3. 许可法务风险汇总表

风险分级：🟢 可商用、义务轻；🟡 可商用但有实质义务/不确定性；🔴 禁商用或未证明可商用（硬门槛下出局）。

| 对象 | 许可【来源路】 | 商用 | 关键义务/风险 | 风险 |
|---|---|---|---|---|
| Nemotron-3-Diarization 权重 | OpenMDW-1.1【A，04 路】https://openmdw.ai/license/1-1/ | ✅ 明示可商用 | 再分发保留许可+通知；输出无限制；防御性终止（主动起诉专利/版权）；AS-IS 第三方权利自负清理；非 OSI 批准许可（条款本身宽松） | 🟢 |
| NeMo-Speech.cpp 运行时 | Apache-2.0【05 路】 | ✅ | 保留通知；项目早期、API 可能变（工程风险非许可风险） | 🟢 |
| pyannote community-1 权重 / pyannote.audio 代码 | CC-BY-4.0 / MIT【A，06 路】 | ✅ | 署名+许可链接+标改动；HF gated 仅下载门（填表+营销邮件），权重须预下载随镜像分发 | 🟢（署名义务） |
| sherpa-onnx 代码 / segmentation-3.0 / CAM++ 权重 | Apache-2.0 / MIT / Apache-2.0【01 路、research/14 路】 | ✅ | segmentation 官方渠道 gated，sherpa release 分发绕开下载门、MIT 署名义务仍在；CAM++ 权重卡声明经第三方转述核到、官方页抓取超时，等级降一档【01 路】 | 🟢（一处声明待官方页复核） |
| 3D-Speaker 代码 / FSMN-VAD 权重 | Apache-2.0 / Apache-2.0 声明【01 路】 | ✅ | FSMN-VAD 与 FunASR 模型许可的适用边界未核清【01 路】；逐权重核对不可省 | 🟡 |
| FunASR 代码 / CAM++ / FSMN-VAD | MIT / Apache-2.0 / Apache-2.0【02 路】 | ✅（纯分离零件） | 只用 VAD+CAM+++聚类避开 ASR 权重时最干净 | 🟢 |
| FunASR ASR 权重（SenseVoiceSmall/Paraformer 等） | FunASR Model License v1.1【02 路】 | ⚠️ 争议 | 须署名+保留模型名；「仅供参考和学习」措辞引发商用边界争议，官方澄清未落槌——纯分离不用它则无此雷 | 🟡（不用即无） |
| ERes2NetV2 中文权重 | 权重卡许可原文查不到【03 路】 | ❓ | 代码仓 Apache-2.0≠权重许可；商用前必须补核 | 🟡 |
| Sortformer v2 | CC-BY-4.0【A，09 路】 | ✅ | 分享权重时署名；不可撤销。死因是 4 人顶+中文弱，非许可 | 🟢 |
| Sortformer v2.1 | NVIDIA Open Model License【A，09 路】 | ✅ 但可撤销 | NVIDIA 可单方更新协议、不接受须停用；专利/版权诉讼终止、赔偿、境外管辖 | 🟡 |
| Sortformer v1（含衍生量化） | CC-BY-NC-4.0【A，09 路】 | ❌ 禁商用 | 付费服务正落 NonCommercial 排除区，无灰色地带 | 🔴 |
| WeSpeaker VoxCeleb 权重 | CC-BY-4.0【10 路】 | ✅ | 署名；英文训练、中文无官方 DER | 🟢（精度另论） |
| WeSpeaker 中文权重（CNCeleb）/ VoxBlink2 线 | 随数据集：CN-Celeb 明文禁商用 / CC-BY-NC-SA-4.0【A，10 路】 | ❌ 禁商用 | `load_model('chinese')` 默认即踩线；多语言 SimAM 亦雷 | 🔴 |
| NeMo MSDD 级联（diar_msdd_telephonic 等） | 仅 NGC Terms of Use，无商用授权语句【12 路】 | ❌ 未证明可商用 | NGC 条款限 NVIDIA GPU 环境、禁作服务提供第三方；硬门槛下未证明=不可用 | 🔴 |
| Picovoice Falcon | 商业年费+配额【08 路】 | ✅ 付费可用 | 激活联网+用量回传条款；SaaS 转供/超额/离线条款公开渠道查不到，须合同确认 | 🟡（商务条款未明） |
| pyannoteAI 云/on-prem | 商业订阅/Enterprise【07 路】 | ✅ 付费可用 | 云：音频出境（可锁 EU）、不用客户数据训练【A，07 路】；on-prem 报价不透明+强制 GPU | 🟡（数据出境） |
| simple_diarizer / LinTO-diarization | GPL-3.0 / AGPL-3.0【11 路】 | ❌ 闭源商用踩 copyleft | AGPL 网络服务触发最强；思路可借、代码不可抄 | 🔴 |

法务一句话【C】：**生产主线只在 🟢 档里选（Nemotron-3 / sherpa 零件 / community-1），🟡 档须逐项书面确认后才可用，🔴 档不进候选、不做衍生。** 所有宽松许可共同的 AS-IS/训练数据权利链自负（03/04 路）是行业通病，靠选大厂明示商用许可（OpenMDW/CC-BY）把风险压到最低档即可，无法归零。

---

## 4. 触发条件（什么情况下改选）

### 4.1 推翻首选（Nemotron-3）的触发器——任一命中即降级为备选 sherpa

1. **spike 实测不过关**：在目标 Serverless 实例 1–2 核上 offline 预设墙钟 RTF >0.30（即核心 RTF >0.6、算力费 >¥0.25–0.54/音频小时且并发余量不足），或长音频（1–2 小时）内存不平坦/超 2GB 档。05 路明确此为最大未知数、一天 spike 可答。
2. **中文自有集 DER 不达标**：AliMeeting 6.40/10.47 是同分布（训练含 AliMeeting train）+强制对齐参考口径、偏乐观（04 路）；自有中文会议集上若显著差于 sherpa/community-1 同口径对照（如差 >3 个百分点【C 阈值建议】），精度优先改选。
3. **>8 人或长会议累计 >8 人成常态**：8 槽硬顶、超限无官方兜底（04 路）；此类流量占比高时改选无人数硬顶的聚类管线（sherpa/零件自拼），或 Nemotron+分窗声纹链接自研层（工程量另计）。
4. **需要声纹 embedding 出口**（跨录音身份关联、注册说话人）：Nemotron 只出匿名段表、无 embedding（04 路）；此需求成立时聚类管线（CAM++）不可替代，Nemotron 只能做段表层。
5. **需要低延迟流式标签**（<1 秒）：流式预设计算量为 offline 的 10–20 倍、1–2 核大概率跌破实时且 DER/SCA 同步退化（04/05 路）；真流式需求改评估 pyannoteAI Live-1（出网）或接受离线批处理产品形态。

### 4.2 改选云 API（pyannoteAI Precision-3）的触发器

- 客户合同/合规允许音频出网至 EU，且月量 ≤约 1,000–3,000 小时（07 路分界），且音频以远场/高重叠中文为主（AliMeeting 15.2 vs 20.3、RAMC 10.5 vs 20.8 的商业增益区【07 路】）→ 买云总账与精度同时最优，自建只保留内网兜底。
- 反之，干净近场中文为主（AISHELL-4 型，商业增益≈0【07 路】）或月量 >约 4,000 小时 → 自建划算，云降为标尺。

### 4.3 改选 Falcon 的触发器

- Picovoice 书面给出**离线激活/气隙许可 + SaaS 转供条款 + 超额单价**，且月量稳定在配额（416 小时/月）附近使摊销可接受，且自测中文 DER 过关（官方无中文数字、独立评测与官方打架【08 路】）→ 其算力/体积形态最优，可进主线。任一条件缺失维持排除。

### 4.4 其他改选/复评触发器

- **pyannote community-1 ONNX 化 + VBx 自研落地**且同宿主 RTF 压到核心 RTF <0.3：精度标尺升级为生产候选，与 Nemotron 同口径对测后定（06 路指出的正确形态）。
- **OpenMDW/NVIDIA 条款变更**或 NeMo-Speech.cpp 停更：Nemotron 权重许可不可撤销性弱于 CC-BY 的部分需法务复评；运行时可切社区 transcribe.cpp/speech.cpp 备胎（05 路），不构成停产。
- **Serverless 单价 q 大幅变化**（如被迫迁 Lambda 档 q→0.90+）：所有自建方案等比涨价，排名不变；仅 pyannote PyTorch 与云 API 的相对关系翻转点移动（§2.3 公式复算）。
- **13–17 路结论落盘后**若出现新的可商用候选（如 DiariZen 等本路未覆盖对象），本矩阵须增行复评——本路排名仅在 01–12 路已核实候选集内成立。

---

## 5. 未核实项（查不到，不编）

1. **Nemotron-3 在 1–2 核 x86 Serverless 的真实 RTF/内存/冷启**：官方无 CPU 数字（04 路），本路 ¥0.01–0.14/音频小时为【B+C】推断区间，spike 实测前不可对外承诺。
2. **cat哥实际 Serverless 单核价 q 与月音频量**：不在公开信息内；本路以 q=¥0.40–0.90 假设带与月量三档示例代之，代入真实值后分界点（§2.3/§4.2）须复算。
3. **13–17 路分区结论**：写作时 `commercial/` 仅有 01–12 路文件；DiariZen 等可能候选未进本矩阵，排名完整性以已落盘候选集为限。
4. **Falcon 超额单价、离线许可、SaaS 转供条款**：公开渠道查不到（08 路），$6,000/$30,000 年费为第三方转述【C 级】，须厂商书面报价。
5. **pyannoteAI on-prem 最低合同额**：官方未公布（07 路）。
6. **3D-Speaker 整管线 1–2 核 RTF、CAM++ 权重卡官方页原文、ERes2NetV2 权重许可原文、FSMN-VAD 许可边界**：分别见 01/03 路未核实项，本路成本/法务行已按降级证据标注。
7. **各方案同宿主同音频 DER 对照**（尤其 sherpa vs Nemotron vs community-1 中文自有集）：无公开同口径数据（research/14 路），精度排名部分依赖官方各自口径，触发条件 §4.1-2 即为此设。
8. **内网硬件采购价与电费/机房摊销**：超出本分区且价格易过期，未查证、不报价；吞吐公式见 §2.6。
9. **阿里云 FC 大陆 CU 单价 ¥0.00011**：第三方算例转述【B】，官方大陆定价页本路未直接抓取核对；国际站官方系数与美元价已核【A】，量级一致。

---

## 来源清单（2026-12-25 访问）

- 分区文件：`commercial/01-3dspeaker.md`、`02-funasr.md`、`03-embedding.md`、`04-nemotron3-official.md`、`05-nemotron3-cpu.md`、`06-pyannote-community1.md`、`07-pyannoteai-commercial.md`、`08-picovoice-falcon.md`、`09-sortformer-license.md`、`10-wespeaker.md`、`11-speechbrain-others.md`、`12-nemo-msdd.md`；`research/14-sherpa-pyannote-compare.md`（sherpa RTF/体积）。
- 【A】AWS Lambda 定价：https://aws.amazon.com/lambda/pricing
- 【A】阿里云 FC 按量计费（国际站）：https://www.alibabacloud.com/help/en/functioncompute/pay-as-you-go-billing-methods
- 【B】FC 大陆 CU 价算例：https://twwy.net/blog/agent-sandbox-vs-functions/
- 【A】OpenMDW-1.1 原文：https://openmdw.ai/license/1-1/
- 【A】pyannoteAI 定价：https://www.pyannote.ai/pricing
- 其余模型卡/仓库 URL 见各来源路文件，本路不重复罗列。
