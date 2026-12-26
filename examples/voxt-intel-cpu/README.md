# 在 Windows 上给 Voxt 接入本地 Intel CPU 听写

[源码 ZIP](https://github.com/xiaotianfotos/voxt-intel-cpu/archive/refs/heads/intel-cpu.zip) · [Go 下载页](https://go.dev/dl/) · [上游 Windows 构建说明](../../Voxt/docs/windows-packaging.md)

只提供视频示例源码，欢迎自行修改。本仓库不分发预编译程序，不承诺后续维护。所有入口均在 `examples\voxt-intel-cpu` 中。听写服务第一次启动时还需要下载 Python、模型和运行依赖。

## 1　从源码准备桌面端

- 使用 Windows 11 x64，准备几 GB 空间和能访问 GitHub、PyPI、OpenVINO 与 ModelScope 的网络。实测处理器为 Intel Core Ultra 7 270K Plus。CPU 听写无需独显、NPU、WSL、CUDA 或 PyTorch。
- 下载源码 ZIP 并完整解压，建议使用短路径，例如 `D:\Voice`。也可以在 PowerShell 运行下面的命令。保留仓库的目录结构。

```powershell
git clone --depth 1 --branch intel-cpu https://github.com/xiaotianfotos/voxt-intel-cpu.git
cd voxt-intel-cpu\examples\voxt-intel-cpu
```

**已有可配置百炼实时识别地址的 Voxt，可以直接跳到第 2 节。**

需要自己编译桌面端时，安装 Windows x64 的 Go 1.27.5。重新打开 PowerShell，在上述示例目录运行以下命令，或双击 `Build-Voxt.cmd`。

```powershell
go version
.\Build-Voxt.cmd
```

脚本在本地编译录音助手和 Voxt，调用仓库自带的 MyGo 工具。首次需要访问 Go 模块源、SQLite 插件和 NSIS 打包工具的下载站。构建输出在仓库的 `Voxt\build\video\windows-amd64`。打开其中的 `Voxt.exe`，不要单独移动它。助手 `voxtnew-helper.exe`、SQLite DLL 与资源文件应留在同一目录。MyGo 也会在本机生成安装程序，无需运行安装程序才能试用。

这个构建没有内置上游的 CUDA 语音引擎。在设置里选第 2 节的本机地址，不用下载 Voxt 内置推理模型。桌面端代码和 Go 依赖保留原样。已有百炼配置时先保存原值，确保能恢复之前的密钥。

## 2　启动和连接

| 选择 | 分工 | 窗口提示 |
| --- | --- | --- |
| **Start.cmd** | 全程 CPU，推荐日常听写 | `Mode: CPU` |
| **Start-NPU.cmd** | CPU 音频编码及文本嵌入，Intel NPU 文字解码 | `Mode: NPU` |

两者使用同一个本机地址、密钥和基础模型。一次只开一个。**切换时在旧窗口按 Ctrl+C 退出，再双击另一个文件。Voxt 不用重新配置。** 初次安装会先做通用 CPU 自检。以 Ready 上方最后一行 Mode 为准。

NPU 为实验功能，仅验证过 Intel AI Boost 3720 和 32.0.100.5540 驱动。第一次启动会在本机将解码器的 197 个矩阵改为对称 INT8，并编译缓存，请额外预留至少 2 GiB。保留原始模型，再次启动复用副本。若设备或驱动不兼容，请手动启动 CPU 模式。

1. 双击上表中的一个入口。首次启动会准备运行环境，校验六个 Python 安装包和模型的 24 个文件，再检查身份验证、连接和数字静音。看到 **Ready** 后保持这个窗口开启。
2. **停止录屏和屏幕共享**，再双击 **Config.cmd** 查看本机密钥。它仅用于连接自己的电脑。将密钥复制到 Voxt 后关闭这个窗口，不要贴进聊天、截图或代码仓库。
3. 在 Voxt 设置里打开语音识别模型，选择远程语音服务。按下表配置、测试连接并保存，随后选它作为听写模型。

| 设置项 | 值 |
|---|---|
| 服务 | Aliyun Bailian ASR（阿里云百炼） |
| 模型 | `qwen3-asr-flash-realtime` |
| 地址 | `ws://127.0.0.1:16783/api-ws/v1/realtime` |
| API Key | `Config.cmd` 中 Local API key 后面的值 |

**地址留空时，Voxt 会使用服务商的默认云端地址。** 请填上整行地址。选择百炼仅为了复用它的实时通信协议。不要选择 `fun-asr-realtime`，也不用申请云端 API Key。

4. 关闭云端润色、翻译等附加功能，允许 Voxt 使用麦克风。在记事本中放好光标，用 Voxt 当前设置的听写快捷键说一句短话。检查预览、定稿和光标处文字。连接测试只验证协议，不验证麦克风权限。
5. 下次只运行选定的启动脚本并打开 Voxt。按 **Ctrl+C** 停止本机服务。想恢复原流程，在 Voxt 中切回之前的语音模型。

## 3　确认是否在 CPU 上运行

CPU 模式的启动窗口应显示 `Mode: CPU` 和处理器名称。要看实际计算设备，先停止服务，将一段 1 至 30 秒、16 kHz、单声道 PCM16 的人声 WAV 拖到 `src\verify-cpu.cmd`。它只测试 CPU 路径，检查收到的定稿和 oneDNN 运算记录。通过代表观察到的 oneDNN 运算都在 CPU，不代表其他进程不使用显卡。

如要回放自己的样本并看到逐步转写，在示例目录用命令提示符执行以下命令。输出会包含语音内容。

```bat
Start.cmd --probe "D:\Voice\sample.wav"
```

## 4　遇到问题时

| 现象 | 建议 |
|---|---|
| 下载失败或安装中断 | 先检查上方第一条错误及网络、空间。重新运行 `Start.cmd`。要重做依赖检查，在命令提示符执行 `Start.cmd --setup`，完成后再双击启动。 |
| 文件哈希不匹配 | 保留现有文件，确认来源和版本。可改用空的数据目录重新下载。不要跳过校验。 |
| 端口 16783 不可用 | 先检查上一次的启动窗口是否仍在运行，只停止自己启动的重复实例。 |
| 服务已启动但测试失败 | 核对地址、实时模型名和本机密钥。两个窗口和 Voxt 应由同一 Windows 用户操作。 |
| 连接成功但没文字 | 检查麦克风权限、录音设备、听写快捷键和当前选中的模型。用普通话短句测试。 |
| 密钥需要更换 | 停止服务，在命令提示符执行 `Config.cmd --rotate`，把新的本机密钥填回 Voxt 后重启。 |

## 5　数据位置与自行修改

- 检测到 `D:\AI` 时默认复用该数据根目录，其他情况用 `%LOCALAPPDATA%\VoxtIntelCPU`。可在同一个命令提示符窗口先执行 `set "AI_ROOT=D:\VoiceData"`，再运行 `Start.cmd` 和 `Config.cmd`。后续启动也要使用相同的根目录。
- 独立环境为 `envs\voxt-intel-video-01`，权重为 `models\OpenVINO\Qwen3-ASR-0.6B-int8-ov`。本机密钥由 Windows DPAPI 按用户保护，在 `%LOCALAPPDATA%\VoxtIntelCPU\state`。本服务不注册开机自启，默认不存录音和转写。Voxt 的历史记录和其他联网功能需在客户端单独管理。
- 停用时先恢复原模型并关闭窗口，再移除自行下载的源码目录和不再需要的专用环境。模型和缓存可能被其他程序共用，请勿批量删除 `D:\AI` 或共享的 Python 目录。
- [bridge.py](src/bridge.py) 实现单会话实时识别，默认中文、1 秒一轮。数字静音检测只处理全零数据，不能过滤环境噪声。单次限制 120 秒，以短句为主。长视频转写、翻译和多人会议未集成。
- [convert_sym.py](src/convert_sym.py) 只在明确选择 NPU 时调用。副本放在 `models\OpenVINO\Qwen3-ASR-0.6B-voxt-video-v1-int8-sym`，编译缓存位于 `cache\voxt-video-v1`。NPU 方案优先降低识别进程的 CPU 占用，整句出字可能比 CPU 慢。
- [bootstrap.cmd](src/bootstrap.cmd) 获取并校验 uv 0.14.0。Python 固定为 3.12.16。[下载清单](src/pinned.json)和[依赖锁](src/win-local.txt)固定六个包。这一版使用 OpenVINO GenAI 开发版的流式接口。将来如链接失效，可将相同哈希的六个 wheel 放入一个目录，设置 `VOXT_WHEELS` 指向它后运行 `Start.cmd --setup`。更换构建需同步更新清单和锁并重新测试。
- [权重清单](src/model-manifest.json)对应 [ModelScope 上的 OpenVINO 分体模型](https://www.modelscope.cn/models/OpenVINO/Qwen3-ASR-0.6B-int8-ov)。源代码位于 [视频版 fork](https://github.com/xiaotianfotos/voxt-intel-cpu/tree/intel-cpu/examples/voxt-intel-cpu)，按 [Apache 2.0](LICENSE) 提供。Voxt、模型和安装依赖各自遵循上游许可。

## 给编程助手的提示

> 根据这个目录的 README 帮我在 Windows 上从源码配置本机 CPU 听写。已有 Voxt 就复用，没有则用 Go 运行 Build-Voxt.cmd 构建。先检查目录空间和已有设置。不要替换现有云端凭据，先启动 Start.cmd，等 Ready 出现再引导我填写本机地址和密钥。不要读取、截图或发送我的密钥。用空白记事本验证，只有我确认文字写入后才算桌面听写通过。安装失败时请保留第一条错误，不要关闭系统保护或跳过哈希校验。
