---
name: task-bootstrap
description: 初始化“主管–员工任务制”项目骨架（文件系统状态机、v2 七态 DAG 校验脚本 manage_tasks.py、总控快照模板、ADR 模板、L3 发布/变更计划模板与示范任务卡）。适用于研发、运营活动、市场战役、产品发布、内容专项、系统迁移等任意跨周多线项目。当用户要求搭建多 Agent 任务治理底座、初始化任务看板或冷启动大项目协作结构时使用。
---

# 任务治理项目冷启动（Task Bootstrap）

本 Skill 用于在一个目标项目工作区中，落地零依赖的“主管–员工任务制”文件系统状态机与校验脚本——**不限于研发代码项目**，同样适用于大型运营、市场、内容、产品发布或跨部门专项。

## 适用性检查（先防过度设计）

初始化前先判断项目是否真的需要重治理：
- **适用**：跨周、多线并行、多角色/多文档协同、或涉及对外发布/资金预算/线上数据等高出错代价的复杂项目（如大促运营活动、全渠道营销战役、大型内容矩阵、产品大版本发布、系统架构迁移）。
- **不适用**：1–2 天能闭环的小任务、单文件/单篇文档修改、探索性头脑风暴。若明显偏小，先提醒用户是否改用轻量清单，不要强行铺设重目录。

## 执行步骤

### 1. 确认最小初始化参数

若用户尚未指定，直接结合项目类型采用合理默认值并在完成后说明，无需反复追问：
- `project_name`：项目名称（默认取当前目录名）
- `task_prefix`：任务编号前缀，2–10 位大写字母/数字（默认 `TASK`，例如运营用 `OPS`、市场用 `MKT`、内容用 `CNT`、迁移用 `MIG`）
- `goal`：一句话核心目标与显式排除范围
- `phases`：项目阶段白名单（默认通用 6 阶段：
  `["P1 调研与基线", "P2 方案与契约", "P3 核心执行", "P4 联调与预演", "P5 发布与观察", "P6 复盘与收尾"]`；也可按业务自定义，例如运营活动可设为 `["P1 策略与立项", "P2 方案与物料", "P3 渠道与排期", "P4 预热与灰测", "P5 正式投放与监控", "P6 复盘与结项"]`）

### 2. 复制并实例化骨架文件

本 Skill 同目录下的 `assets/` 包含全部零依赖模板与脚本（相对于本 `SKILL.md` 路径）：
- `assets/manage_tasks.py` → 复制到 `<workspace>/scripts/manage_tasks.py`
- `assets/project.json.tmpl` → 写入 `<workspace>/tasks/project.json`（替换 `project_name`、`task_prefix`、`goal`、`phases`）
- `assets/scheduling.json.tmpl` → 写入 `<workspace>/tasks/scheduling.json`
- `assets/00-项目任务总控.md.tmpl` → 写入 `<workspace>/00-项目任务总控.md`
- `assets/adr-template.md` → 复制到 `<workspace>/tasks/设计决策记录模板.md`
- `assets/change-plan-template.md` → 复制到 `<workspace>/tasks/高风险发布变更计划模板.md`
- `assets/example-task/` → 按 `task_prefix` 实例化为 `<workspace>/tasks/<PREFIX>-001/`（含 `task.json` 与 `progress.md`）

若目标工作区已存在同名文件（尤其是 `AGENTS.md` 或已有 `tasks/`），**禁止粗暴覆盖**，先检查内容并与用户确认合并方式。若目标项目同时需要给未装本插件的其他 Agent 工具（如 Codex / Claude Code）协作，可将精简版协作红线补充写入 `<workspace>/AGENTS.md`（控制在 100 行以内）。

若项目属于数据库迁移、实时链路等工程场景，可按需参考 `assets/migration-domain-rules.md` 将适用条目补充进项目 `AGENTS.md`；非研发项目无需引入该文件。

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
1. 新建文件与目录结构（含 `logs/` 与 `.artifacts/` 的职责约定：历史流水按月滚存、大体积素材/原始数据/对账切片不混入 `tasks/`）；
2. 已配置的 `task_prefix`、阶段白名单与七态模型（`待开始 / 进行中 / 待主管复核 / 已上线观察 / 阻塞 / 已完成 / 暂缓`）；
3. 接下来即可直接使用 `coordinator-review` 拆解首批任务卡，或派发员工会话结合 `worker-delivery` 执行。
