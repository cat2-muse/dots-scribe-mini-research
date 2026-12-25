# 商用纯说话人分离选型深度研究报告（sherpa 之外）

> 范围：cat哥原话「商用，的话，除了 sherpa 的 pipeline 还有什么推荐？」
> 随后纠正不要浅层即时推荐、要深度研究。方法：18 路 leaf subagent
> 分 3 批错峰并行（commercial/01–18），17 号独占沙箱推理串行实测。
> 场景：中文为主、生产 Serverless 约 1–2 核无 GPU、商用硬门槛、
> 公司内网不出网。证据分级：官方/论文/第三方/本地实测严格分开；
> 许可逐个核原文；DER 必标 collar/数据集/重叠，口径不同不直接排名。
> 日期 2026-12-25。浅层推荐四条已逐条复核，两条被推翻或大幅修正
> （3D-Speaker、FunASR），见下。


> 后续：署名即可商用专题（12 路）见 [attribution/REPORT.md](attribution/REPORT.md)。

## 结论排名先行

1. **Serverless 生产首选：NVIDIA Nemotron-3-Diarization 官方 GGUF Q8
   + 官方 NeMo-Speech.cpp，离线批处理形态。** OpenMDW-1.1 明说可
   商用、8 人硬槽位、107MB、沙箱 1–2 核实测 RTF 0.09–0.19
   （长音频口径）、RSS 144–252MB。唯一前置条件：默认阈值在中文
   fixture 上整段漏人，必须用自有中文音频标定 onset/offset 后上线；
   >8 人场景保留 sherpa 兜底。
2. **备选/兜底：现有 sherpa 分离管线不撤。** 短片段最快、组件许可
   干净；但长音频 RSS 800MB+、聚类阈值脆、自动定人数弱。定位从
   「默认主线」降为「短片段 + >8 人 + 对照基线」。
3. **内网离线首选同 Nemotron-3**（权重预置、零出网、零激活）；
   人数不限/要声纹身份时用 pyannote community-1 组件 ONNX 化 +
   自研 VBx（不要原生 PyTorch 形态）；付费真 air-gapped 谈
   Speechmatics（官方宣称 CPU+air-gapped，价格查不到须谈判）。
4. **精度标尺：pyannote community-1**（无 collar 全自动口径最严、
   CC-BY-4.0），只作离线参照不上生产；可出网时 Precision-3 云 API
   （€0.096–0.112/音频小时）是中低量最优，但 on-prem 强制 GPU、
   内网硬门槛下出局。
5. **被推翻的浅层推荐**：3D-Speaker 不是独立推荐——与 sherpa 组件
   重叠约八成，好看 DER（AISHELL-4 10.30/AliMeeting 19.73）是外挂
   pyannote segmentation 的合体数字，不开重叠模块官方自报
   23.04/32.79；只作可拆零件参照。FunASR「分离」是 ASR 句级标注
   后处理，不是纯分离成品，纯要时间轴须白跑 ASR 或自拆零件。

## 对照表（DER 口径互不可直排，16 号方法论：零对可直接相减）

| 方案 | 许可 | 体积 | 中文 DER（口径） | CPU RTF | 人数 | 重叠 | 流式 | 内网 |
|---|---|---|---|---|---|---|---|---|
| **Nemotron-3** | OpenMDW-1.1 可商用 | GGUF Q8 107MB | AliMeeting 近6.40/远10.47（强制对齐参考、训练同源，偏乐观） | 沙箱实测离线1核0.19/2核0.13（长音频） | 硬顶8 | 逐帧多标签 | 有但贵6.5倍，不承诺 | ✅零出网 |
| sherpa 分离（基线） | Apache/MIT 组合 | 34–46MB | 官方无 DER | 沙箱短0.07/长0.16–0.17，RSS长800MB+ | 聚类不限，定数脆 | powerset 窗内≤3/帧内≤2 | 否 | ✅ |
| 3D-Speaker 管线 | 代码Apache，权重卡面Apache（逐件未闭环） | 零件约35MB+PyTorch全家桶 | 10.30/19.73（口径未声明、合体） | 官方0.03多核口径，1–2核查不到 | 谱聚类1–15 | 靠外挂pyannote seg | 否 | 改造后可 |
| FunASR 标注 | 代码MIT，分离组件Apache，ASR权重协议有争议 | 小模型+PyTorch | 无官方DER（10.30是3D recipe） | embedding单项0.013非整管线 | 谱聚类，短录音脆 | 无 | ASR流式≠分离流式 | 可 |
| pyannote community-1 | CC-BY-4.0 须署名，gated留资 | 权重约33MB+torch展开~0.9GB | AISHELL-4 11.7/AliMeeting 20.3/RAMC 20.8（无collar全自动） | 第三方M3 0.52，折算1–2核约0.9–1.8 | 不限，先验齐全 | powerset同sherpa | 否 | ✅须关遥测 |
| Sortformer v2/v2.1 | CC-BY-4.0 / NVIDIA许可可撤销 | GGUF Q8 147MB(v2) | AliMeeting近19.63/11.73（collar0强制对齐） | 无官方CPU数 | 硬顶4，超限DER 41–43% | 逐帧多标签 | 是 | ✅ |
| Picovoice Falcon | 付费年费+分钟配额 | 未公开 | 中文零公开数字 | 官方单核RTF约0.02 | 宣称不限 | 未核 | 否（流式另产品） | ❌激活须出网 |
| pyannoteAI Precision-3 | 付费云/on-prem企业档 | — | AISHELL-4约11.4级（P2同表，增益≈0） | 云€0.096–0.112/音频小时 | 不限 | 是 | Live-1另计 | ❌on-prem强制GPU+计量回传 |
| MOSS-Transcribe-Diarize | Apache-2.0 | 0.9B，Q8 GGUF 987MB | 官方DER查不到，MS-Bench 12.74@collar0.5 | 8线程0.55–0.78，1–2核外推>1 | 软上限 | 生成式双出 | 否 | ✅但文本税同dots |
| 国内云API（阿里/腾讯/讯飞） | 付费捆ASR | — | 中文DER零公布 | ¥0.79–1.2/音频小时（C级转引） | 腾讯10人等 | 未核 | 部分 | 腾讯/讯飞私有化须谈 |

成本量级（18 号，单核价假设 ¥0.40–0.90/核·小时可复算）：每音频
小时 Nemotron 约 ¥0.01–0.14、sherpa ¥0.12–0.54、pyannote 原生
PyTorch ¥0.93–1.85（比买 Precision-3 云还贵）、Falcon 配额用满
摊销 $1.20–6.00。纯说话人能单独买的只有 pyannoteAI，其余商业
API 全是分离捆 ASR 付费（分离附加费只占总价 9–29%）。

## 沙箱实测（17 号，11 例合成 fixture 共 163.2s，串行独占）

宿主 EPYC 9D25 Zen5，丢首轮取中位。合成拼接 gold 使 DER 绝对值
系统性抬高，不可与官方会议 DER 直比，只作同 fixture 相对排序。

| 配置 | 限核 | RTF | 实时倍数 | 峰值RSS | DER@0 | DER@0.25 | 人数全对 |
|---|---|---:|---:|---:|---:|---:|---:|
| Nemotron 离线默认阈值 | 1核 | 0.128 | 7.8x | 144MB | 21.9% | 16.3% | 6/11 |
| Nemotron 离线默认阈值 | 2核 | 0.091 | 11.0x | 144MB | 21.9% | 16.3% | 6/11 |
| Nemotron 离线 onset0.5 探索 | 2核 | 0.093 | 10.8x | 144MB | 15.9% | 9.0% | 9/11 |
| Nemotron 默认流式 | 1核 | 0.831 | 1.2x | 166MB | 18.5% | 13.0% | 10/11 |
| sherpa seg+CAM++ thr0.5 | 1线程 | 0.068* | 14.7x | 215MB | 18.1% | 10.4% | 8/11 |
| sherpa seg+CAM++ thr0.5 | 2线程 | 0.070* | 14.2x | 215MB | 18.1% | 10.4% | 8/11 |

\* sherpa wall 不含约 0.6s 模型加载，Nemotron 含每文件进程+加载。
10 分钟合成长音频：Nemotron 离线 1核 RTF 0.191/2核 0.133、RSS
252MB；sherpa 1线程 0.171/2线程 0.162、RSS 793–813MB。
关键判定：官方 GGUF+官方运行时路径成立可直接跑；默认阈值
（callhome 调参）整段漏人是硬坑，阈值必须自有中文音频标定；
四人例第 4 人被并入是模型归属问题非阈值问题；流式贵 6.5 倍、
1 核长静音例慢于实时，不要承诺流式。pyannote community-1 因
gated 需账号 token 未跑（不绕过），FunASR/3D 独立管线超时间盒
未跑，CAM++ 本体已在 sherpa 基线中实测。全程无执行拦截。

## 真实标注集小样本横测（19 号，AliMeeting/AISHELL-4 各 2 窗共 20 分钟）

cat哥批准后缩小子集：4 条真实录音各 5 分钟窗（Ali 2 人低重叠 +
4 人 65% 重叠、AISHELL 5 人 + 4 人），远场 ch0、原始 RTTM、
串行 2 线程，宿主 EPYC 9D64 Zen4。细节见
[19-realbench.md](19-realbench.md)，结果
results/commercial19-summary.json。

| 配置 | DER@0 | DER@0.25 | 人数全对 | 重叠 R/P | RTF | RSS |
|---|---:|---:|---:|---|---:|---:|
| Nemotron 默认阈值 | **12.41%** | **4.42%** | **4/4** | 0.895/0.827 | 0.172 | 202MB |
| Nemotron onset0.5 | 14.21% | 5.48% | 4/4 | 0.958/0.754 | 0.172 | 202MB |
| sherpa thr0.5 | 37.50% | 25.42% | 0/4 | 0.803/0.872 | 0.299 | 547MB |

三条修正：①合成集「默认阈值漏人」在真实集不复现，默认档人数
4/4 且 DER 最好；②合成集调出的 onset0.5 跨域变差（FA 爆炸），
阈值不许抄；③sherpa 合成集与 Nemotron 接近是假象，真实远场
聚类阈值 0.5 过拆崩塌（4 人出 16）。选型不修正、主线加强；
Nemotron 训练含两集 train，本测同源偏乐观，自有集验证仍必做。
pyannote gated、FunASR/3D 独立管线内存/时间盒外，均未跑。

## 逐名理由与硬伤

- **Nemotron-3（首选）**：唯一同时满足真纯分离、8 人、中文训练
  覆盖（AISHELL-4/AliMeeting 真实数据+6745h 模拟混合）、许可
  干净、官方 CPU GGUF 路径、沙箱实测 1–2 核实时富余。硬伤：
  8 人硬顶无兜底、默认阈值漏人须标定、中文官方数字同分布偏
  乐观、无 embedding 出口（要声纹身份须外挂）、cgroup quota 下
  线程行为未验证（CLI 无线程参数，靠 taskset 限亲和）。
- **sherpa（保留兜底）**：便宜现成同栈，精度从未被官方证明，
  长音频内存与定人数是硬伤。embedding 选 CAM++ zh-en advanced
  为默认（03 号），ERes2NetV2 中文 EER 更好但权重许可原文
  查不到，商用前必须直达原卡核；<1s 短话轮所有 embedding 全崩，
  聚合窗须 ≥1.5–2s。
- **pyannote community-1（标尺）**：VBx 聚类机制优于凝聚聚类，
  无 collar 口径最诚实；原生 PyTorch 形态与 Serverless 相冲，
  要用精度就 ONNX 化两组件+自研 VBx。gated 只是留资门，
  内网须预置权重并关遥测断网冒烟。
- **付费三家**：Falcon 算力最优但激活出网+配额天花板+SaaS
  转供限制，谈判型候选，先谈书面离线许可再用；pyannoteAI
  云版中低量最优（<约1000小时/月），on-prem 出局；Speechmatics
  是商业 on-prem 首谈对象（CPU+air-gapped 宣称，价格黑箱）。

## 避雷清单（许可/形态一票否决）

- DiariZen 权重 CC BY-NC 禁商用（中文 DER 最强也出局，只作标尺）；
  Sortformer v1 CC-BY-NC；WeSpeaker 中文 CNCeleb 权重禁商用、
  VoxBlink2 线 CC-BY-NC-SA；NeMo MSDD 许可未证明可商用（NGC
  条款与无 GPU 商用服务冲突）；simple_diarizer GPL-3.0、
  LinTO AGPL-3.0；EEND 家族全员出局（无权重或禁商用，LS-EEND
  许可不明暂出局，是唯一值得索书面授权者）；SpeechBrain 整套
  出局（oracle 口径、英文训练）；生成式新秀 MOSS/VibeVoice/
  SoulX 文本税与 dots 同构，1–2 核过不了标尺，MOSS 仅观望。
- 口径雷：CH109 是英文电话不是中文；3D-Speaker 对照列失真；
  FunASR 的 10.30 是 3D recipe 不是 FunASR 管线；各家 DER
  零对可直接相减（16 号可比性矩阵）。

## 最终选型建议

- **Serverless 生产**：Nemotron-3 GGUF 离线批处理为主线（先做
  0.5–2 天 spike：钉运行时版本/权重哈希、cgroup quota 下复测
  RTF/RSS、自有中文音频标定阈值、>8 人 sherpa 兜底路由），
  sherpa 保留短片段与兜底。触发降级：spike RTF>0.30、自有集
  DER 差 sherpa >3pp、>8 人成常态、需 embedding 出口。
- **内网离线**：同 Nemotron-3 预置部署；人数不限/声纹身份场景
  补 pyannote 组件 ONNX 自组；付费 air-gapped 谈 Speechmatics。
- **精度标尺**：pyannote community-1 离线参照（collar=0 主报），
  自建中文验收集按 16 号规格（筛选集约 3h、决策集约 8–10h、
  重叠事件持续/短插话各 ≥100、双人标注裁决）再谈 pp 级名次。

## 分区索引

commercial/01 3D-Speaker · 02 FunASR · 03 embedding 选型 ·
04 Nemotron-3 官方 · 05 Nemotron-3 CPU/GGUF · 06 pyannote
community-1 · 07 pyannoteAI 商业版 · 08 Picovoice Falcon ·
09 Sortformer 许可终核 · 10 WeSpeaker · 11 SpeechBrain 等 ·
12 NeMo MSDD · 13 EEND · 14 生成式新秀 · 15 商业 API ·
16 DER 方法论 · 17 沙箱实测 · 18 成本矩阵 ·
19 真实标注集小样本横测。
实测原始结果 results/commercial17-*.json、
results/commercial19-summary.json，权重/音频/数据集不入仓。
18 路全部完成，无挂路（分批错峰避开了上轮 429）。
