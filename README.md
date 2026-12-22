# 主管–员工任务制协作插件（`task-governance`）

面向**跨周、多线并行、出错代价高**的各类复杂项目——**不局限于写代码**，同样适用于**运营活动、市场战役、产品发布、内容矩阵、合规专项、系统迁移**等场景——提供一套零外部依赖、抗会话中断、反幻觉验收的多 Agent 协作底座。

> **劝退说明**：如果你在做 1–2 天能闭环的小任务、单篇文档/单文件修改或探索性头脑风暴，**不要启用这套重型流程**，直接普通对话效率更高。本插件的高 ROI 场景是长周期、多角色/多线并行、涉及对外发布/资金预算/线上数据等高出错代价的复杂项目。

---

## 一、AI 一键安装指引（推荐）

直接把下面对应你所用 AI 工具的提示词复制发给你的 AI 助手，即可自动完成安装。

### 1. Antigravity 用户（完整 Plugin 安装：含 Rule + 3 个 Skill）

把下面这段话直接发给 Antigravity：

> 请帮我安装 `task-governance` 插件：将仓库 `https://github.com/jweicai/task-governance.git` 克隆到 `~/.gemini/config/plugins/task-governance`（Windows 为 `%USERPROFILE%\.gemini\config\plugins\task-governance`；如果目录已存在则执行 `git pull` 更新），然后确认 `plugin.json`、3 个 skills（`task-bootstrap`、`coordinator-review`、`worker-delivery`）和 `rules/AGENTS.md` 完整可用，并告诉我如何在插件页确认启用状态。

### 2. Codex / Claude Code / 其他通用 Agent 用户（Skill 安装）

把下面这段话直接发给你的 AI 助手：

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

## 三、安装好之后怎么用（4 步速查）

无论你做的是**运营大促、市场发版、内容专项还是研发迁移**，日常都按以下 4 步运转：

### 第 1 步：冷启动初始化（项目 Day 1 做一次）

打开你的项目工作区，新建一个**主管会话**，直接说：

- **运营/市场示例**：
  > 用主管–员工任务制帮我初始化这个项目的任务治理骨架。任务前缀用 `OPS`，核心目标是完成 Q2 大促全渠道运营落地，阶段按“策略立项 → 方案与物料 → 渠道与排期 → 预热灰测 → 正式投放观察 → 复盘结项”配置，明确排除海外渠道。
- **研发/迁移示例**：
  > 用主管–员工任务制帮我初始化这个项目的任务治理骨架。任务前缀用 `MIG`，核心目标是完成核心库向 Doris 迁移，明确排除历史归档库。

Agent 会自动建好 `00-项目任务总控.md`、`scripts/manage_tasks.py`、`tasks/` 骨架与示范卡，并生成只读看板 `tasks/README.md`。

### 第 2 步：主管拆卡与划定边界

在主管会话里继续说：

> 作为主管，根据当前项目范围拆解首批任务卡，明确每张卡的 `risk_tier`（L1/L2/L3）、前置依赖和 `change_boundary`（共享文档/物料/代码边界），写完后跑 `python3 scripts/manage_tasks.py` 刷新看板。

打开 `tasks/README.md`，即可看到所有**“可立即推进（依赖已满足）”**的任务。

### 第 3 步：开启多 Agent 并行执行（两种方式）

> **Antigravity 重要说明**：普通会话之间不支持跨会话直接发消息，也不能从普通会话自动新建外部独立会话。所有状态与回执均通过工作区**共享文件**（`task.json`、`receipt.json`、`validation.md`）交接。

- **方式 A（推荐，多个可见 Agent 协作）**：直接在输入框使用 **`/teamwork`** 命令开启多 Agent 协作模式，由主管拆任务并派发给多个可见的协作成员并行推进，各成员按 `worker-delivery` 在各自 `change_boundary` 内交付并把回执落盘到 `tasks/<TASK_ID>/receipt.json`。
- **方式 B（手动多会话 + 共享文件交接）**：由你手动新开独立会话（或在单会话中逐卡推进），发给它一句：

> 作为员工推进 `OPS-002`。先读 `tasks/OPS-002/task.json` 和 `progress.md`，严格在 `change_boundary` 内产出方案/物料并完成自检，把证据写进 `validation.md`、更新 `task.json` 为 `待主管复核`、跑通 `python3 scripts/manage_tasks.py`，并把标准化精简 JSON 回执写入 `tasks/OPS-002/receipt.json`。

### 第 4 步：主管按 L1 / L2 / L3 分级复核

在 `/teamwork` 协作中由主管直接复核，或回到你的主管会话说一句（主管会自动读取共享目录里的 `tasks/README.md` 与 `tasks/*/receipt.json`，无需手动复制粘贴大段聊天记录）：

> 作为主管读取当前共享文件与 `待主管复核` 任务的 `receipt.json`，按 L1/L2/L3 风险级别检查证据，给出通过、打回或转入 `已上线观察` 的结论，并刷新看板。

- **L1（低风险）**：调研盘点、文档/文案初稿、素材整理、本地自测 → 脚本/清单自验通过即放行，不逐批卡审。
- **L2（中风险）**：内部定稿、公共模板/主口径/契约修改、预发布/灰测 → 抽查口径一致性、版本号与短窗验证。
- **L3（高风险）**：全量对外发布/推送、大额预算/权益发放、不可逆删改、生产切流/停服 → 强制独立复核 `change-plan.md` 与回退止损预案，**必须停下来等待人类显式授权**。
- **已上线/已发布待观察**：置为 **`已上线观察`**（不占 `待主管复核` 队列），等业务验收、投放数据收口或自然窗口到期后再结项。

---

## 四、多领域映射参考（不限于 Code）

| 核心机制 | 研发 / 系统迁移项目 | 运营活动 / 市场战役 / 内容专项 |
|---|---|---|
| **任务编号前缀** | `MIG` / `SYS` / `DEV` | `OPS` / `MKT` / `CNT` |
| **共享边界（`change_boundary`）** | 公共代码文件、表结构契约、共享接口 | 主视觉/主口径文档、活动总排期表、预算总表、公用落地页 |
| **L1 低风险** | 只读盘点、单测、已授权批次幂等导数 | 竞品调研、文案初稿、素材归类、已获批排期内的常规日更 |
| **L2 中风险** | 测试环境发布、影子双写、接口契约变更 | 内部评审定稿、小范围灰测/定向试投、公用模板修改 |
| **L3 高风险** | 生产切流、删表、停旧作业、删队列 | 全量对外推送/发版、大额预算/优惠券发放、不可逆下架/停活动 |
| **外部资源限流** | 数据库连接数、查询超时、每区单流水线 | 渠道触达频控、单日预算上限、第三方 API 配额 |
| **反口头完成证据（`evidence`）** | 单测报告、双端对账、节点清理回执 | 评审定稿记录、灰测转化数据、法务/品牌合规签字、投放复盘表 |

---

## 五、行业实战手册示例

- **跨境电商运营**：[亚马逊 / 速卖通运营「主管–员工任务制」实战使用手册](examples/amazon-aliexpress-ops-guide.md)（含大促备战、新品冷启动、促销防叠加与广告预算熔断 L1/L2/L3 范例）

---

## 六、包含内容

```text
task-governance/
├── plugin.json                            # Antigravity 插件清单
├── rules/AGENTS.md                        # 通用常驻协作红线（启用插件后默认生效）
├── examples/
│   └── amazon-aliexpress-ops-guide.md     # 亚马逊 / 速卖通运营实战使用手册
└── skills/
    ├── task-bootstrap/                    # 冷启动：按项目类型初始化目录骨架、模板与校验脚本
    │   ├── SKILL.md
    │   └── assets/
    │       ├── manage_tasks.py            # v2 七态 DAG 校验 + 反口头完成锁 + 看板渲染器
    │       ├── project.json.tmpl          # 项目配置（自定义前缀、阶段白名单、防膨胀阈值）
    │       ├── scheduling.json.tmpl       # 调度与双轨并发策略模板
    │       ├── 00-项目任务总控.md.tmpl     # ≤200 行当前态快照模板
    │       ├── adr-template.md            # 可审计设计决策记录模板（不记思维链）
    │       ├── change-plan-template.md    # L3 高风险发布/变更计划模板
    │       ├── migration-domain-rules.md  # 可选领域参考：数据库与实时链路迁移
    │       └── example-task/              # 示范任务卡（task.json + progress.md）
    ├── coordinator-review/SKILL.md        # 主管工作流：战役拆卡、L1/L2/L3 分级复核、防膨胀滚存
    └── worker-delivery/SKILL.md           # 员工工作流：边界自查、分离式留证、本地硬锁、精简 JSON 回执
```

每次更新 `task.json` 或 `progress.md` 后，在项目根目录运行：

```bash
python3 scripts/manage_tasks.py
```

脚本仅依赖 Python 3 标准库，自动完成 ID 校验、阶段白名单检查、DAG 环检测、**反口头完成硬锁**、防膨胀与废弃词提醒，并重新渲染 `tasks/README.md` 与单卡 `README.md`。
