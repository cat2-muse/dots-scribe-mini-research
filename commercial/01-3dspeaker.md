# 01 阿里 3D-Speaker 管线全貌（商用纯说话人分离选型）

> 范围：只看纯说话人分离（diarization），不比 ASR。cat哥生产 Serverless 约 1–2 核、无 GPU、中文为主、商用硬门槛、内网不出网。sherpa pipeline 已排除在推荐外，本路只把它作组件重叠对照。
> 访问日期：2026-12-25。本路未跑模型、未下权重、未做 git。
> 证据分级：**【官方】**=官方仓库/模型卡/README/源码原文；**【论文】**=论文原文；**【第三方】**=第三方实测/镜像/转述（注明）；**【本地实测】**=本路无；**【推断】**=本路逻辑推导，未经实测。
> DER 纪律：每个 DER 都标数据集 / collar / 是否计重叠 / 是否给人数；口径不同不直接排名。查不到写查不到。

## 结论先行

1. **3D-Speaker 不是一套独立于 sherpa/pyannote 的新分离引擎，而是一条「FSMN-VAD + 固定窗 CAM++ embedding + 谱聚类」的经典管线，且其官方 DER 好看的那一列（w/ Overlap）靠的是外挂 pyannote/segmentation-3.0。**【官方源码】不开重叠检测时官方自报 DER 很差：Aishell-4 23.04%、Alimeeting 32.79%、AMI_SDM 35.76%（collar/重叠/给人数口径官方表未声明，见下）；开重叠后降到 10.30% / 19.73% / 21.76%。这组落差本身就是最重要的一条选型信息：**纯 3D-Speaker 本体（VAD+窗切+聚类）边界能力弱，精度主要由 pyannote 分割模型救回来**——而 segmentation-3.0 正是 sherpa 分离也在用的同一个模型。选它等于在 sherpa 已有组件之上换一套更重的 Python/PyTorch 编排 + 谱聚类，不等于换了一套更准的分离原理。
2. **官方 DER 表不可直接与 pyannote community-1 / DiariZen / dots.scribe-mini 排名。**【官方+推断】README 表不声明 collar、是否计重叠、split/channel、是否给人数（oracle）；仓库自带评分脚本 `compute_der.py` 调用 `DER(ref, sys)` 不传参，`DER.py` 默认 `collar=0, ignore_overlap=False`【官方源码】，若官方表确由该脚本默认参数生成，则是 collar=0、重叠全计的严格口径——但官方未明说表就是这么跑的，只能标「源码默认如此，表格口径未声明」。且表内对照列与对照项目自家官方卡对不上（DiariZen VoxConverse 表内 28.39% vs 其官方卡 collar=0 的 9.1%，见 15 路；pyannote 列 12.2/24.4/22.4 是旧 3.1 量级而非 community-1 的 11.7/20.3/19.9，见 14 路），说明对照列要么是自家重跑的未知协议、要么版本/子集不同，整表只能看量级、不能读名次。
3. **商用许可总体干净，但不是「一个 Apache 全包」。**【官方+第三方】3D-Speaker 代码 Apache-2.0（LICENSE 原文已读）；默认 embedding 权重 CAM++ zh_en advanced 与 FSMN-VAD 权重在 ModelScope 卡上声明 Apache License 2.0（官方页本路抓取超时，声明经第三方镜像/API 转述核到，等级降一档，见许可节）；开重叠必需的 pyannote/segmentation-3.0 是 MIT 但 HF gated（须接受条件+token 才能从官方渠道下载）。无 NC 雷，但 gated 下载与逐权重核对是真实工程摩擦；FSMN-VAD 还牵涉 FunASR 模型许可的适用边界未核清（见硬伤）。
4. **CPU 成本量级可行，但官方 RTF 0.03 不可采信为 1–2 核 Serverless 数字。**【官方宣称+推断】官方表只写「on the CPU device」RTF 0.03（w/ Overlap），无 CPU 型号、核数、线程、音频集、是否含模型加载。官方 ONNX runtime 文档给的 embedding 单模型 RTF 是 Xeon Platinum 8163 上 CAM++ 0.049（3s 音频、线程数未声明）【官方】；管线以 1.5s 窗/0.75s 步长提 embedding，单线程光 embedding 一项量级就约 0.07–0.10（本路算术推断），0.03 必然用了多核/batch=64 并行。1–2 核下真实 RTF 查不到可信数字，必须本地串行实测；且默认形态是 Python+PyTorch+modelscope+funasr+pyannote.audio 一整套，冷启动与镜像体积远重于 ONNX 单文件路线。
5. **对 cat哥的判定：不作为独立推荐项，只作为「谱聚类 + CAM++ 中文 embedding」这一组合的参照与可拆零件。**【推断】理由：①精度支柱（segmentation-3.0）与 sherpa 重叠，差异只剩 VAD 前置、固定窗 embedding、谱聚类定数三处，而官方无重叠列恰好证明这三处单独拿出来很弱；②中文会议官方数（Aishell-4 10.30%、Alimeeting 19.73%，w/ Overlap，口径未声明）没有显示出相对 pyannote community-1 严格口径（11.7% / 20.3%，collar=0、计重叠、不给人数【官方，14 路】）的决定性优势，且不可直比；③部署形态（PyTorch 全家桶 + gated token + 运行时联网下载权重）与 1–2 核 Serverless + 内网不出网最不匹配。若后续要借鉴，值得借的是谱聚类定数（eigengap+pval）在中文会议上是否比 sherpa 凝聚聚类阈值更稳——这是可单独验证的零件问题，不是整管线引进问题。

## 证据与数字

### 1. 模块构成（默认音频管线，官方源码核对）

入口有两条，模块与默认权重一致【官方】：配方 `egs/3dspeaker/speaker-diarization/run_audio.sh` 与一键脚本 `speakerlab/bin/infer_diarization.py`（`Diarization3Dspeaker` 类，可传 `speaker_num` 给人数、`include_overlap` 开重叠）。来源：https://github.com/modelscope/3D-Speaker （2026-12-25 访问，commit 065629c）；配方 README https://github.com/modelscope/3D-Speaker/tree/main/egs/3dspeaker/speaker-diarization ；推理源码 https://raw.githubusercontent.com/modelscope/3D-Speaker/main/speakerlab/bin/infer_diarization.py 。

| 模块 | 默认实现【官方源码】 | 权重/体积 | 说明 |
|---|---|---|---|
| VAD | FSMN-VAD，ModelScope pipeline 调用 | `iic/speech_fsmn_vad_zh-cn-16k-common-pytorch` revision v2.0.4；0.4M 参数【第三方转述 FunASR 表】，整仓约 4MB 量级【第三方镜像清单】，官方确切文件体积查不到 | 中文通用 VAD；输出语音段（ms）。无说话人信息，纯语音/静音 |
| 分割（segmentation） | **无独立神经分割**。VAD 段内固定窗切分：窗长 1.5s、步长 0.75s（50% 重叠窗） | 无权重 | 这是与 sherpa/pyannote 的根本差异：边界分辨率被 0.75s 步长与后续中点切分锁死，话轮切换点只能落在窗网格附近 |
| Embedding | CAM++（D-TDNN），80 维 fbank（均值归一化）→192 维 | `iic/speech_campplus_sv_zh_en_16k-common_advanced` v1.0.0，`campplus_cn_en_common.pt` 28,044,640 字节【第三方核验】；7.2M 参数【官方】；batch=64 提特征 | 中英双语、200k 说话人训练口径【官方 README 转述模型说明】。EER：VoxCeleb1-O 0.65%、CNCeleb 6.78%【官方】——注意这是声纹验证 EER，不是分离 DER |
| 聚类 | 谱聚类（CommonClustering, cluster_type=spectral，源自 SpeechBrain 实现【官方源码注释】）：余弦相似矩阵→pval=0.012 行剪枝→非归一化拉普拉斯→eigengap 定人数→k-means；后合并 mer_cos=0.8、min_cluster_size=4 | 无权重 | 人数范围 min 1 / max 15【官方 conf/diar.yaml 与 infer 内置配置】；可传 oracle 人数（`--speaker_num`），不传则自动定数。另有 umap_hdbscan 备选配置（注释状态，非默认） |
| 重叠检测（可选，默认关） | **pyannote/segmentation-3.0**（PyanNet powerset，10s 窗、步长 1s、batch=32），经 pyannote.audio `Model.from_pretrained` + `Inference(skip_aggregation=True)` 调用 | `pytorch_model.bin` 5,905,440 字节【第三方文件清单】；约 1.5M 参数【第三方】 | 用法有两处：①由帧级说话人数 count 导出 valid_field，与 FSMN-VAD 段取并集合并（merge_vad）——即重叠模型同时在修 VAD 边界；②聚类后 post_process 把帧级活动与聚类标签对齐（匈牙利匹配）生成可重叠的双人段。窗内≤3 人、帧内≤2 人同说的 powerset 上限与 sherpa/pyannote 完全相同 |
| 后处理 | 相邻同人段合并；不同人段重叠处取中点切分（配方 `cluster_and_postprocess.py` 的 make_rttms【官方源码】） | — | 不开重叠时输出必然是单标签时间线，重叠语音只能归给一个人 |

ERes2Net 的位置（易误读，逐项澄清）【官方+第三方】：
- 默认分离管线**不用** ERes2Net，用 CAM++ advanced。配方注释只写了一句可换 `damo/speech_eres2net_sv_zh-cn_16k-common`，但 diar.yaml 的模型结构写死 CAMPPlus，换 ERes2Net 需改模型类与配置，不是改个 model_id 就行。
- 那个可换的 ERes2Net 是 **Huge 档**：55.16M 参数【官方 ONNX runtime 文档】，sherpa 转换的 ONNX 文件 221MB【第三方文件清单 https://huggingface.co/csukuangfj/speaker-embedding-models/tree/main 】，192 维。不是 README EER 表里的 ERes2Net-base（6.61M，512 维，ONNX 约 39.6MB【第三方】）也不是 ERes2NetV2（17.8M，ONNX 71.4MB【第三方】）。三者同名不同物，选型时必须写全 model_id。
- EER 表【官方】：ERes2Net-base 0.84%/6.69%、CAM++ 0.65%/6.78%、ERes2NetV2 0.61%/6.14%、ERes2Net-large 0.52%/6.17%（VoxCeleb1-O/CNCeleb）。EER 好不等于聚类 DER 好，官方没有给「换 embedding 后 DER 变多少」的消融，查不到。

另有一个 ModelScope 打包管线 `iic/speech_campplus_speaker-diarization_common`（CAM++-cluster，卡面 license: Apache License 2.0、inferencespec cpu: 8【第三方镜像的官方卡原文】），与 GitHub 配方不是同一交付物：其镜像文件清单含视觉 ONNX（asd.onnx 约 63MB、face_recog_ir101.onnx 约 261MB，整包约 326–347MB【第三方】），是多模态包。纯音频选型不要整包拉取；本路 DER 数字均来自 GitHub 配方表，与该打包管线的对应关系官方未声明，查不到。

多模态（音视频）管线 DER 3.7% vs 纯音频 5.3%【官方配方 README】：自采视频集、口径全未声明，且 cat哥场景无视频，不进选型，仅记录存在。

### 2. 官方 DER 表逐项口径

官方配方 README 表（2024.12 更新配方时加入【官方】；根 README 只转载 w/ Overlap 一列）https://github.com/modelscope/3D-Speaker/tree/main/egs/3dspeaker/speaker-diarization （2026-12-25 访问）：

| 数据集 | DER w/o Overlap | DER w/ Overlap | pyannote.audio（表内） | DiariZen_WavLM（表内） | collar | 计重叠 | 给人数 |
|---|---|---|---|---|---|---|---|
| Aishell-4 | 23.04% | **10.30%** | 12.2% | 11.7% | 未声明 | 未声明 | 未声明 |
| Alimeeting | 32.79% | 19.73% | 24.4% | **17.6%** | 未声明 | 未声明 | 未声明 |
| AMI_SDM | 35.76% | 21.76% | 22.4% | **15.4%** | 未声明 | 未声明 | 未声明 |
| VoxConverse | 12.09% | 11.75% | **11.3%** | 28.39% | 未声明 | 未声明 | 未声明 |
| Meeting-CN_ZH-1（内部集） | **16.80%** | 18.91% | 22.37% | 32.66% | 未声明 | 未声明 | 未声明 |
| Meeting-CN_ZH-2（内部集） | **11.98%** | 12.78% | 17.86% | 18% | 未声明 | 未声明 | 未声明 |

口径核查【官方源码】：
- 评分脚本 `local/compute_der.py` 以 `DER(ref_rttm, sys_rttm)` 无参调用；`local/DER.py`（源自 dscore/md-eval-22.pl 封装）签名默认 `ignore_overlap=False, collar=0`。**若**官方表由该脚本默认参数生成，则口径为 collar=0、重叠全计。官方从未明说表格的生成方式、split（Aishell-4 是否 test 全集、Alimeeting 是 far/near 哪路通道、AMI_SDM 是否全 eval、VoxConverse 版本）、参考 RTTM 版本、是否给 oracle 人数（管线支持 `--speaker_num`，表是否用了查不到）。
- 因此本路标注：**collar/重叠/给人数三项均为「官方表未声明；源码默认 collar=0、计重叠」**。不得把 10.30% 与 mini 的 6.26%（collar 0.25s、final600、六 split 宏平均【官方，见 14/15 路】）或 DiariZen 官方卡数字直接排名。
- 对照列可信度问题【官方对照+推断】：表内 pyannote 列与 pyannote legacy 3.1 官方卡量级吻合（AISHELL-4 12.2、AliMeeting 24.5→表内 24.4、AMI-SDM 22.7→表内 22.4、VoxConverse 11.2→表内 11.3，14 路），即对照的是旧版而非现行 community-1（11.7/20.3/19.9/11.2，collar=0、计重叠、不给人数）。表内 DiariZen 列与其官方卡（collar=0：AISHELL-4 10.1、AliMeeting 10.8、VoxConverse 9.1，15 路）严重不一致，尤其 VoxConverse 28.39% vs 9.1%。结论：对照列协议/版本/子集未知，整表名次（加粗）不可采信，只能看 3D-Speaker 自家 w/o→w/ 的落差量级。
- w/o→w/ 落差解读【推断】：Aishell-4 −12.74pp、Alimeeting −13.06pp、AMI_SDM −14.00pp，而 VoxConverse 只 −0.34pp、两个内部中文集反而 +2.11pp/+0.80pp 变差。重叠语音占比解释不了 13pp 级落差（会议重叠时长占比通常远低于此）；更合理的解释是开重叠同时引入了 segmentation-3.0 的帧级边界信息（merge_vad 修 VAD + 帧级后处理），把固定窗管线的边界误差一并修掉——即落差主要买的是「神经分割」，不是「重叠双出」。内部集变差则提示其参考标注可能不标重叠或单标签约定不同（推断，未核实）。这也意味着：**不开重叠的 23–36% 才是这条管线本体的真实水平，10.30% 是「3D-Speaker 编排 + pyannote 分割」的合体水平**，引用时必须连这个前提一起引用。

中文会议表现小结：官方中文数只有 Aishell-4 10.30%、Alimeeting 19.73%（均 w/ Overlap、口径未声明）与两个不可复现的内部集。没有方言、电话、远场噪声、人数分桶、短音频的官方分项；官方自承限制【官方配方 README】：「音频太短（<30 秒）或说话人数太多时可能表现不好；最终精度高度依赖各模块，与测试场景对齐的预训练模型更重要。」

论文侧【论文】：3D-Speaker-Toolkit 论文（arXiv:2403.19971，ICASSP 2025）主打多模态，音频管线细节与上述配方一致（VAD/分割/embedding/聚类），未给与 README 表同口径的独立 DER 复核；论文数字不替代上表口径问题。来源：https://arxiv.org/html/2403.19971 （2026-12-25 访问）。

### 3. 许可原文（代码 + 逐权重）

- **代码**【官方原文】：仓库根 LICENSE 为标准 Apache License 2.0 全文，开头原文「Apache License / Version 2.0, January 2004 / http://www.apache.org/licenses/」；README License 节原文：「3D-Speaker is released under the Apache License 2.0.」来源：https://raw.githubusercontent.com/modelscope/3D-Speaker/main/LICENSE ；https://github.com/modelscope/3D-Speaker （2026-12-25 访问）。各源码文件头亦标注 Apache 2.0。仓库 Acknowledge 节声明含第三方组件改编（SpeechBrain、WeSpeaker、pyannote.audio 等【官方】），聚类实现注释标明源自 SpeechBrain——再分发时需保留相应声明（推断，法务以原文为准）。
- **CAM++ advanced 权重**（默认 embedding）：ModelScope 卡声明 Apache License 2.0。本路直开官方模型页 https://www.modelscope.cn/models/iic/speech_campplus_sv_zh_en_16k-common_advanced 抓取超时未果；声明经第三方核验转述：上游权重文件 `campplus_cn_en_common.pt`（28,044,640 字节）、「Weight license declaration: Apache License 2.0 (ModelScope API Data.License == "Apache License 2.0", verified 2026-12-21)」【第三方 https://huggingface.co/En3a/meeting-copilot-diar-campplus ，2026-12-25 访问】。等级：第三方转述官方 API，非本路直读官方卡，上线前须直读复核。
- **FSMN-VAD 权重**：镜像的官方卡 README 字段原文「license : Apache License 2.0」「model_revision : v2.0.4」【第三方镜像 https://developer.sourcefind.cn/codes/shihm/speech_fsmn_vad_zh-cn-16k-common-pytorch_transformers/-/commit/71a549538827d31c9e35dd2a300f59d60463677e ，2026-12-25 访问】；另有第三方许可清单记为 Apache-2.0（ModelScope model card）【第三方 https://github.com/kwp-lab/nota-asr-server/blob/HEAD/MODEL_LICENSES.md 】。但也有第三方文档把该权重归到「FunASR MODEL_LICENSE」名下【第三方】；FunASR 模型开源协议 v1.1 原文要点为免费使用/复制/修改/分享、须署名并保留模型名、协议可修订【第三方转引原文 https://github.com/FlashML-org/FreeVideo/blob/main/freevideo_engine/licenses/FunASR-MODEL_LICENSE-v1.1.txt 】。该协议是否覆盖 FSMN-VAD 这一具体权重、与卡面 Apache 声明何者为准，本路查不到官方裁决，列未核实——商用前必须二选一核清，不能默认按 Apache 处理。
- **pyannote/segmentation-3.0 权重**（开重叠必需）：MIT。官方卡字段「license: mit」且 gated 提示原文大意「Though this model uses MIT license and will always remain open-source, we will occasionally email you about premium models…」须接受 user conditions【第三方镜像的官方卡原文 https://aiseedbank.org/models/pyannote_segmentation-3.0/ ，2026-12-25 访问】；LICENSE 为 MIT、Copyright (c) 2023 CNRS【第三方转述】。商用可、须保留版权与许可声明；但官方下载渠道 gated，内网部署须预先在有网环境接受条件下载并固化权重，或改用 sherpa 分发的 ONNX 导出（同一权重、MIT，14 路）——后者已超出 3D-Speaker 官方管线形态。
- **ERes2Net 系列权重**（非默认，仅备选）：`speech_eres2net_sv_zh-cn_16k-common` 卡面授权 Apache License 2.0【第三方转述 https://www.proginn.com/w/1544208 】；ERes2NetV2 同为 Apache 口径转述。等级同 CAM++，须直读官方卡复核。注意部分镜像站把同名模型标为 license: other，那是镜像站字段、非上游声明，不采信也不引用为上游许可。
- **打包管线** `speech_campplus_speaker-diarization_common`：卡面「license: Apache License 2.0」【第三方镜像的官方卡原文 https://huggingface.co/even-even-reveal/speech_campplus_speaker-diarization_common 】，但包内含视觉模型（人脸/ASD），其逐文件许可未核；纯音频不用此包则不涉及。

### 4. 与 sherpa 组件重叠程度

| 组件 | 3D-Speaker 默认 | sherpa 分离（14 路） | 是否同一模型 |
|---|---|---|---|
| 神经分割 | 无（VAD+固定窗）；开重叠才外挂 segmentation-3.0 | segmentation-3.0 ONNX 为主干 | **同一权重**（pyannote/segmentation-3.0），用法不同：sherpa 用它定段+局部说话人，3D 只用它修 VAD 与补重叠 |
| Embedding | CAM++ zh_en advanced（.pt，28.0MB） | 同一 CAM++ advanced 的 ONNX 导出（28.3MB）为可选之一，另有 ERes2Net base/V2 等 | **同一 checkpoint**（sherpa 文件源自该 ModelScope 权重转换【第三方】） |
| VAD | FSMN-VAD（中文）前置 | 无 FSMN-VAD，分割模型兼任 | 不同；3D 多一个中文 VAD，sherpa 多一层 powerset 段结构 |
| 聚类 | 谱聚类 eigengap 定数（1–15 人），可给 oracle | 凝聚聚类，阈值定数或给 num_clusters | 不同算法；这是两条管线真正的方法差异 |
| 运行时 | Python+PyTorch+modelscope/funasr/pyannote.audio | ONNX Runtime（C++/多语言绑定） | 完全不同部署形态 |

一句话：**神经组件重叠度约八成（分割+embedding 都是同一批权重），差异在编排与聚类**【推断】。因此「3D-Speaker 比 sherpa 准」这类说法若成立，功劳只能记在谱聚类/中文 VAD/固定窗 embedding 的组合上，而官方 w/o Overlap 列恰好显示该组合单独并不强；反过来 sherpa 无官方 DER（14 路），两边谁准至今没有同口径公开证据。

### 5. CPU RTF 宣称来源等级

- 【官方宣称，无方法】配方 README 表：「The comparison of computational efficiency for audio-only diarization on the CPU device. RTF(w/ Overlap-detection) 0.03 / pyannote.audio 0.19 / DiariZen_WavLM 0.3」。无 CPU 型号/核数/线程/音频集/时长/是否含加载与下载。等级：官方自报、不可复现、不可迁移到 1–2 核。
- 【官方，单模型】runtime/onnxruntime README：Intel Xeon Platinum 8163、3s 测试音频、含 fbank+embedding 提取：CAM++ RTF 0.049、ERes2Net-Base 0.076、ERes2NetV2 0.142、ERes2Net-Large 0.191、ERes2Net-Huge 0.420；线程数未声明。来源：https://raw.githubusercontent.com/modelscope/3D-Speaker/main/runtime/onnxruntime/README.md （2026-12-25 访问）。这是 embedding 一件的成本，不是整管线。
- 【推断算术】管线每 0.75s 音频提一次 1.5s 窗 embedding：若单窗成本按 0.049×窗长量级估，embedding 项 RTF 约 0.07–0.10（单线程、8163 级单核）；再加 FSMN-VAD、segmentation-3.0（10s 窗/1s 步长、batch=32）、谱聚类（相似矩阵与特征分解随段数平方增长，长音频不可忽略）。官方 0.03 只可能来自多核并行（batch=64、torch 多线程、配方默认 nj=4/gpus 4 卡的实验脚本形态）。1–2 核 Serverless 的整管线 RTF：**查不到可信数字**，量级推断为 0.1–0.3（推断，未实测），冷启动另计。
- 【第三方】博客横评转引官方 0.03 vs 0.19 得出「CPU 实时率差 6 倍」【第三方 https://xuqi2024.github.io/2026/11/05/2026-11-05-audio-25-speaker-diarization-three-ways/ ，其自述数字全来自各项目 README】——是转述不是实测，不采信为独立证据。sherpa 侧第三方 CPU 实测 RTF 约 0.08–0.16（4 vCPU、合成音频，14 路）与 3D 的 0.03 口径完全不同，不可并排。

### 6. 部署依赖与内网可行性

【官方源码+requirements 原文】
- 根 requirements：torch>=1.10.1、torchaudio、numpy>=1.20,<1.24、scikit-learn==1.0.2、scipy、soundfile、kaldiio、pandas 等；配方 requirements 另加：numba==0.56.2、numpy==1.23.5、fastcluster、datasets、umap-learn、modelscope、funasr、transformers、hdbscan、opencv-python、onnxruntime-gpu、pyannote.audio 等。README 快速开始用 Python 3.8 conda 环境。老版本锁定（numpy<1.24、sklearn 1.0.2、numba 0.56.2）在现代 Python/Serverless 镜像上是实打实的兼容负担【推断】。
- `infer_diarization.py` 顶层无条件 `from pyannote.audio import Inference, Model` 与 modelscope pipeline 导入——**不开重叠也要装 pyannote.audio 全套**【官方源码】。聚类模块顶层强制 import umap/hdbscan/fastcluster，缺一即报错【官方源码】。
- 权重获取默认联网：embedding 与 VAD 经 `download_model_from_modelscope`→`snapshot_download` 拉取；给了 `model_cache_dir` 且本地已有 configuration.json 时才跳过下载【官方源码 speakerlab/utils/utils.py】。VAD pipeline 构造带 `disable_update=True`。开重叠时 segmentation-3.0 经 HF 以 token 拉取（gated）。内网可行路径【推断】：有网环境预下载三份权重（CAM++ .pt + FSMN-VAD 整仓 + segmentation-3.0）固化进镜像、预置 cache_dir 结构、断网验证 snapshot_download 不再触网、HF 侧改本地路径加载（需改源码，官方入口只接受 token 在线拉取）。做得到，但每一步都是对官方默认形态的改造，Serverless 冷启动还要背 PyTorch+funasr+pyannote 的 import 与模型加载——与 1–2 核小规格的匹配度明显差于 ONNX 单文件路线。
- ONNX 出口【官方】：仓库有 embedding 导出脚本与 C++ ONNX Runtime 示例（只含 fbank+embedding 提取，非整条分离管线；VAD/分割/聚类不在内）。想走轻量部署等于自己重拼管线，那时与 sherpa 路线的区别只剩聚类算法选择。

## 硬伤

1. **精度支柱外包且默认关闭。** 默认（不开重叠）官方 DER 23–36% 量级（中文会议 23.04%/32.79%，口径未声明）；好看的数字全在 w/ Overlap 列，而该列依赖 gated 的 pyannote 权重 + HF token。选型若按 10.30% 决策，实际买的是合体系统，许可、下载、内网固化都要按合体算。
2. **官方表口径黑箱 + 对照列失真。** collar/重叠/给人数/split/channel 全未声明；对照 pyannote 是旧版、DiariZen 列与其官方卡差到三倍。cat哥质疑「精度宣称被夸大」的检查法在这里完全适用：这张表经不起逐项口径核对，只能当量级参考。
3. **固定窗边界天花板。** 1.5s 窗/0.75s 步长 + 中点切分，短话轮（<1s 插话）embedding 被邻居污染、边界误差系统性存在；不开重叠时无帧级信息可修。官方自承 <30s 音频与人数多时表现差。
4. **部署形态与目标环境错配。** Python 3.8 时代依赖锁定、PyTorch 全家桶、顶层强制 import pyannote/umap/hdbscan、默认联网下载权重、gated token——与 1–2 核 Serverless + 内网不出网逐项相冲。改造可行但改造量等于自研编排层。
5. **RTF 宣称无方法。** 0.03 无硬件/核数/音频信息，且与官方自家单模型 RTF 推算的单线程量级矛盾（多核口径未声明）。按 0.03 做 Serverless 成本估算必翻车。
6. **许可逐件核对未闭环。** CAM++/ERes2Net 权重 Apache 声明本路只核到第三方转述（官方页抓取超时）；FSMN-VAD 存在 Apache 卡面声明与 FunASR 模型协议两种说法并存；segmentation-3.0 MIT 但 gated。三件都要在上线前直读原文定版。
7. **人数与长音频无官方保证。** 谱聚类上限 15 人、自动定数准确率无官方分项；长会议（小时级）相似矩阵/特征分解的内存与耗时、label 稳定性均无官方数据，查不到。

## 未核实项

1. 官方 DER 表的真实口径：collar、是否计重叠、是否给 oracle 人数、各数据集 split/channel/参考版本、对照列（pyannote/DiariZen）的版本与协议——官方未声明，本路仅核到评分脚本默认 collar=0、计重叠。
2. CAM++ advanced、ERes2Net 各档、FSMN-VAD 权重的 ModelScope 官方卡许可原文直读（官方页抓取超时，本路为第三方转述/镜像等级）；FSMN-VAD 适用 Apache 还是 FunASR 模型协议 v1.1 的官方裁决。
3. 1–2 核 CPU（Serverless 规格）整管线 RTF、内存、冷启动：无官方/第三方可信数字，未本地实测（本路禁跑模型）。
4. 换 embedding（ERes2Net-Huge/V2/base）对 DER 的影响、谱聚类自动定数准确率、人数分桶与长音频表现、方言/电话/噪声场景 DER：官方均未公布，查不到。
5. 打包管线 `speech_campplus_speaker-diarization_common` 与 GitHub 配方 DER 的对应关系、包内视觉模型逐文件许可：未核（纯音频路线不依赖它）。
6. 内网断网改造（预置 cache、segmentation 本地加载、snapshot_download 触网行为）在当前 modelscope/funasr/pyannote 版本下的实际表现：源码层面可行性已核，未实测。
7. Meeting-CN_ZH-1/2 内部集的构成、标注约定（是否标重叠）与可复现性：官方未公开，开重叠反而变差的原因未核实。
