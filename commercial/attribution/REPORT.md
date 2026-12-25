# 署名即可商用的说话人分离模型（12 路深度研究）

> cat哥原话：「既然你愿意，在网站底部或者固定页面区域写上署名。
> 我可以的哪些说话人日志，你推荐一下，你要深度研究，开始subagent
> 多个。后回复我」场景：自有收费网站、Serverless 约 1–2 核 CPU
> 无 GPU、中文为主、愿意页脚/固定页面署名。方法：12 路 leaf
> subagent 分 2 批并行（本目录 01–12），纯桌面核查不跑模型；
> 复用 commercial/01–18 既有深研与实测。许可逐个核原文（URL+日期
> 在各分区），代码与权重许可分开，DER 标 collar/数据集。
> 日期 2026-12-25。非法律意见，上线前建议法务过目。

## 先说清一个反直觉结论

**纯 SaaS（不分发二进制/权重、只卖说话人时间轴）时，七种入围
许可（CC BY / BY-SA / Apache-2.0 / MIT / BSD / OpenMDW-1.1 /
NVIDIA Open Model）的署名义务按原文直读都不被触发**——Apache/
MIT/BSD/OpenMDW/NVIDIA 以「分发」为触发点，CC 系以「Share
模型本体」为触发点（01 路）。也就是说页脚署名是自愿保险，不是
合法性来源；合法性来自许可本身允许商用。署名预算真正解锁的
只有 CC-BY 系（pyannote community-1、Sortformer v2、WeSpeaker
VoxCeleb 线），其余入围者本来就能商用。

一旦分发（私有化交付、镜像、App 内嵌权重、公开仓放权重）：
只有 CC BY/BY-SA 能靠固定许可页完整条目+链接合规；Apache/
MIT/BSD/OpenMDW/NVIDIA 必须随包附许可/NOTICE 文件，页脚只能
补充（01、10 路）。三层分工互不替代：页脚是入口、固定许可页
是完整条目载体、分发包内 `LICENSES/`+`NOTICE` 满足分发义务。

## 可署名商用清单排名

| 排名 | 方案 | 许可（权重） | 署名义务要点 | 体积 | 中文 DER 口径 | CPU 成本 | 人数 | 硬伤 |
|---|---|---|---|---|---|---|---|---|
| 1 主选 | Nemotron-3-Diarization 官方 GGUF Q8 | OpenMDW-1.1 | SaaS 连署名都不欠；分发时随包许可全文+来源通知 | 107MB | AliMeeting 近6.40/远10.47（collar0、强制对齐参考、训练同源偏乐观） | 长音频实测 RTF 1核0.191/2核0.133、RSS 252MB | 8 硬顶 | 默认阈值漏人须中文标定 |
| 2 兜底 | sherpa 分离组合（seg-3.0 ONNX + CAM++ 中文） | MIT + Apache-2.0（卡面） | 无强制署名件，页脚属超额履行 | ≈34MB | 官方 DER 查不到；合成 fixture @0.25 10.4% 不可外推 | 长音频 RTF 0.171/0.162、RSS 793–813MB | 无硬顶但定数脆 | 长音频内存、阈值敏感；选错同货架件踩 NC |
| 3 零件参照 | 3D-Speaker 绿灯拼法（FSMN-VAD+CAM++ zh_en+谱聚类） | Apache-2.0（卡面） | 页脚+包内 LICENSE/NOTICE；FunASR v1.1 署名义务不触发（卡未链接） | 零件 35MB+运行时 | 合体 10.30/19.73 口径未声明；无重叠件 23.04/32.79 | 整管线实测查不到 | 1–15 | ERes2NetV2 未闭环不进默认；与 sherpa 重叠八成 |
| 4 精度标尺 | pyannote community-1 | **CC-BY-4.0（真·署名即可）** | 页脚短署名+许可页全量声明（§3(a)(2) 合理方式）；分发须包内 NOTICE | 33MB+torch≈0.9GB | AISHELL-4 11.7/AliMeeting 20.3/RAMC 20.8（无 collar 全自动） | 1–2 核 RTF 推断 0.9–1.8、RSS≈3.8GiB | 不限 | 死于运行时不死于许可；gated 留资 |
| 5 备选 | Sortformer v2 | **CC-BY-4.0 不可撤销** | 同 CC BY 五要素；量化版标改动 | GGUF 147MB | AliMeeting 近19.63/远21.09（collar0、强制对齐） | 官方 CPU 数查不到 | 4 硬顶 | 中文弱+4 人顶；已被 Nemotron-3 定位替代 |
| 出局 | Sortformer v2.1 | NVIDIA Open Model（可撤销/单方更新） | 再分发须协议副本+固定 Notice 句，页脚不能替代 | GGUF 139MB | AliMeeting 近11.73/远13.55 | 同上 | 4 硬顶 | 许可尾巴重，署名治不了 |
| 出局 | MOSS-Transcribe-Diarize / dots.scribe-mini | Apache-2.0 | SaaS 不触发；分发随包 LICENSE | Q8 987MB / 2.33GiB | MOSS 官方 DER 查不到；dots 6.26%@0.25 final600 | 文本税 55–75%；CPU RTF≈2.12（dots 第三方） | 软上限 | 无纯分离模式，署名不解决文本税 |
| 零件 | WeSpeaker VoxCeleb 线 / SpeechBrain ECAPA | CC-BY-4.0 / Apache-2.0（卡面） | WeSpeaker 必须写 CC BY（下游常误标 Apache） | 26.5MB 级 | 中文 DER 均查不到；EER 仅 VoxCeleb 口径 | ONNX 现成 | 聚类定 | 无中文权重；VoxCeleb 数据层残余风险 |
| 新秀 | Senko（MIT 代码，3D 管线优化）/ speakrs·FinDIT（community-1 ONNX 等价） | 继承上游 | 继承 CAM++ Apache+seg MIT / CC BY | wheel≈81MB / ≈32MB | Senko AISHELL-4 13.3 口径未声明；中文 DER 查不到 | ONNX | 聚类定 | Senko 不输出重叠段；无新权重家族改写排名（09 路） |

DER 纪律：上表口径零对可直接相减（collar/参考版本/训练同源
各异），排名依据是许可+部署+成本+同口径可比项，不是 DER
小数（11、16 路）。成本折算（单核价假设）：Nemotron 约
¥0.08–0.24/音频小时、sherpa ¥0.07–0.29（11 路按实测 RTF
重算，修正 18 路推断偏乐观）。

## 每家页脚署名文案模板（中英）

通用形态：页脚一行短版 + 链接到固定「开源许可」页长版条目
（五要素：作品/作者/来源链接/许可链接/改动注明+不背书）。
完整长版模板见 10 路，各家专用版见 02–08 路。

- **Nemotron-3（自愿）**：中文「说话人分离使用 NVIDIA
  Nemotron-3-Diarization（OpenMDW-1.1 许可），详见开源许可页。」
  EN: "Speaker diarization uses NVIDIA Nemotron-3-Diarization
  under the OpenMDW-1.1 license. See Open Source Licenses."
  红线：不用 NVIDIA logo、不暗示背书、不写「经授权」。
- **sherpa 组合（超额履行）**：中文「说话人分离基于
  sherpa-onnx（Apache-2.0）、pyannote segmentation-3.0（MIT，
  © 2023 CNRS）与 3D-Speaker CAM++（Apache-2.0）。」
  EN: "Diarization powered by sherpa-onnx (Apache-2.0),
  pyannote segmentation-3.0 (MIT, © 2023 CNRS) and 3D-Speaker
  CAM++ (Apache-2.0)."
- **pyannote community-1（CC BY 义务）**：中文「说话人分离
  使用 pyannote speaker-diarization-community-1（pyannoteAI，
  CC BY 4.0），未作修改（或：已转换为 ONNX 格式），详见开源
  许可页。」EN: "Speaker diarization uses pyannote
  speaker-diarization-community-1 by pyannoteAI, licensed
  under CC BY 4.0; unmodified (or: converted to ONNX). See
  Open Source Licenses."
- **Sortformer v2（CC BY 义务）**：中文「说话人分离使用
  NVIDIA Streaming Sortformer 4spk v2（CC BY 4.0），详见开源
  许可页。」EN: "Speaker diarization uses NVIDIA Streaming
  Sortformer 4spk v2, licensed under CC BY 4.0. See Open
  Source Licenses." 量化版须加「已量化」改动注明。
- **3D-Speaker 绿灯拼法**：中文「说话人分离组件来自阿里
  3D-Speaker / FunASR（Apache-2.0 / MIT），详见开源许可页。」
  EN: "Diarization components from Alibaba 3D-Speaker /
  FunASR (Apache-2.0 / MIT). See Open Source Licenses."
  捆 FunASR ASR 时另加 v1.1 出处句（06 路，勿提前写）。
- **MOSS / dots（若进旁路）**：模板见 07 路 §3。
- **WeSpeaker VoxCeleb 线**：必须写 CC BY 4.0，不得写
  Apache（08 路）。

## 明确排除清单（署名也救不了，12 路）

- **NC 明文禁商用**：DiariZen 权重（含 v2/MLC，BUT 团队无权
  替训练集放行，不谈）、Sortformer v1、WeSpeaker CNCeleb/
  VoxBlink2 中文线、sherpa 同货架 reverb-diarization-v1
  （Rev 非商用许可，值得谈 licensing@rev.com）。
- **无授权/许可不明**：LS-EEND（可发索权邮件并行）、EEND
  其余（无权重）、NeMo MSDD（同厂免费替代存在，不谈）。
- **专有付费**：Picovoice Falcon（值得谈 Enterprise，先问
  离线许可+配额超额；公开价为第三方转述未核实）。
- **copyleft 源码义务**：simple_diarizer GPL-3.0、LinTO
  AGPL-3.0——署名满足不了源码开放义务，独立重写更便宜。
- **技术出局非许可**：SpeechBrain 整套实为 Apache-2.0，署名
  能救许可、救不了 oracle 口径与中文空白（归类纠正）。
- **转换洗白陷阱**：DiariZen/Reverb/Sortformer v1/LS-EEND 的
  任何宽松标记者、搬运站 `license: other` 件——转换不洗许可，
  转换者无权改许可（09 路附 HF 误标审计证据）。

## 最终推荐（cat哥网站）

1. **主选 Nemotron-3 离线批处理**：署名意愿不改变主选——它
   本来就连署名都不欠，页脚自愿写一行作保险。spike 必做：
   中文阈值标定、cgroup quota 复测、>8 人兜底路由、权重哈希
   与许可快照存档。降级触发：RTF>0.30、自有集 DER 差 >3pp、
   >8 人常态、需 embedding 出口、需流式。
2. **兜底 sherpa 组合**：短片段/>8 人/对照；选件红线避开
   reverb 与 WeSpeaker 中文件；CAM++ 原卡上线前直读存档。
3. **精度标尺 pyannote community-1**：CC BY 署名线，页脚+
   许可页即合规；只作参照不上生产（运行时太重），ONNX 化+
   自研 VBx 核心 RTF<0.3 时再评估升级。
4. Sortformer v2 仅在「许可必须 CC 且不可撤销」的硬要求下
   作备选，接受中文与 4 人代价；v2.1/MOSS/dots 出局维持。

一句话：**你愿意署名，解锁的是 pyannote 和 Sortformer v2
这两条 CC-BY 线；但主线本来就不用署名——Nemotron-3 + sherpa
兜底，页脚写一行、许可页做全、分发包带文件，三层齐了最稳。**

分区报告：01 许可分类学 / 02 pyannote / 03 Sortformer /
04 Nemotron-3 / 05 sherpa / 06 3D-Speaker·FunASR /
07 Apache 生成式 / 08 WeSpeaker·SpeechBrain / 09 新秀扫漏 /
10 署名页实务 / 11 精度成本 / 12 排除与谈判。
