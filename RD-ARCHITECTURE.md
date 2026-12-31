# Cubase MCP：架构及暂停状态（只读交接）

> Base Git commit: `8eca6da46c0d` (remote tree verified; no remote media or source blobs downloaded). Architecture and roadmap only.


目前归档既有工具与测试入口；音乐相关研发保持暂停。本轮不创建、编辑或打开任何真实工程、调用实时DAW接口、渲染音乐、安装驱动或修改配置。

## 已存在的模块
- run_server.py / src/cubase_mcp/server.py：MCP入口与工具注册。
- projects.py、project_io.py、cpr.py、cpr_midi.py、midi.py、note_fields.py：本地文件解析/工程与数据接口。
- cubase.py、native_visual.py、windows.py、host_parameters.py：宿主和窗口边界。
- live_midi.py、midiloop.py、routing.py、vst_catalog.py：现有适配层。
- project_templates.py、audio_templates.py、storage.py：模板和恢复机制（保原工程；任何新工程操作需要独立明确许可）。
- scripts/install_midi_driver.py、install_project_template.py：安装入口，仅列出，不执行。
- tests/：test_cpr_midi.py、test_cubase_guards.py、test_driver_contract.py、test_native_workflow.py、test_project_templates.py、test_windows_targets.py 等。

## 证据及未完成（暂停）
既有 README、docs/comparison.md、docs/crash-regression.md、docs/cubase-midi-loop-workflow.md 与 tests/ 为事实来源；本轮仅核对版本和文本路径，不复跑 DAW 或生成任何音乐，不声称当前环境实机通过。
- [ ] 未来重新授权时先确认工程锁、宿主版本和已有恢复副本，分清纯数据测试与实机测试。
- [ ] 新版本需对目标窗口、异常中断、恢复命令、宿主版本矩阵、驱动依赖分别复验。
- [ ] 所有文件和演示使用合成无版权夹具，不把真实音轨、工程、凭据、授权音色或个人路径提交。
- [ ] 未经明确用户指令不恢复执行。

## 本轮独立复验（2026-12-31）

本轮不执行音乐和宿主测试。对最新远端 main 仅核对 Git 树：原有源代码与测试路径全部保留，新增 README.en.md；README、授权文件、依赖锁有变更，未下载新内容或宣称最新版实机验证。
