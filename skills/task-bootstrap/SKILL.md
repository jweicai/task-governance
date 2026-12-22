---
name: task-bootstrap
description: 初始化“主管–员工任务制”项目骨架（文件系统状态机、v2 七态 DAG 校验脚本 manage_tasks.py、总控快照模板、ADR 模板、L3 变更计划模板与示范任务卡）。当用户要求为新项目搭建多 Agent 任务治理底座、初始化任务看板或冷启动大项目协作结构时使用。
---

# 任务治理项目冷启动（Task Bootstrap）

本 Skill 用于在一个目标项目工作区中，落地零依赖的“主管–员工任务制”文件系统状态机与校验脚本。

## 适用性检查（先防过度设计）

初始化前先判断项目是否真的需要重治理：
- **适用**：跨周、多模块/多仓库并行、涉及生产数据/在线流量/高回滚成本的系统迁移或底座重构。
- **不适用**：1–2 天能闭环的小功能、单文件修复、探索性 PoC。若明显偏小，先提醒用户是否改用轻量清单，不要强行铺设重目录。

## 执行步骤

### 1. 确认最小初始化参数

若用户尚未指定，直接采用合理默认值并在完成后说明，无需反复追问：
- `project_name`：项目名称（默认取当前目录名）
- `task_prefix`：任务编号前缀，2–6 位大写字母（默认 `TASK`，例如 `MIG`、`DB`）
- `goal`：一句话核心目标与显式排除范围
- `phases`：项目阶段白名单（默认：
  `["P1 盘点与基线", "P2 底座与契约", "P3 核心改造", "P4 集成与发布", "P5 验收与退出", "P6 下线与结项"]`）

### 2. 复制并实例化骨架文件

本 Skill 同目录下的 `assets/` 包含全部零依赖模板与脚本（相对于本 `SKILL.md` 路径）：
- `assets/manage_tasks.py` → 复制到 `<workspace>/scripts/manage_tasks.py`
- `assets/project.json.tmpl` → 写入 `<workspace>/tasks/project.json`（替换 `project_name`、`task_prefix`、`goal`、`phases`）
- `assets/scheduling.json.tmpl` → 写入 `<workspace>/tasks/scheduling.json`
- `assets/00-项目任务总控.md.tmpl` → 写入 `<workspace>/00-项目任务总控.md`
- `assets/adr-template.md` → 复制到 `<workspace>/tasks/设计决策记录模板.md`
- `assets/change-plan-template.md` → 复制到 `<workspace>/tasks/生产变更计划模板.md`
- `assets/example-task/` → 按 `task_prefix` 实例化为 `<workspace>/tasks/<PREFIX>-001/`（含 `task.json` 与 `progress.md`）

若目标工作区已存在同名文件（尤其是 `AGENTS.md` 或已有 `tasks/`），**禁止粗暴覆盖**，先检查内容并与用户确认合并方式。若目标项目同时需要给其他未装本插件的 Agent 工具（如 Codex / Claude Code）协作，可将精简版协作红线补充写入 `<workspace>/AGENTS.md`（控制在 100 行以内）。

若项目属于数据库迁移、实时链路或生产下线场景，可按需参考 `assets/migration-domain-rules.md` 将适用条目补充进项目 `AGENTS.md`。

### 3. 运行确定性校验锁验证闭环

在目标工作区执行：

```bash
python3 scripts/manage_tasks.py
```

确认脚本零错误退出，成功生成：
- `tasks/README.md`（全局只读看板）
- `tasks/<PREFIX>-001/README.md`（单任务只读视图）

### 4. 输出冷启动交接摘要

向用户列出：
1. 新建文件与目录结构（含 `logs/` 与 `.artifacts/` 的职责约定：历史流水按月滚存、大体积对账产物不混入 `tasks/`）；
2. 已配置的 `task_prefix`、阶段白名单与七态模型（`待开始 / 进行中 / 待主管复核 / 已上线观察 / 阻塞 / 已完成 / 暂缓`）；
3. 接下来即可直接使用 `coordinator-review` 拆解首批任务卡，或派发员工会话结合 `worker-delivery` 执行。
