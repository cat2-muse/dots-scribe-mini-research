# 11 精度成本复核汇总：署名即可商用的说话人分离（Serverless 1–2 核）

> 路线：「署名即可商用的说话人分离模型」深研第 11 路（精度成本复核汇总）。
> 场景：cat哥收费网站、Serverless 约 1–2 核 CPU 无 GPU、中文为主、愿意页脚署名。
> 方法：纯桌面汇总，**未跑模型、未重测**。数字全部引既有报告并标来源与口径：
> `commercial/REPORT.md`（18 路总报告）、`16-der-methodology.md`（DER 口径）、
> `17-sandbox-bench.md`（沙箱实测，唯一本地推理证据）、`18-cost-matrix.md`（成本矩阵）、
> `14-generative-newcomers.md`（MOSS/dots）、本目录 `01–06`（署名许可逐路）。
> 日期 2026-12-25。查不到写查不到。
>
> **硬纪律（16 号）**：各家官方中文 DER 口径不同（collar / 参考版本 / 通道 / split /
> 训练同源 / 人数先验至少六维不同），**零对可直接相减排名**。本文 DER 表只作
> 量级锚与失效模式假设；精度名次只能靠同音频、同参考、同评分器的自有集重测。
> 能合法读的只有各家表内同口径纵向对照（见 §2.2）。

## 结论先行

1. **署名意愿不改变主选，只改变「谁能入围」。** 页脚署名让 CC-BY-4.0 系
   （pyannote community-1、Sortformer v2）从「须署名」变成「零摩擦」，但两者的
   死因从来不是署名：community-1 死于原生 PyTorch 运行时（1–2 核约实时量级、
   RSS 约 3.8GiB，18 号/attribution-02），Sortformer v2 死于中文弱 + 4 人硬顶
   （attribution-03）。**主选仍是 Nemotron-3-Diarization 官方 GGUF Q8 离线批处理**
   （OpenMDW-1.1，纯 SaaS 连署名都不欠，页脚属自愿透明，attribution-04）。
2. **兜底仍是现有 sherpa 组合**（segmentation-3.0 MIT + CAM++ Apache-2.0 卡面，
   全场署名成本最低，attribution-05）：短片段快、人数无硬顶、带 embedding 出口；
   长音频 RSS 793–813MB 与聚类阈值脆是硬伤（17 号实测）。
3. **精度标尺仍是 pyannote community-1**（CC-BY-4.0，页脚短署名+许可页全量声明
   即合规形态，attribution-02）：无 collar 全自动口径最严、最诚实，只作离线参照
   不上生产；要上生产须 ONNX 化两组件 + 自研 VBx，触发条件见 §5。
4. **成本量级经 17 号实测修正后仍是噪音级。** 18 号推断 Nemotron 每音频小时
   ¥0.01–0.14【B+C 推断】偏乐观；按 17 号长音频实测核心 RTF 折算（q=¥0.40–0.90/
   核·小时，18 号假设）约 **¥0.08–0.24/音频小时**【本文算术】，sherpa 长音频约
   ¥0.13–0.29。选型真正的成本变量是工程接入（阈值标定）与精度，不是算力账单。
5. **生成式（MOSS / dots）许可干净但形态出局**：两者 Apache-2.0、署名无摩擦，
   但无纯说话人模式、文本税占输出 token 60–80%（dots，REPORT/14 号），1–2 核
   RTF 大概率 >1，观望不接主线。

---

## 1. 入围者与署名地位

入围标准：署名（页脚+许可页）后可合法商用，且纯说话人时间轴可提取。
许可细节见本目录 01–06 路，本文只登记结论。

| 入围者 | 权重许可 | 署名地位（收费 SaaS） | 人数 | 重叠 | 纯分离 |
|---|---|---|---|---|---|
| **Nemotron-3-Diarization** | OpenMDW-1.1（运行时 Apache-2.0） | 纯 SaaS 不触发 notice，页脚自愿；分发须带许可全文+来源通知（attribution-04） | 硬顶 8 槽 | 逐帧多标签双出 | ✅ 真纯分离，无 embedding 出口 |
| **sherpa 组合**（seg-3.0 + CAM++ zh-en advanced） | MIT + Apache-2.0（卡面，B 级待原卡存档） | 无 CC-BY 件，页脚超额履行；分发附 LICENSE（attribution-05） | 聚类不限，自动定数脆 | powerset 窗内≤3/帧内≤2 | ✅，且有 embedding 出口 |
| **3D-Speaker 绿灯拼法**（FSMN-VAD + CAM++ + 谱聚类，±seg-3.0） | Apache-2.0 卡面 / MIT（seg） | 页脚+随附 LICENSE/NOTICE 闭环（attribution-06）；ERes2NetV2 未闭环不进默认档 | 谱聚类 1–15（REPORT） | 不开 seg 无双出；开 seg 靠外挂 pyannote | ✅（不开重叠精度代价大，见 §2） |
| **pyannote community-1** | CC-BY-4.0 整包（seg 单独 MIT、embedding CC-BY-4.0、代码 MIT） | **真·署名即可**：页脚短署名+许可页五要素（attribution-02）；gated 只是留资门 | 不限，先验齐全 | powerset 同 sherpa | ✅，VBx 聚类 |
| **Sortformer v2** | CC-BY-4.0，不可撤销 | 真·署名即可，四要素文案（attribution-03） | 硬顶 4，超限 DER 38.90–42.56%（DIHARD III，collar 0、计重叠） | 逐帧多标签 | ✅ 流式原生 |
| Sortformer v2.1 | NVIDIA Open Model License，**可撤销**、可单方更新 | 页脚替代不了 Notice 文件义务；不是「署名即可」（attribution-03） | 硬顶 4 | 同上 | ✅，但被 Nemotron-3 全面支配 |
| **MOSS-Transcribe-Diarize 0.9B** | Apache-2.0（14 号原文核到） | 署名无摩擦 | 软上限（生成式） | 生成式双出 | ❌ 不能关文本，文本税同 dots |
| dots.scribe-mini | Apache-2.0（REPORT） | 署名无摩擦 | 生成式 label，无声纹出口 | SOR 口径自创 | ❌ 文本占输出 token 60–80%、约 55–75% GPU 时间 |

出局不入围（署名救不了，REPORT 避雷清单）：DiariZen（CC BY-NC）、Sortformer v1
（CC-BY-NC）、WeSpeaker 中文 CNCeleb 权重（禁商用）、NeMo MSDD（未证明可商用）、
simple_diarizer GPL-3.0 / LinTO AGPL-3.0、EEND 家族、Falcon（付费+激活出网，
非署名问题）。FunASR 句级标注不是纯分离成品，不进纯分离排名（REPORT/18 号）；
其纯分离零件即上表 3D 绿灯拼法，捆 ASR 权重则触发 FunASR Model License v1.1
署名+商用边界未落槌灰区（attribution-06），纯分离路线绕开。

---

## 2. 中文 DER 口径表（不可直排）

### 2.1 逐项登记（引 16 号 §1.2 / REPORT / attribution-03 / 14 号）

| 候选 | 中文 DER（官方） | collar | 计重叠 | 人数先验 | 参考版本 / split / 通道 | 训练同源标注 |
|---|---|---|---|---|---|---|
| Nemotron-3 | AliMeeting Test 近场 **6.40%** / 远场 **10.47%**（30.4s 离线档，各 20 条、2–4 人）；无 AISHELL-4/RAMC 评测 | 0（CALLHOME 例外 0.25） | 计 | 无 oracle 口，模型出（8 槽硬顶） | **强制对齐参考**（官方警告换参考即换协议）；Near/Far 分报 | **明示同源**：真实训练含 AISHELL-4 Train、AliMeeting Train（强制对齐）+ AliMeeting 耳机轨模拟混合 6,745h → 同分布评测，偏乐观 |
| Sortformer v2 | AliMeeting Test @30.4s 近 **19.63%** / 远 **21.09%** | 0 | 计 | 无 oracle 口（4 槽硬顶） | 强制对齐参考，20 条（与 Nemotron 同协议族，attribution-03） | 训练构成与中文集关系：查不到（09/03 路未核到明示同源声明） |
| Sortformer v2.1 | AliMeeting Test @30.4s 近 **11.73%** / 远 **13.55%** | 0 | 计 | 同上 | 同上 | 同上，查不到 |
| pyannote community-1 | AISHELL-4 **11.7%** / AliMeeting ch1 **20.3%** / RAMC **20.8%** | **0（明示 no forgiveness collar）** | 计（明示不跳过） | **全自动不给人数（明示）** | 各集原始参考（推断，卡上未声明改参考）；AliMeeting 明示 channel 1；split/聚合细节查不到 | 整包训练构成未公布，查不到；segmentation-3.0 训练含 AISHELL/AliMeeting/AMI train |
| 3D-Speaker 合体管线（w/ Overlap） | AISHELL-4 **10.30%** / AliMeeting **19.73%**；w/o Overlap **23.04% / 32.79%** | **未声明**（评分脚本默认 0） | 未声明（脚本默认计） | 未声明（支持 oracle `--speaker_num`，表是否用查不到） | 全未声明 | CAM++ 中英 200k 说话人训练（构成未公开）；分割为外挂 pyannote segmentation-3.0（训练含中文集 train）——好看数字是合体数字 |
| 3D 绿灯拼法（不开 seg） | 无独立官方 DER；最近锚点为上行 w/o Overlap 23.04%/32.79%（口径未声明，且该管线含 FSMN-VAD+merge_vad 等，≠绿灯三件套原样） | — | 无双出 | 谱聚类自动定数 | — | 同上 |
| sherpa 组合 | **官方无 DER** | — | — | 可给 `num_clusters` 或阈值定数 | — | seg-3.0 + CAM++，与 3D 神经组件大面积重叠 |
| MOSS-Transcribe-Diarize | 官方 DER **查不到**（只给 CER/cpCER/Δcp）；第三方 MS-Bench **12.74%**（5 分钟切段） | **0.5s**（比 dots 0.25s 还宽容） | MS-Bench 口径细节本文未复核，查不到 | 生成决定 | MS-Bench 测试集（非 AISHELL/AliMeeting 标准 split） | 训练构成未写明，查不到（14 号） |
| dots.scribe-mini | 六 split（AMI+AliMeeting+AISHELL-4 × Short/Long）宏平均 **6.26%**；逐 split 未公开，中文子集拆不出；NOTSOFAR-1 6.26% | **0.25s** | 计 | 生成决定，无 oracle 声明 | **final600 归一化参考**（>600ms 停顿切开）；自选 Short ≤60s / Long ~10min 切片宏平均；通道细节查不到 | 训练构成未公开，是否含中文集 train 查不到；vLLM BF16 GPU 口径，GGUF/CPU DER 未公布 |

数据集本身测的不是同一件事（16 号 §1.1）：AISHELL-4 是 4–8 人远场阵列、
eval 重叠率约 9.31%（论文口径）；AliMeeting 是 2–4 人刻意高重叠、远场+耳机双轨；
RAMC 是 2 人手机近场、参考标注无重叠（双出在 RAMC 上反而被罚）。community-1
在 RAMC（2 人）20.8% 高于 AISHELL-4（4–8 人）11.7%，证明 DER 大头常由参考
标注约定与边界误差决定。把三集平均成一个「中文 DER」是范畴错误。

### 2.2 唯一能合法读的比较（同表同口径，16 号 §1.3）

- **Nemotron-3 vs Sortformer v2/v2.1**（同强制对齐参考、collar 0、同 30.4s 档）：
  代际增益可信。v2 中文近场 19.63% 基本不可用、v2.1 11.73% 可用不强、
  Nemotron-3 6.40%——这是全表唯一一组可相减的中文数字，结论是 Sortformer
  两版均被后继支配，署名意愿不改变此判定（attribution-03）。
- **3D w/o → w/ Overlap**：23.04/32.79% → 10.30/19.73%，落差主要买的是神经
  分割边界而非重叠双出本身。含义：绿灯拼法不开 seg 的精度天花板低；
  要精度就得带 seg-3.0（MIT，合法，摩擦只在 gated 下载渠道，attribution-06）
  ——而带 seg 的拼法与 sherpa 组合实质同构，独立选型价值消失，只作零件参照。
- **Nemotron-3 延迟档/通道退化**：离线 30.4s 档 → 0.32s 档 DER 涨 0.79–3.53pp、
  Near→Far 涨约 4pp（16 号引 04 路）。远场税与流式税是量级锚点。
- **community-1 vs legacy 3.1 vs precision-2**（同卡同表）：版本增益方向可信，
  非严格消融。
- **dots mini vs 30B**（同 collar/final600/split）：六 split 持平（6.26 vs 6.28）。

**禁止读法**：Nemotron 远场 10.47%（强制对齐参考+训练同源）与 community-1
20.3%（原始参考、ch1、全自动）之间隔着参考版本、通道、训练同源三重不同，
表面 10pp 差距不能读作精度差距；dots 6.26%@0.25s 与任何 collar=0 数字之间
隔着整层 collar（且 collar 会吞掉 <500ms 短插话）；MOSS 12.74%@0.5s 更宽容、
不同集。中文远场会议 collar=0 全自动 DER 的现实量级锚约 10–20%，近场/宽
collar 可到个位数（16 号）——仅此而已。

### 2.3 本地同 fixture 相对排序（17 号，合成探针非 DER 估计器）

11 例合成拼接 fixture 共 163.2s，gold 含源语句内部停顿，DER 绝对值系统性抬高，
不可与官方会议 DER 直比，只作同 fixture 相对排序与失败模式定位（16/17 号）：

| 配置 | DER@collar0 | DER@collar0.25 | 人数全对 | 备注 |
|---|---:|---:|---:|---|
| Nemotron 离线 onset0.5 探索（2 核） | 15.9% | 9.0% | 9/11 | 阈值探索值，未在真实数据验证，不可抄 |
| sherpa seg+CAM++ thr0.5 | 18.1% | 10.4% | 8/11 | thr0.7 崩到 33.9%/27.1%（阈值脆） |
| Nemotron 离线默认阈值 | 21.9% | 16.3% | 6/11 | callhome 调参默认值整段漏人，接入必标定 |
| Nemotron 默认流式 | 18.5% | 13.0% | 10/11 | 人数最好但贵 6.5 倍（见 §3） |

失败模式（17 号）：Nemotron 4 人例第 4 人被并入第 2 人是模型归属问题非阈值
问题；段首普遍晚 0.2–0.5s（pad 可调未扫）；sherpa 三重叠只出 2 人、短抢话
无双出。中文 fixture 样本太少（同一说话人），只能说没崩，不能当中文精度证据。
community-1 因 gated 无 token 未跑（不绕过），3D/FunASR 独立管线超时间盒未跑，
CAM++ 本体已在 sherpa 基线中实测（17 号 §5）。

---

## 3. CPU RTF / 内存 / 体积（标证据等级）

宿主口径（17 号）：EPYC 9D25 Zen5、taskset 限亲和（非 cgroup quota）、串行独占、
丢首轮取中位；同机争抢使 wall 偏保守。Serverless quota 下线程行为未验证，
上线前须在目标实例复测。

| 方案 | 体积 | 1–2 核 RTF（墙钟） | 峰值 RSS | 证据 |
|---|---|---|---|---|
| **Nemotron-3 GGUF Q8 离线** | 权重 107MB + 运行时约 22MB | 短 fixture 1 核 0.128 / 2 核 0.091（含每文件进程+加载）；**10 分钟长音频 1 核 0.191（5.2x）/ 2 核 0.133（7.5x）**——估成本用长音频口径 | 144MB（短）/ 252MB（10 分钟） | 17 号实测 |
| Nemotron-3 流式档 | 同上 | 1 核 0.831 / 2 核 0.586，长静音例 1 核 1.216 慢于实时；贵离线约 6.5 倍 | 165–166MB | 17 号实测。**1–2 核不承诺流式** |
| **sherpa 组合** | 约 34MB（seg fp32 5.7MB + CAM++ 28.3MB；REPORT 记 34–46MB 含变体） | 短 fixture 1 线程 0.068 / 2 线程 0.070（不含约 0.6s 加载，≤10s 单窗口 flattering）；**10 分钟长音频 0.171 / 0.162** | 215MB（短）/ **793–813MB（10 分钟，窗口 embedding 累积）** | 17 号实测。引用 RTF 必须带时长口径 |
| 3D 绿灯拼法（ONNX 自拼） | CAM++ 约 28.3MB + FSMN-VAD 约 0.5–2MB（18 号）；带 seg +5.7MB | 整管线 1–2 核实测**查不到**；官方 RTF 0.03 无硬件口径不可采信；18 号推断核心 RTF 0.10–0.25【C】 | 查不到（PyTorch 形态另计全家桶） | 18 号/01 路。原生 PyTorch 形态与 Serverless 相冲，同 community-1 |
| pyannote community-1 原生 PyTorch | 权重约 33MB，但 CPU torch 展开约 0.9GB（误装 CUDA 版约 3–5GB） | 官方无 CPU 数；第三方 M3 墙钟 0.52（平均占 3.43 核、含加载），折算 1–2 核约 **0.9–1.8**【C 折算】 | 第三方实测约 3.79GiB | 18 号/06 路。镜像 GB 级、冷启十秒级推断、须 4GB 档 |
| Sortformer v2 GGUF Q8 | 147MB（REPORT/09 路） | 官方仅 GPU 速度；1–2 核 CPU RTF **查不到**；与 Nemotron 同量级仅为推断【C，18 号】 | 查不到 | 无实测，且精度/人数已被支配，成本无优势可言 |
| MOSS 0.9B | BF16 1.82GB / 社区 Q8 GGUF 987MB | 8 线程 0.55–0.78、M1 多核 0.50（第三方）；1–2 核无实测，外推大概率 >1（2 核约 1.1–1.7【推算，14 号】） | Q8 第三方约 3.49GB（11 秒短片，长音频 KV 还涨） | 14 号 |
| dots.scribe-mini | BF16 4.70GB / Q8 GGUF 2.33GiB | 沙箱未跑（cat哥决定不跑，REPORT）；2.35B 生成式，1–2 核大概率慢于实时且文本税过半 | 查不到（沙箱 7.8GiB 下 BF16 大概率不可行） | REPORT/14 号 |

成本折算（18 号公式：每音频小时 = 核心 RTF × q，q=¥0.40–0.90/核·小时假设，
cat哥实际单价查不到，代入真实账单可复算）：

| 方案 | 核心 RTF 口径 | 每音频小时算力费 |
|---|---|---:|
| Nemotron-3 离线（17 号长音频实测折算） | 1 核 0.191 / 2 核 0.266 | **¥0.08–0.24**【本文算术】（18 号推断 ¥0.01–0.14 偏乐观，以实测为准） |
| sherpa（17 号长音频实测折算） | 1 线程 0.171 / 2 线程 0.324 | **¥0.07–0.29**【本文算术】（18 号第三方折算 ¥0.12–0.54 偏保守） |
| 3D 绿灯拼法 ONNX | 0.10–0.25【C 推断】 | ¥0.04–0.23（18 号） |
| community-1 原生 PyTorch | 1.8–3.6【B+C 折算】 | ¥0.93–1.85（18 号）——比买 pyannoteAI Precision-3 云（€0.096–0.112/音频小时≈¥0.80–0.93）还贵 |
| MOSS / dots | 1–2 核 RTF>1 外推 + GB 级内存档 | 不报价：形态先出局，成本讨论无意义 |

月量级（18 号）：1,000 音频小时/月 Nemotron 自建算力费百元量级。冷启真代价
不是计费（30 秒冷启约 ¥0.009/次）而是短 clip 等效 RTF 膨胀与超时风险——
短 clip 高频场景选原生二进制档（Nemotron/sherpa），PyTorch 档只配长音频
批处理或常驻（常驻即放弃 Serverless 弹性）。

---

## 4. Serverless 适配排名（1–2 核、无 GPU、中文、收费）

排名依据：纯分离形态 × 1–2 核实测/证据强度 × 内存平坦性 × 中文证据 ×
人数/重叠能力 × 署名摩擦。DER 官方数字不进排名（口径不可比，§2）。

| 名次 | 方案 | 适配判定 |
|---|---|---|
| **1 主选** | Nemotron-3 GGUF Q8 离线批处理 | 唯一同时满足真纯分离、8 人、中文训练覆盖、许可最省心、官方 CPU 路径、1–2 核实测实时富余（长音频 5.2–7.5x）、RSS 约 250MB 平坦。硬伤：8 人硬顶、默认阈值漏人须自有中文音频标定、中文官方数字同源偏乐观、无 embedding 出口、quota 线程行为未验证 |
| **2 兜底** | sherpa 组合（现生产栈） | 零新运行时、短片段最快、人数不限、embedding 出口现成、署名成本最低。硬伤：长音频 RSS 800MB+ 须分片/限长、聚类阈值脆（thr 0.5→0.7 DER 18.1%→33.9% fixture 口径）、自动定数弱、官方精度从未证明 |
| 3 零件参照 | 3D 绿灯拼法（带 seg 版） | 合法性闭环，但带 seg 即与 sherpa 同构、不带 seg 精度天花板低（w/o 锚点 23–33% 量级）；整管线 1–2 核 RTF/RSS 无实测。价值在可拆零件（FSMN-VAD/CAM++）与谱聚类定数策略参照，不独立上生产 |
| 4 标尺（不上生产） | pyannote community-1 原生形态 | 署名零摩擦、口径最诚实、VBx 机制优；但 torch 展开约 0.9GB、RSS 约 3.8GiB、1–2 核约实时量级、成本比买云还贵。生产形态须 ONNX 化+自研 VBx（未落地） |
| 5 备选（许可硬要求时） | Sortformer v2 | CC-BY 不可撤销是唯一卖点；中文近场 19.63% 基本不可用、4 人硬顶、CPU RTF 查不到。仅当法务只认不可撤销标准许可且 ≤4 人时考虑，代价中文差约 8pp（对 v2.1，同口径可比） |
| 出局 | Sortformer v2.1 / MOSS / dots | v2.1 可撤销协议+被 Nemotron 全面支配；MOSS/dots 文本税+1–2 核过不了实时门槛，观望 |

---

## 5. 推荐与触发条件

### 主选：Nemotron-3 离线批处理（先 spike 后上线）

接入必做（REPORT/17 号）：① onset/offset/pad 阈值用自有中文音频标定
（默认 callhome 阈值整段漏人，fixture 探索值 0.5 不可抄）；② 目标实例
cgroup quota 下复测 RTF/RSS 与线程超订；③ ≥1h 长音频 RSS/RTF 复测
（现有实测只到 10 分钟合成）；④ >4 人归属验证（fixture 4 人已并人）；
⑤ 钉运行时版本/权重哈希（官方件 SHA-256 见 17 号 §2），>8 人路由 sherpa 兜底。
页脚署名自愿放（文案见 attribution-04 §4），分发形态变更时补许可全文+NOTICE。

**降级触发（任一命中，主选降为备选、sherpa 升主线，承 18 号 §4.1 并按
17 号实测更新）**：
- spike 在目标实例 1–2 核离线墙钟 RTF >0.30，或长音频内存不平坦/超内存档；
- 自有中文集同协议对照 DER 差 sherpa/community-1 >3pp【C 阈值建议】；
- >8 人或长会议累计 >8 人成常态（8 槽硬顶无官方兜底）；
- 需要声纹 embedding 出口（跨录音身份关联/注册说话人）——Nemotron 只出匿名段表；
- 需要 <1 秒低延迟流式标签——流式档贵 6.5 倍、1 核长静音慢于实时，不承诺。

### 兜底：sherpa 组合不撤

定位「短片段 + >8 人 + embedding 需求 + 对照基线」。embedding 默认 CAM++
zh-en advanced；ERes2NetV2 中文 EER 更好但权重许可原卡未直达闭环
（attribution-05/06 两路均判 B 级/未闭环），商用默认档不用，补核原卡存档后
再议；<1s 短话轮所有 embedding 全崩，聚合窗须 ≥1.5–2s（REPORT）。
长音频须分片或限长防 RSS 800MB+；聚类阈值按场景标定并冻结。
注意官方全量预编译包内嵌 espeak-ng（GPL-3.0-or-later，B 级证据）：纯 SaaS
不分发不触发，分发客户端/镜像须单独处置（attribution-05）。

### 精度标尺：pyannote community-1 离线参照

collar=0 主报 + 0.25s 副报、重叠全计、miss/FA/confusion 分量同报（16 号
冻结协议）。权重预置、关遥测、断网冒烟；页脚短署名+许可页全量声明
（attribution-02 模板，含 PLDA 指定署名句与 MIT 版权行）。
**标尺升级为生产候选的触发**：ONNX 化两组件 + 自研 VBx 落地且同宿主核心
RTF 压到 <0.3，再与 Nemotron 同口径对测后定（18 号 §4.4）。
自建中文验收集按 16 号规格：筛选集约 3h、决策集约 8–10h、重叠事件
持续/短插话各 ≥100、双人标注裁决、标注者间 DER 公布——没有这套尺，
任何「中文更准」都无法证伪；有了它，官方数字全部降级为参考锚点。

### 其他改选触发

- **Sortformer v2**：仅法务硬要求不可撤销 CC 许可 + ≤4 人 + 接受中文弱时。
- **MOSS**：出现 4 核+ 或 GPU 旁路、或实测证明 2 核 RTF 可接受时复评
  （生成式里第一个复评对象，14 号）；dots 同理但体积/文本税更大，排 MOSS 后。
- **云 API**（pyannoteAI Precision-3，€0.096–0.112/音频小时）：仅当合规允许
  音频出网且月量 ≤约 1,000–3,000 小时（18 号分界）；收费网站若承诺数据不出境
  则此项自动失效。它不是署名问题，是数据出境问题。
- **许可变更**：OpenMDW/NVIDIA 条款变更或 NeMo-Speech.cpp 停更时法务复评；
  运行时有社区备胎，不构成停产（18 号 §4.4）。

---

## 6. 未核实项（查不到，不编）

1. 各候选在 cat哥真实中文流量上的 DER：无同口径数据，官方数字零对可直排
   （16 号）；须自建集（§5）后才有 pp 级名次。
2. Nemotron-3 在 cgroup quota 限速、≥1h 真实长音频、中文 >4 人场景的
   RTF/RSS/DER：17 号只测到 taskset 限亲和 + 10 分钟合成 + fixture 4 人。
3. Sortformer v2/v2.1 的 1–2 核 CPU RTF/RSS、训练与中文集同源关系：查不到。
4. 3D 绿灯拼法整管线 1–2 核 RTF/RSS 与独立 DER：查不到（官方 0.03 无口径）。
5. community-1 训练构成、DER 聚合方式（pooled vs 逐场平均）：模型卡未公布。
6. CAM++/ERes2NetV2 权重许可原卡原文、200k 说话人训练数据授权链：
   B 级转述、未闭环（attribution-05/06）；署名不消除数据链风险。
7. MOSS 官方 DER、逐语言 DER、1–2 核实测；dots 逐 split 中文 DER、训练构成、
   CPU/GGUF DER：查不到。
8. cat哥实际 Serverless 单核价 q 与月音频量：不在公开信息内，成本以 q 函数给出。

## 来源索引

- `commercial/REPORT.md`：18 路总报告（对照表、沙箱实测摘要、避雷清单、选型建议）
- `commercial/16-der-methodology.md`：DER 可比性矩阵、口径陷阱、自建集规格
- `commercial/17-sandbox-bench.md`：Nemotron/sherpa 沙箱实测（RTF/RSS/fixture DER）
- `commercial/18-cost-matrix.md`：单核价假设、成本公式、触发条件、法务风险表
- `commercial/14-generative-newcomers.md`：MOSS/dots 体积、RTF、DER 口径
- `commercial/attribution/01-license-taxonomy.md`：七种许可署名义务分类
- `commercial/attribution/02-pyannote.md` / `03-sortformer.md` /
  `04-nemotron3.md` / `05-sherpa.md` / `06-3dspeaker-funasr.md`：逐候选署名核查
