# Voxt 本地听写 · Intel CPU 视频版

在 Windows 11 上对着麦克风说话，让 Voxt 把文字送到光标处。**Qwen3-ASR 0.6B** 在本机识别，默认用 CPU，也能让 Intel NPU 分担解码，独立显卡可以继续跑其他任务。

**[下载完整源码 ZIP](https://github.com/xiaotianfotos/voxt-intel-cpu/archive/refs/heads/intel-cpu.zip)**　·　[示例目录](examples/voxt-intel-cpu/)　·　[构建、配置和排错](examples/voxt-intel-cpu/README.md)　·　[看实现](examples/voxt-intel-cpu/src/bridge.py)

**只提供源码。** 这是视频配套的非官方示例，按视频制作时的版本提供，欢迎自己 fork 修改。没有预编译包，不承诺维护或适配后续版本。

## 从源码开始

下载上方源码 ZIP 并完整解压到短路径，或用 Git 获取 `intel-cpu` 分支。进入仓库里的 `examples\voxt-intel-cpu`，所有入口都在这个文件夹。

```powershell
git clone --depth 1 --branch intel-cpu https://github.com/xiaotianfotos/voxt-intel-cpu.git
cd voxt-intel-cpu\examples\voxt-intel-cpu
```

- **已经装好 Voxt**　直接选下面的听写入口。Python 服务会从源码运行，首次自动建立独立运行环境。
- **要自己编译 Voxt**　先在 Windows 11 x64 安装 [Go 1.27.5](https://go.dev/dl/) 并重新打开终端。双击 **Build-Voxt.cmd**，完成后打开仓库中的 `Voxt\build\video\windows-amd64\Voxt.exe`，保留旁边的助手、DLL 和资源。然后选择下面的听写入口。此步骤只在本机创建构建产物，不上传文件，不编译 CUDA 运行时。

## 选一个入口

| 想怎么用 | 双击哪个文件 | 启动后看哪一行 |
| --- | --- | --- |
| 日常输入，优先低延迟 | **Start.cmd** | `Mode: CPU` |
| 让 CPU 腾出更多时间，实验功能 | **Start-NPU.cmd** | `Mode: NPU` |

**切换时先在旧窗口按 Ctrl+C，再打开另一个入口。** 地址和密钥通用，Voxt 只配置一次。NPU 模式由 CPU 处理声音，Intel NPU 解码。首次选择会额外生成模型副本和编译缓存，建议多留 2 GiB。设备或驱动不支持时会报错，请手动换回 CPU。

## 第一次使用

1. 打开 Voxt，再回到 `examples\voxt-intel-cpu` 目录。
2. 双击 **Start.cmd**。首次联网下载工具、独立 Python 环境和约 974 MB 的模型。等到出现 **Ready**，保持窗口开启。
3. 停止录屏和屏幕共享，再打开 **Config.cmd**。在 Voxt 的语音识别模型中配置远程服务，按下表填写。测试连接、保存并选为听写模型。
4. 先关闭云端润色和翻译。在记事本里点一下，使用 Voxt 设置中显示的听写快捷键，说一句话试试。下次使用只要打开 Voxt，任选上表一个入口。

| Voxt 设置项 | 填写内容 |
| --- | --- |
| 服务 | Aliyun Bailian ASR（阿里云百炼） |
| 模型 | `qwen3-asr-flash-realtime` |
| 地址 | `ws://127.0.0.1:16783/api-ws/v1/realtime` |
| API Key | `Config.cmd` 显示的本机密钥 |

> **一定填完整本机地址。** 留空会使用服务商的云端地址。上表的服务名和模型名用来选择消息格式，实际运行的是本地 0.6B 模型。不要填云端密钥。已有百炼设置请先保留原值。

## 这份 fork 改了什么

示例位于 [`examples/voxt-intel-cpu`](examples/voxt-intel-cpu/)。Voxt 沿用原有的录音、快捷键和输入功能。本机服务接收音频，利用 OpenVINO GenAI 识别，再将预览与定稿传回 Voxt。没有修改 `Voxt/` 下的客户端源码、Go 依赖或上游 Python 环境。

在 Intel Core Ultra 7 270K Plus 上，CPU 模式使用原版 Voxt 的 Go 代码按原速回放 5 段普通话录音，共 43.48 秒。首次出现文字的中位数为 **1.125 秒**，停说到客户端收到定稿的中位数为 **211 毫秒**。同组录音切换到 NPU 解码后，停说到定稿的中位数为 **368 毫秒**。这个计时不含麦克风、快捷键和写入编辑器。真实桌面输入效果请在自己的机器上确认。

通信验证使用 [SGLang-Omni 的 Voxt Windows 版本 7dd81f3](https://github.com/sgl-project/sglang-omni/tree/7dd81f3590a0f1a94cf59bed495ff5984633c938/Voxt)。当前分支在本页前部增加了视频使用说明，保留下方上游原文。[许可证](LICENSE) · [Voxt 署名及第三方声明](Voxt/NOTICE)

<details>
<summary>SGLang-Omni 上游原始 README</summary>

<div align="center">
<img src="https://raw.githubusercontent.com/sgl-project/sglang-omni/main/docs/_static/image/sgl-omni-logo.svg" alt="logo" width="400"></img>

<p>
<a href="https://pypi.org/project/sglang-omni/"><img src="https://img.shields.io/pypi/v/sglang-omni?style=for-the-badge&logo=pypi&logoColor=white&label=PyPI" alt="PyPI"></a>
<a href="https://github.com/sgl-project/sglang-omni"><img src="https://img.shields.io/github/stars/sgl-project/sglang-omni?style=for-the-badge&logo=github&label=stars" alt="GitHub stars"></a>
<a href="https://github.com/sgl-project/sglang-omni/blob/main/LICENSE"><img src="https://img.shields.io/github/license/sgl-project/sglang-omni?style=for-the-badge" alt="license"></a>
<a href="https://github.com/sgl-project/sglang-omni/issues"><img src="https://img.shields.io/github/issues-closed-raw/sgl-project/sglang-omni?style=for-the-badge&label=closed%20issues" alt="closed issues"></a>
<a href="https://github.com/sgl-project/sglang-omni/issues"><img src="https://img.shields.io/github/issues-raw/sgl-project/sglang-omni?style=for-the-badge&label=open%20issues" alt="open issues"></a>
<a href="https://deepwiki.com/sgl-project/sglang-omni"><img src="https://img.shields.io/badge/Ask-DeepWiki-087fca?style=for-the-badge" alt="Ask DeepWiki"></a>
</p>

</div>

--------------------------------------------------------------------------------

<p align="center">
<a href="https://www.sglang.io/blog"><b>Blog</b></a> |
<a href="https://sgl-project.github.io/sglang-omni/"><b>Documentation</b></a> |
<a href="#quick-start"><b>Quick Start</b></a> |
<a href="https://sgl-project.github.io/sglang-omni/index.html"><b>Cookbook</b></a> |
<a href="https://github.com/sgl-project/sglang"><b>SGLang</b></a> |
<a href="https://slack.sglang.io"><b>Join Slack</b></a>
</p>

<p align="center">
⭐ <b><a href="https://github.com/sgl-project/sglang-omni">Star SGLang-Omni</a> to help more builders discover open infrastructure for multimodal and speech serving!</b>
</p>

## News

- [2026/12] 🎙️ [Voxt 2.2.0](./Voxt/README.md) adds controls for splitting recordings and cleaning up transcripts on Mac. Our blog explains how Voxt runs speech recognition and text revision while you dictate. \[[Blog](https://www.sglang.io/blog/voxt-dictation)\] \[[Changelog](./Voxt/CHANGELOG.md)\]
- [2026/12] 🚀 SGLang-Omni **v0.3.0** is on [PyPI](https://pypi.org/project/sglang-omni/). Install with `uv pip install --prerelease=allow "sglang-omni==0.3.0"`. \[[Installation](https://sgl-project.github.io/sglang-omni/get_started/installation.html)\]
- [2026/11] 🗣️ With **TTS as a tool**, the model calls `tts_start` to speak. If the user interrupts, the runtime stops playback and returns the words the user likely heard in `heard_prefix`. \[[Blog](https://www.sglang.io/blog/tts-as-a-tool)\]
- [2026/11] 🔁 OpenRSI × SGLang-Omni: recursive self-improvement (RSI) scaled to production AI infrastructure, with 14 merged PRs across 8 speech and omni models and +7.6% to +326.5% throughput on H100. \[[Blog](https://index.openrsi.foundation/blog/2026/openrsi-sglang-omni/)\]
- [2026/10] 🗺️ A unified runtime for interactive intelligence: native full-duplex models, turn-based multimodal models, and cascaded systems, coordinated through composable graphs and persistent sessions. \[[Blog](https://www.sglang.io/blog/omni-interactive-runtime)\]
- [2026/10] 🧩 The **Stage–Process–GPU (SPG) topology** lets you group model stages into processes and place them on GPUs without changing the model. \[[Blog](https://www.sglang.io/blog/spg-topology)\]

<details>
<summary>Earlier news</summary>

- [2026/11] 🎙️ [Voxt 2.0](./Voxt/README.md) redefines open-source voice interaction on Mac: voice input, any-to-any translation, and a local AI assistant, with a 92% shorter wait after long dictation than 1.x. \[[Download](https://github.com/sgl-project/sglang-omni/releases/download/voxt-v2.2.0/Voxt-2.2.0-arm64.dmg)\] \[[Changelog](https://github.com/sgl-project/sglang-omni/blob/main/Voxt/CHANGELOG.md)\]
- [2026/10] 🐟 Day-0 support for [Fish Audio Drama 3](https://huggingface.co/fishaudio/drama-3): multi-speaker text-to-speech with voice cloning and natural-language control, streamed on `/v1/audio/speech`. \[[Blog](https://fish.audio/blog/fish-audio-drama-3/)\] \[[Cookbook](https://sgl-project.github.io/sglang-omni/cookbook/fishaudio_drama3.html)\] \[[Technical Report](https://github.com/fishaudio/fish-speech/tree/main/docs/assets/Fish_Audio_Drama_3_Technical_Report.pdf)\]
- [2026/10] 🎙️ Introducing [Voxt](https://github.com/sgl-project/sglang-omni/tree/main/Voxt), an open-source voice input tool for Mac, now integrating SGLang-Omni for faster local speech recognition on Apple Silicon. Combine ASR with LLM-based text refinement and personal system prompts for accurate technical terminology and personalized voice input, with fully local or remote inference options. [[Download](https://github.com/sgl-project/sglang-omni/releases/download/voxt-v2.2.0/Voxt-2.2.0-arm64.dmg)][[Demo]](https://x.com/GenAI_is_real/status/2109419016205017181)
- [2026/09] 🐧 Day-0 support for [AuK](https://huggingface.co/tencent/AuK) and [AuK-Flash](https://huggingface.co/tencent/AuK-Flash): text + voice instructions → 24 kHz speech on `/v1/audio/speech`, audio + editing instructions → edited speech on `/generate`. \[[Cookbook](https://sgl-project.github.io/sglang-omni/cookbook/auk.html)\]
- [2026/08] 🎵 Day-0 support for [MiniMax Music 3](https://huggingface.co/MiniMaxAI/MiniMax-Music3): lyrics + caption → 32 kHz stereo song on `/v1/audio/speech`. \[[Cookbook](https://sgl-project.github.io/sglang-omni/cookbook/minimax_music3.html)\]
- [2026/08] 🚀 TTS architecture refactor: shared pipeline state, engine construction, reference encoding, capability metadata, and vocoder scheduling. \[[Roadmap](https://github.com/sgl-project/sglang-omni/issues/985)\] \[[Blog](https://github.com/zhaochenyang20/Awesome-ML-SYS-Tutorial/blob/main/sglang/sglang-omni/tts-refactor.md)\]
- [2026/06] 🔥 MOSS-TTS Local Transformer v1.5 on SGLang-Omni with native-streaming 48 kHz speech. \[[Blog](https://lmsys.org/blog/2026-06-17-moss-tts-local-v15/)\] \[[Cookbook](https://sgl-project.github.io/sglang-omni/cookbook/moss_tts_local.html)\]
- [2026/06] 🔥 Higgs Audio v3 TTS for real-time, controllable speech. \[[Blog](https://lmsys.org/blog/2026-06-04-higgs-audio-v3-tts/)\] \[[Cookbook](https://sgl-project.github.io/sglang-omni/cookbook/higgs_tts.html)\]

</details>

## About

SGLang-Omni is a multi-stage serving runtime for omni, speech, and TTS models. Its design target is multi-stage decoding: generation split across heterogeneous stages with different compute patterns, dependency structures, and resource needs. SGLang-Omni owns the pipeline topology, stage lifecycle, inter-stage transport, model-family integration layer, and OpenAI-compatible serving surface, while composing with [SGLang](https://github.com/sgl-project/sglang) for high-performance autoregressive scheduling and model execution where applicable.

- **Multi-stage runtime**: SGLang-Omni models generation as coordinated stages: preprocessing, encoders, autoregressive engines, talkers, decoders, vocoders, and aggregators.
- **Stage-specialized scheduling**: Each stage runs behind a scheduler matched to its workload, from SGLang-backed autoregressive scheduling to lightweight preprocessing and streaming vocoder loops.
- **Transport-aware execution**: A control plane coordinates requests while the relay data plane moves tensor payloads across shared-memory, NCCL, NIXL, and Mooncake backends.
- **API surface**: OpenAI-compatible endpoints expose multimodal chat, speech generation, batch speech, streaming speech, uploaded voices, and transcription.

## What SGLang-Omni Serves

- **Omni chat and speech**: [Qwen3-Omni](https://sgl-project.github.io/sglang-omni/cookbook/qwen3_omni.html), [MiniCPM-o 4.5](https://sgl-project.github.io/sglang-omni/cookbook/minicpm_o.html), [Ming-Omni](https://sgl-project.github.io/sglang-omni/cookbook/ming_omni.html), [Ming-3.0-audio-flash](https://sgl-project.github.io/sglang-omni/cookbook/ming3_audio.html) — multimodal understanding and text/audio replies.
- **Native full-duplex conversation**: [MiniCPM-o 4.5](https://sgl-project.github.io/sglang-omni/cookbook/minicpm_o.html), [PersonaPlex](https://sgl-project.github.io/sglang-omni/cookbook/personaplex.html), [NemotronLabs VoiceChat](https://sgl-project.github.io/sglang-omni/cookbook/nemotron_voicechat.html), [Haru](https://sgl-project.github.io/sglang-omni/cookbook/haru.html), [AmphionLive-1.0](https://sgl-project.github.io/sglang-omni/cookbook/amphionlive.html) — live listening and speaking over `/v1/realtime`, including camera input with MiniCPM-o. [Full-duplex guide](https://sgl-project.github.io/sglang-omni/developer_reference/full_duplex_guide.html).
- **Cascaded voice assistants**: Compose ASR → LLM → TTS services into streaming, turn-based conversations with voice activity detection, conversation history, turn taking, and interruption. [Streaming cascade guide](https://sgl-project.github.io/sglang-omni/developer_reference/full_duplex_guide.html#streaming-cascade).
- **Image and video generation**: [LLaDA2.0-Uni](https://sgl-project.github.io/sglang-omni/cookbook/llada2_uni.html) for text/image understanding, image generation, and editing; [Cosmos3 Nano](https://sgl-project.github.io/sglang-omni/cookbook/cosmos3_nano.html) for interleaved understanding and generation, with native image, video, and action routes.
- **Music generation**: [MiniMax Music 3](https://sgl-project.github.io/sglang-omni/cookbook/minimax_music3.html) and [YuE2](https://sgl-project.github.io/sglang-omni/cookbook/yue2.html) — lyrics + style → stereo song, at 32 kHz and 48 kHz respectively.
- **Speech generation**: [Higgs Audio v3](https://sgl-project.github.io/sglang-omni/cookbook/higgs_tts.html), [MOSS-TTS](https://sgl-project.github.io/sglang-omni/cookbook/moss_tts.html), [MOSS-TTS Local](https://sgl-project.github.io/sglang-omni/cookbook/moss_tts_local.html), [Fish Audio Drama 3](https://sgl-project.github.io/sglang-omni/cookbook/fishaudio_drama3.html), [Fish Audio Realtime1-Mini](https://sgl-project.github.io/sglang-omni/cookbook/fishaudio_realtime1_mini.html) (via S2-Pro on `/v1/realtime`), [Fish Speech S2-Pro](https://sgl-project.github.io/sglang-omni/cookbook/fishaudio_s2_pro.html), [Qwen3-TTS](https://sgl-project.github.io/sglang-omni/cookbook/qwen3_tts.html), [Fun-CosyVoice3](https://sgl-project.github.io/sglang-omni/cookbook/fun_cosyvoice3.html), [Voxtral TTS](https://sgl-project.github.io/sglang-omni/cookbook/voxtral_tts.html), [Ming-Omni-TTS](https://sgl-project.github.io/sglang-omni/cookbook/ming_tts.html), [Ming-3.0-TTS](https://sgl-project.github.io/sglang-omni/cookbook/ming3_tts.html), [dots.tts](https://sgl-project.github.io/sglang-omni/cookbook/dots_tts.html), [ZONOS2](https://sgl-project.github.io/sglang-omni/cookbook/zonos2.html) — `/v1/audio/speech`, with batch, streaming, and voice features varying by model.
- **Instruction-driven speech generation and editing**: [AuK and AuK-Flash](https://sgl-project.github.io/sglang-omni/cookbook/auk.html) — text and voice instructions → speech; audio and editing instructions → edited speech.
- **Audio transcription**: [Qwen3-ASR](https://sgl-project.github.io/sglang-omni/cookbook/qwen3_asr.html), [Fun-ASR](https://sgl-project.github.io/sglang-omni/cookbook/fun_asr.html), [ARK-ASR](https://sgl-project.github.io/sglang-omni/cookbook/arkasr.html), [Nemotron 3.5 ASR](https://sgl-project.github.io/sglang-omni/cookbook/nemotron3_5_asr.html), [Nemotron Transcribe](https://sgl-project.github.io/sglang-omni/cookbook/nemotron_transcribe.html), [Ming-3.0-ASR](https://sgl-project.github.io/sglang-omni/cookbook/ming3_asr.html), [Cohere Transcribe 2 Nano](https://sgl-project.github.io/sglang-omni/cookbook/cohere_asr_v2.html), experimental [Whisper](https://sgl-project.github.io/sglang-omni/cookbook/whisper_asr.html), and [MOSS-Transcribe-Diarize](https://sgl-project.github.io/sglang-omni/cookbook/moss_transcribe_diarize.html) via `/v1/audio/transcriptions`. MOSS-TD also returns speaker labels and timestamps (`response_format=verbose_json`).
- **Speaker diarization**: [Nemotron 3 Diarization](https://sgl-project.github.io/sglang-omni/cookbook/nemotron_diarization.html) — speaker intervals for uploaded recordings and live audio, including overlapping speech.
- **Speech translation**: [Hy-SimulMT](https://sgl-project.github.io/sglang-omni/cookbook/hy_simulmt.html) — Chinese speech → English text and English speech → Chinese text, with file and realtime translation. See the [audio translation guide](https://sgl-project.github.io/sglang-omni/basic_usage/audio_translations.html) for endpoint and model support.

## Hardware Support

| Backend | Status | Notes |
|---------|--------|-------|
| **NVIDIA CUDA** | Supported | Default backend with full model coverage. |
| **Apple Silicon** | Experimental | Qwen3-ASR runs through Torch MPS on macOS arm64. Install with [`install.sh`](./install.sh) and follow the [Qwen3-ASR guide](./docs/cookbook/qwen3_asr.md#apple-silicon). |
| **Intel GPU (XPU)** | Supported | Intel Arc GPUs via PyTorch XPU. **Qwen3-ASR, Whisper ASR, Fun-ASR-Nano, Nemotron 3.5 ASR, MOSS-Transcribe-Diarize, ARK-ASR-3B, Nemotron Transcribe, Ming-3.0-ASR-Tiny, Cohere Transcribe 2 Nano, Nemotron 3 Diarization (Sortformer), Hy-SimulMT, Index-Echo S2TT, Index-Echo S2ST 2B, Index-Translate Omni 2B, Qwen3-TTS, Fun-CosyVoice3, ZONOS2, Zonos3, Voxtral TTS, Audar-TTS, Higgs Audio v3, Ming-3.0-TTS, FireRedTTS3, GPT-SoVITS, VoxCPM2, Qwen3-Omni, MiniMax Music 3, YuE2, MiniCPM-o, Ming-Omni, Ming-Omni-TTS, Ming-3.0-audio-tiny, Nemotron VoiceChat, PersonaPlex, Sophon-Realtime, AmphionLive-1.0 1.7B, AuK/AuK-Flash, dots.tts, Cosmos3 Nano and LLaDA2.0-Uni serve end-to-end**. The [Intel XPU guide](./docs/other_platforms/installation_xpu.md) has the install steps and, for most of these models, the launch command and how many cards it needs; the backend is auto-detected. |

Additional model guides, including experimental and research-oriented paths, are available in the [Cookbook](https://sgl-project.github.io/sglang-omni/).

## Quick Start

- [Installation](https://sgl-project.github.io/sglang-omni/get_started/installation.html)
- [TTS usage](https://sgl-project.github.io/sglang-omni/basic_usage/tts.html)
- [ASR cookbook](https://sgl-project.github.io/sglang-omni/cookbook/qwen3_asr.html)

## Community & Support

SGLang-Omni welcomes contributors working on inference systems, kernels, scheduling, inter-stage communication, model runners and cache efficiency, model integration, benchmarking, production deployment. Join the [SGLang Slack](https://slack.sglang.io) or read the [developer reference](https://sgl-project.github.io/sglang-omni/developer_reference/main.html).

Meet the [SGLang-Omni project leads and core maintainers](MAINTAINERS.md).

Organizations interested in supporting SGLang-Omni, TTS, or omni model serving can contact Chenyang Zhao at [zhaochenyang@lmsys.org](mailto:zhaochenyang@lmsys.org).

## Citation

If you use SGLang-Omni in your research, please cite our [technical overview](https://www.sglang.io/blog/spg-topology).

```bibtex
@misc{sglangomni2026,
  title        = {{SGLang Omni}: High-Performance Multi-Stage Pipeline Framework for Omni Models},
  author       = {{SGLang-Omni Team}},
  year         = {2026},
  month        = oct,
  howpublished = {\url{https://www.sglang.io/blog/spg-topology}},
  note         = {Code: \url{https://github.com/sgl-project/sglang-omni}}
}
```

## Acknowledgments

SGLang-Omni builds on the SGLang ecosystem and on open model work from the TTS, speech, and omni-model communities. We thank the model teams, systems contributors, and partner organizations helping make open multimodal serving faster, more reliable, and easier to extend.

</details>
