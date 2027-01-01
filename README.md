# Cubase MCP

**简体中文** · [English](README.en.md)

通过本地 MCP 客户端检查 MIDI 和 CPR 文件，在 Windows 上读取 Cubase 的实际轨道、控制走带与混音，并把工程另存或导出为 WAV。

> **新安装请从[合并仓库的 Cubase 目录](https://github.com/S4kuzy0/cubase-piapro-mcp/tree/codex/piapro-split/cubase-mcp)开始。** 后续维护已迁到该目录。本仓库保留独立版 0.7.0 的源码和历史。需要同时编辑 Piapro 歌声乐谱时，参照[双服务安装说明](https://github.com/S4kuzy0/cubase-piapro-mcp/tree/codex/piapro-split)。

## 已有独立版检出时怎样安装

标准 Windows x64 二进制依赖安装建议使用 Python 3.12。根据 [python-rtmidi 1.5.8 官方 PyPI 文件](https://pypi.org/project/python-rtmidi/1.5.8/#files)（2027-01-02 核对），有 CPython 3.12 Windows x64 wheel，但没有 CPython 3.13/3.14 Windows x64 wheel。新版本 Python 可能需要另行编译或预先构建原生 wheel；纯 Python 无依赖安装测试不能证明该原生安装已通过。包仍声明 Python >=3.12。下面命令要求 python-rtmidi 使用二进制 wheel，避免静默转入源码编译。 所有直接运行依赖（包括 lxml）均已在包内声明。

```powershell
py -3.12 -m venv .venv
$python = (Resolve-Path .\.venv\Scripts\python.exe).Path
& $python -m pip install --only-binary=python-rtmidi .
codex mcp add cubase -- $python -I -B -X utf8 -m cubase_mcp.server
```

新开 Codex 会话，调用 `get_capabilities` 检查服务版本和支持的格式。**只读 MIDI 可以在 Cubase 关闭时进行。** 例如给客户端一份本地 MIDI 的路径，请它用 `inspect_project`，设置 `include_notes=true` 和 `limit=10`，列出前十个音符及源文件 SHA-256。

## 连接正在运行的 Cubase

1. 在 loopMIDI 创建 `CP MCP To Cubase` 和 `CP MCP From Cubase`。这两个端口专供控制使用，给乐器轨另选演奏输入。
2. 在仓库根目录执行 `.\.venv\Scripts\python.exe scripts\install_midi_driver.py`，再到 Cubase 的 MIDI Remote 执行 **Reload Scripts**。已安装相同驱动和端口时可沿用。
3. 调用 `daw_get_status` 检查窗口与 MIDI 回传，再用 `cubase_list_tracks` 获取轨道名称、实时 ID 和清单版本。列表最多返回前 64 个受支持的音频、乐器、采样器和 MIDI 通道。文件中的轨道序号不能代替实时 ID。

多版本共存时，可给服务配置 `CUBASE_PIAPRO_CUBASE_EXE` 和 `CUBASE_PIAPRO_CUBASE_PREFS`，指定宿主程序和偏好设置目录。`CUBASE_PIAPRO_STATE_DIR` 指向模板登记、备份与跨进程锁所在目录。

如果收到 `NO_CUBASE_FEEDBACK`，先检查端口和驱动实例，尝试 **Reload Scripts** 后再读状态。LE 16 上曾通过重载恢复走带回传，也出现过冷启动后端口可见、设备实例为零的情况。确认有回传后再写入。

## 按任务选工具

| 任务 | 工具和操作要点 |
| --- | --- |
| 修改标准 MIDI | `create_midi` 新建文件，`edit_notes`、`transpose_notes`、`arrange_midi_notes` 和 `set_midi_track_patch` 编辑已有文件。修改前先读哈希，输出到新路径 |
| 编辑 MIDI CC | `read_midi_controller_points` 和 `edit_midi_controller_points` 按绝对 tick 读写控制器点。工程内 VST 参数自动化轨的时间点暂不支持 |
| 操作实时轨道 | `cubase_control` 控制走带，`cubase_select_track` 和 `cubase_add_track` 选轨或加轨。写入前刷新清单版本 |
| 检查乐器和路由 | `cubase_list_vst3_instruments` 读本机扫描缓存。`cubase_get_midi_routing` 和 `cubase_set_midi_routing` 需要显式允许界面回退，已验证范围为英文 Cubase 14 布局 |
| 调整混音 | `cubase_mix_channels` 批量处理音量、声像、静音和独奏。`cubase_read_channel_meter` 返回最近的电平及采样时间 |
| 管理插件 | `cubase_inspect_channel` 读取 EQ、发送及插件参数。`cubase_set_channel_parameter` 写入前复核对象身份与旧值。用 `cubase_list_slot_plugins` 和 `cubase_load_slot_plugin` 查看或装载槽位插件 |

DirectAccess 的可用参数取决于宿主与插件实际暴露的对象。驱动契约测试与各插件的现场回读范围见[项目记录](docs/project-memory.md)。

## 从 MIDI 到工程副本

- **导入与另存**　用 `inspect_project` 取得 MIDI 的 SHA-256，向 `cubase_import_midi_native` 提供当前工程和新的 CPR 输出路径。工具回读新工程中的起点、长度、音高、力度和通道。只需另存可用 `cubase_save_project_as`。原生导入和另存曾在英文 Cubase LE 16 工程副本上验证，CPR 回读限已识别的 RIF2 布局。
- **导出混音**　停止走带，确认导出窗口显示 Stereo Out、WAV、工程的 Mixdown 目录和 Always Ask。给 `cubase_export_project_wav` 显式允许对话框回退。它会改变事件选择、定位点与导出文件名，从工程起点导出到全选事件的右边界，核验 WAV 文件头和帧数。提供 `expected_duration_seconds` 可再核对时长。

## 独立版源码入口

| 要做的事 | 查看这里 |
| --- | --- |
| 追踪一次 MCP 调用 | [源码启动器](run_server.py)加载 [工具定义](src/cubase_mcp/server.py)。已安装包的命令入口由 [pyproject.toml](pyproject.toml) 指定 |
| 排查宿主通信 | [安装脚本](scripts/install_midi_driver.py)写入 [MIDI Remote 驱动](src/cubase_mcp/assets/LocalStudio_CubasePiaproMCP.js)，[Python 端](src/cubase_mcp/live_midi.py)负责端口与状态回传 |
| 登记本机 CPR 模板 | [模板登记脚本](scripts/install_project_template.py)需要源文件路径、SHA-256 和新的模板 ID。先在 Cubase 内确认工程不引用外部音视频，再声明 `--standalone-no-external-media` |
| 制作 MIDI Loop 或查回归结果 | [MIDI Loop 工作流](docs/cubase-midi-loop-workflow.md) · [轨道查询回归记录](docs/crash-regression.md) · [同类项目对比](docs/comparison.md) |

[测试目录](tests/)包含文件读写、工程副本、宿主保护和驱动测试。在仓库根目录激活开发虚拟环境，使用 [requirements.lock](requirements.lock) 安装测试依赖并运行测试。

```powershell
python -m pip install --only-binary=python-rtmidi -r requirements.lock
python -m pytest -q tests
```

[驱动测试](tests/test_driver_contract.py)通过 Node.js 执行模拟宿主脚本。找不到 `node` 时会跳过该项。实机连接仍需在 Cubase 里核对。

## 许可

原创代码采用 [MIT + NO CLAUDE（MITNC-1.0）](LICENSE)。内置的 CubaseTools 解析组件保留 MIT 许可，其他依赖沿用各自条款，见[第三方声明](THIRD_PARTY_NOTICES.md)。本仓库不分发 Cubase、商业插件或用户的工程模板。
