# 主管–员工任务制工程协作插件（`task-governance`）

面向**跨周、多仓库/多服务、直面生产数据与在线流量**的大型工程项目，提供一套零外部依赖、抗会话中断、反幻觉验收的多 Agent 协作底座。

> **劝退说明**：如果你在做 1–2 天能闭环的小功能、单文件修复或探索性 PoC，**不要启用这套重型流程**，直接普通对话效率更高。本插件的高 ROI 场景是长周期、多线并行、出错代价高昂的系统迁移、底座重构或生产变更项目。

---

## 一、AI 一键安装指引（推荐）

直接把下面对应你所用 AI 工具的提示词复制发给你的 AI 助手，即可自动完成安装。

### 1. Antigravity 用户（完整 Plugin 安装：含 Rule + 3 个 Skill）

把下面这段话直接发给 Antigravity：

> 请帮我安装 `task-governance` 插件：将仓库 `https://github.com/jweicai/task-governance.git` 克隆到 `~/.gemini/config/plugins/task-governance`（Windows 为 `%USERPROFILE%\.gemini\config\plugins\task-governance`；如果目录已存在则执行 `git pull` 更新），然后确认 `plugin.json`、3 个 skills（`task-bootstrap`、`coordinator-review`、`worker-delivery`）和 `rules/AGENTS.md` 完整可用，并告诉我如何在插件页确认启用状态。

### 2. Codex / Claude Code / 其他通用 Agent 用户（Skill + Rule 安装）

把下面这段话直接发给你的 AI 编程助手：

> 请帮我从 `https://github.com/jweicai/task-governance.git` 安装 `task-governance` 的三个 Skill：克隆仓库到临时目录后，将 `skills/task-bootstrap`、`skills/coordinator-review`、`skills/worker-delivery` 复制到 `~/.agents/skills/`（如使用 Claude Code 也可复制到 `~/.claude/skills/`），并告知我如何用 `task-bootstrap` 为当前项目初始化任务治理骨架。

---

## 二、手动安装命令

### Antigravity（macOS / Linux）

```bash
mkdir -p ~/.gemini/config/plugins
git clone https://github.com/jweicai/task-governance.git ~/.gemini/config/plugins/task-governance
```

### Antigravity（Windows PowerShell）

```powershell
New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\.gemini\config\plugins" | Out-Null
git clone https://github.com/jweicai/task-governance.git "$env:USERPROFILE\.gemini\config\plugins\task-governance"
```

### 后续更新

```bash
git -C ~/.gemini/config/plugins/task-governance pull --ff-only
```

> 安装后，Antigravity 语言服务器会自动发现该插件并在下一轮生效；如果在桌面端插件列表暂未看到，刷新 UI 或重启桌面端即可。

---

## 三、包含内容

```text
task-governance/
├── plugin.json                        # Antigravity 插件清单
├── rules/AGENTS.md                    # 常驻协作红线（启用插件后默认生效）
└── skills/
    ├── task-bootstrap/                # 冷启动：初始化目录骨架、模板与校验脚本
    │   ├── SKILL.md
    │   └── assets/
    │       ├── manage_tasks.py        # v2 七态 DAG 校验 + 反口头完成锁 + 看板渲染器
    │       ├── project.json.tmpl      # 项目配置（自定义编号前缀、阶段白名单、防膨胀阈值）
    │       ├── scheduling.json.tmpl   # 调度与双轨并发策略模板
    │       ├── 00-项目任务总控.md.tmpl # ≤200 行当前态快照模板
    │       ├── adr-template.md        # 可审计设计决策记录模板（不记思维链）
    │       ├── change-plan-template.md# L3 高风险生产变更计划模板
    │       ├── migration-domain-rules.md # 数据库/实时链路迁移可选参考规则
    │       └── example-task/          # 示范任务卡（task.json + progress.md）
    ├── coordinator-review/SKILL.md    # 主管工作流：战役拆卡、L1/L2/L3 分级复核、防膨胀滚存
    └── worker-delivery/SKILL.md       # 员工工作流：边界自查、分离式留证、本地硬锁、精简 JSON 回执
```

---

## 四、5 分钟快速上手

安装完成后，打开你的目标大项目工作区，按以下三步开跑：

1. **冷启动初始化骨架**
   > 用主管–员工任务制帮我初始化这个项目的任务治理骨架，任务前缀用 `MIG`，项目目标是……
2. **主管拆卡与分级复核**
   > 作为主管拆解首批任务卡，按 L1/L2/L3 风险分级复核当前 `待主管复核` 任务并刷新看板
3. **员工隔离执行与回执**
   > 作为员工推进 `MIG-001`，完成后沉淀 `validation.md`、跑通本地校验锁并给我精简 JSON 回执

每次更新 `task.json` 或 `progress.md` 后，在项目根目录运行：

```bash
python3 scripts/manage_tasks.py
```

脚本仅依赖 Python 3 标准库，自动执行：
- 任务 ID 规范、阶段白名单与七态模型校验（区分短期的 `待主管复核` 与长期稳态 `已上线观察`）
- DAG 依赖存在性与无环检测
- **反口头完成硬锁**：标 `已完成` 必须具备磁盘真实存在的 `evidence`、`verified_at`、`review_note` 且前置依赖/必需子卡已关闭
- 防膨胀提醒（总控行数、`task.json`/`progress.md` 体积、废弃规则词扫描）
- 自动重新渲染全局只读看板 `tasks/README.md` 与各任务只读 `README.md`
