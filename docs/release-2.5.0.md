# Tools 2.5.0

## 可用范围

在 17 条可选工作流中按用途查找 20 个工具。先用 `python toolbox.py list --workflow game-development --tool glb-inspect` 查看这一组允许的动作，再用 `request` 核对限制。工作流不匹配时回到原需求检查入口。单独列工具会显示其可用范围，登记不授予执行权限。

[GLB 离线检查](../integrations/glb-inspect/README.md)能量出动画实际起点、终点和跨度。它不加载引擎。运行 `python toolbox.py health --workflow game-development` 查所选流程的源码依赖，`python toolbox.py health --integrity` 另比对完整便携清单。缺少派发脚本时检查会失败。运行环境、连接和效果仍需由使用者验证。

## Scope

Filter discovery by workflow, tool or both. A workflow-specific action list applies to discovery, requests and execution. The original 19 tools retain their supported actions. The new [GLB inspector](../integrations/glb-inspect/README.md) reads one local file. Workflow health checks for missing launcher files and dependencies. Integrity checks cover the full portable profile even when you select one workflow. Neither check starts models or proves service readiness.

## 升级与恢复 / Upgrade and recovery

保留 2.4.1 和原工具目录。在新发布目录运行 `python .module/module_manager.py verify` 与便携校验，再用 `python prepare_home.py --home <new-directory>` 准备新目录。核验用到的入口后再切换。若有问题，改回旧目录并恢复原宿主配置，不覆盖用户文件。

Keep the previous 2.4.1 installation and runtime. Verify the new module and portable profile before preparing a fresh home. Try the workflows you use before switching. To roll back, point the host to the old home and restore your saved configuration. For AWS-managed upgrades use the recorded rollback transaction.
