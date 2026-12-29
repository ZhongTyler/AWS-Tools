# Workspace Tools

ZhongTyler 的原创内容采用 [MIT + NO CLAUDE（MITNC-1.0）](LICENSE)。第 2 条排除 Anthropic 等指定主体。独立用户为自身目的使用时可自行选择工具。第三方内容保留各自许可，旧版本按随附许可使用。

[2.5.0 · 按工作流查工具与离线核对 GLB 动画时间](docs/release-2.5.0.md)

[2.4.0 · 文案编辑的目录检查与恢复](docs/release-2.4.0.md)


[English](README.en.md)

## 独立使用与相关模块

本仓是 Tools 的独立发布内容。按下方业务入口开始，实际环境要求见模块文档与 [module.json](module.json)。AWS 与 meta 可以按需要提供跨模块协作和宿主治理，当前用户授权与已有宿主规则保持权威。

模块相关能力、数据交接和安装审阅见 [协作说明](docs/module-cooperation.md)。只读取本次任务需要的入口，用户项目、账号、资料和工具运行环境按各业务文档放在包外。

```text
python .module/module_manager.py verify
python .module/module_manager.py related
python .module/module_manager.py audit --target <workspace> --modules <related-id>
python .module/module_manager.py fetch --target <workspace> --modules <related-id> --apply
```

先审阅已有同类模块、输入输出和数据归属，再按实际需要执行获取。已有同版本模块通过身份与库存核对后复用，具体业务接线沿协作说明决定。

<!-- module-panorama:start -->
```mermaid
flowchart LR
    game_presentation["GamePresentation"]
    knowledge["Knowledge"]
    research["Research"]
    skills["Skills"]
    tools["Tools"]
    tools -.-> game_presentation
    tools -.-> knowledge
    tools -.-> research
    tools -.-> skills
```

虚线表示可选协作。具体用途与接口见 module.json 和协作说明。 / Dashed edges indicate optional cooperation. See module.json and the cooperation guide.
<!-- module-panorama:end -->

独立、可选的通用工具包：本地决策模型、REA、网页/图片采集、浏览器辅助、只读来源连接和原理交互解释。Research 保存研究问题与试验，Knowledge 保存知识，项目保存决定与采用反馈；Tools 维护可复用实现、固定调用、版本、许可与恢复。Skills 方法仍由独立 Skills 包管理，工具专属 REA skill 随工具保存。

## 开始使用

Python 3.10+ 可读取目录和做源文件巡检。Windows 本地模型安装需 Python 3.12、审阅过的 uv 和适配硬件；REA/来源工具还需 Node。此包不包含权重、已安装依赖、账号或任何维护者连接证明。

在本包根运行：

```text
python toolbox.py list
python toolbox.py list --workflow game-development --tool glb-inspect
python toolbox.py request --workflow research --tool decisions --action classify
python toolbox.py health --integrity
python prepare_home.py --home <external-versioned-tools-home>
```

最后一步只复制已核验维护源，不联网、不安装、不注册 MCP。位置必须在 modules 和事务目录之外，且不存在；已有工具目录不覆盖。后续在外部 home 中按各工具说明审阅并安装所需组件，然后从该 home 调用 toolbox.py。升级可准备一个新版本 home、单独配置和验证，再切换调用方；保留旧 home 和客户端配置的恢复记录。包升级与回滚不替你迁移运行依赖或修改账号。

| 入口 | 适用情况 |
|---|---|
| glb-inspect | 在游戏开发中读取本地 GLB 的动画起止秒数和跨度。见[离线检查与限制](integrations/glb-inspect/README.md) |
| anatomy | 按需用SVG/HTML解释概念、结构与过程；固定MIT源码，显式包外恢复，不自动制片。见[Anatomy](integrations/anatomy/README.md) |
| retrieval | BM25默认的可重建只读检索；混合按需、Knowledge原Query回退、网站接口预留。见[integrations/retrieval](integrations/retrieval/README.md)；不附知识正文或索引 |
| decisions | Intern 可选批量主题分流；Laya 实验；StartLux 仅非商业研究对照。见 integrations/decision-models/README.md |
| rea | 指定发行包的静态实现分析；源码足够时直接读。见 [REA](integrations/rea/README.md) |
| media | 公开正文、必要图片和 OCR；OCR 后仍实际读图。见 [媒体](integrations/media/README.md) |
| browser | 可选扩展准备；安装或加载不证明宿主保存成功。见 [浏览器](integrations/browser/README.md) |
| research-sources | 只读来源模板，使用者自行决定启用并授权。见 [来源连接](integrations/mcp/README.md)；可选[共享按需入口](integrations/mcp/demand/README.md) |
| flux-klein | 可选本地生成/参考编辑候选；固定组件与显式准备，权重不附带。见 [FLUX klein](integrations/flux-klein/README.md) |
| cutout | 可选CPU插画前景分割；孔洞、细叶和玻璃须实际查验。见 [抠图候选](integrations/cutout/README.md) |
| local-image | FLUX/Anima/Z三profile统一生成、已有PNG加工、哈希恢复和审图交接。见[本地素材](integrations/local-image/README.md)及[测试限制](docs/local-image-validation.md)；接收者自行配置验证 |

登记即发现，不是授权或实际业务接入。request 给出固定入口与回退；run 只执行已登记动作，仍须遵守宿主范围和输入输出授权。缺工具、低质量或不适合时回原流程，不能自动丢弃资料或替代最终审核。

## 可选的助手自主选择

[模型选择、效果记录与复盘模板](docs/decision-model-policy.md)支持宿主一次明确授权后，由Agent自行判断是否调用、选哪个已配置模型，无需逐次点名。Intern优先考虑已验证分流，StartLux仅明确非商业研究且有对照价值，Laya保持实验。默认保留原路径，通常选一个模型，不常规联跑或投票。

手动报告或原周期收据记录model_decision、实际tool_usage、消费、纠正/漏项、失败回退、端到端耗时与成本；未测为unknown，不凭推理速度估算节省。沿宿主既有复盘窗口逐模型/profile评估，按证据调整已验证用途与优先级；严重退化立即回退，实质变化按宿主规则报告。安装不启用这项授权或新调度，接收者自行决定；频率、升级、许可和新工作流仍走原门。

## 维护和接入

轻量检查：health 只核对维护源和运行文件是否存在，不加载模型、不查外部来源、不读客户端凭据；文件存在不等于安装成功。--integrity 再核对发布源哈希。实际连接需在使用者环境做独立握手和一次小输入调用；更新依赖后做相关回归和失败回退。长周期检查实际采用、人工纠正、耗时与 unknown 成本，连接通过不代表收益。

新工具登记 registry.json：维护源、固定动作、许可、版本锁、依赖、恢复和输入输出边界。新调用方登记 workflows.json，并验证代表性真实材料、原路径对照、错误回退、授权/隐私、产物去向和使用记录；未通过前保持可选建议。周研究可合并轻量检查，不因安装本包创建调度；频率调整仍由宿主和用户决定。

研究正文、模型推理输入、媒体、实验收据及账号保存在包外。公开版没有私人来源停用决定、连接状态、主机路径或旧路径联接。旧 Research helper 保持兼容；新工具优先在独立 Tools home 维护，不要求迁移历史证据。

FLUX klein和CPU抠图维护组件随包保存固定版本与显式入口，权重与运行环境不附带。先准备外部Tools home，再自行配置验证；私人配对实验不包含在本版本。

## 可选研究、反馈与检查工具

- [知识复利核心](integrations/knowledge-feedback/README.md)：宿主隔离的查阅观察、语义增量和显式保留策略；缺失时不影响普通查询。
- [B站采集](integrations/bilibili-capture/README.md)：匿名字幕、稀疏画面和按需音轨；ASR、MCP 和模型分别配置。
- [离线排盘](integrations/metaphysics-charting/README.md)：固定引擎、明确口径与 SVG；源码恢复到新外部目录，PNG 可选。
- [协作检查](integrations/collaboration-checks/README.md)：提交信息、直接父仓指针和只读协作诊断。
- [MCP 恢复](integrations/mcp/demand/README.md)：已知版本的原生入口与知乎传输恢复，按需显式执行。

安装只复制版本化源码。以上能力均不自动启动、注册服务、下载模型或启用账号；真实输入与接收方验证另行完成。

统一入口示例：`python toolbox.py request --workflow knowledge-feedback --tool knowledge-feedback --action health` 只查看计划；`run` 才执行明确动作。排盘计算还须传入 `-- --chart-home <已恢复的外部目录>`；B站画面命令为 `frames`。也可直接按工具内 README 使用。

[建包顺序与双层校验](docs/packaging-integrity.md)

[2.1.0 变更与升级恢复](docs/release-2.1.0.md)

[2.2.0 Git 范围预检与升级恢复](docs/release-2.2.0.md) · [git-scope](integrations/git-scope/README.md)

当前版本共 **20 项工具、17 条可选工作流**。新增 [Git范围预检](integrations/git-scope/README.md)、[精灵图离线检查](integrations/sprite-diagnostics/README.md)、[Demo参数与音频配套](integrations/demo-support/README.md)。

## 2.3.0 文案与客户端维护

新增[可审核文案候选](integrations/copy-polish/README.md)与[图片上下文预算](integrations/codex-context-budget/README.md)。前者支持离线核对与接收方显式配置的Gemini兼容服务；后者只在明确选择的客户端home预览／安装并由用户审查信任。安装本包不调用模型、不提供账号、不激活钩子。

本包health --integrity只核工程来源与文件库存，不证明provider连通、运行时效果或业务质量。使用范围、升级恢复和验证见[2.3.0](docs/release-2.3.0.md)。原17项工具逐字段保留，旧workflow只在三个明确消费入口追加copy-polish，没有替换原默认路径。
