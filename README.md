# dots.scribe-mini 纯说话人分离独立研究

研究对象：`studio-dots-ai/dots.scribe` 的 **dots.scribe-mini**
（HF: `dots-studio/dots.scribe-mini`），约 2.35B 参数、BF16 4.70GB、
Apache-2.0。触发来源：B 站视频 BV1uzS4zNEak（2026-12-24）宣称轻量
多说话人、普通电脑离线、40 分钟一次转带时间戳逐字稿、抢话都能听清。

**范围（cat哥原话：「我只想测他的纯说话人，其他 ASR 我没兴趣」）**：
只研究 speaker diarization，ASR 转写准确率与语言转写质量不测。

## 要回答的问题（纯说话人七问）

1. 能不能当纯说话人分离器用？speaker/start/end 能否独立提取？有没有
   只出说话人不生成文本的模式？文本生成占总延迟多少（浪费多大）？
2. 说话人指标官方口径：DER@0.25s、重叠召回 SOR、人数准确率、label
   漂移、边界误差；mini vs 30B；collar/final600 对 DER 的影响。
3. 本沙箱（EPYC Zen5、约 1.5 核持续上限、7.8GiB）纯说话人 RTF：
   GGUF 档位/线程/内存/RTF/实时倍数，串行公平测，多人音频为主。
4. 独立小测说话人质量：自构造带 gold 的双人/多人/重叠音频算 DER、
   人数、重叠双出、边界偏差；文本不计分。
5. 与纯说话人方案对比：sherpa-onnx 分离、pyannote、SortFormer 等，
   只比 diarization（DER/重叠/人数/体积/RTF/许可）。
6. 语言窄问题：中英混合、多人各说一种语言时 label 是否还稳。
7. 适配判定：作为纯说话人模块值不值得接进现有 SenseVoice/sherpa 管线。

## 结论表（详见 REPORT.md）

| 问题 | 结论 |
|---|---|
| 纯说话人模式 | 无。SA-ASR 一体生成，必须连文本生成后丢弃；文本约占 55%–75% GPU 时间 |
| 官方 DER | 六 split 6.26%、NOTSOFAR-1 6.26%（@0.25s collar、GPU BF16 口径，GGUF 未测） |
| 重叠 | SOR@0.6s 81.42%/93.02%，ovF1 77.10%/87.20%；<0.6s 短抢话无证据 |
| 人数/label | mini 无人数宣称，8+ 未测；长会议 label 漂移官方自认，推荐 20 分钟段 |
| 沙箱 RTF | 未测：speech.cpp 分支构建被执行风险检查拦停，待批准；权重/fixture/runner 已就绪 |
| 本地 DER 小测 | 评分脚本与 gold 就绪，分数待实测批准后跑 |
| 竞品定位 | 默认补位 sherpa 分离（34–46MB）；mini 观望，只作离线对照/重叠旁路 |
| 许可 | 代码+权重 Apache-2.0，可商用；训练数据许可未披露 |

## 证据分级（硬规矩）

- 官方宣称、论文数字、第三方转述、本地实测严格分开标注，不混写。
- 本机推理绝不并发跑模型：串行、丢首轮、取中位，报 RTF / 实时倍数，
  并记录宿主 CPU、线程数、量化档、音频时长。
- 测不了的直说测不了，不编数字。

## 目录

- `REPORT.md` — dots.scribe-mini 纯说话人最终汇报稿（七问 + B站真伪 + 判定）
- `commercial/REPORT.md` — 商用纯说话人分离选型深度研究（18 路，sherpa 之外：
  Nemotron-3 首选、沙箱实测、避雷清单），分区报告在 `commercial/01–18`
- `research/` — 20 路并行深挖分区报告（01–20，全部说话人导向）
- `bench/` — DER 评分、合成 gold、fixture、RTF runner 脚本
- `results/` — gold 段表与实测原始结果（不含权重与大音频）
- `tools/` — 推送等工具脚本

权重、GGUF、数据集音频一律不入仓（见 .gitignore）。
