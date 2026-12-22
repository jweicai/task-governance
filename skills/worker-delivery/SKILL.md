---
name: worker-delivery
description: 员工 Agent（独立任务执行者）工作流：在既定目录与代码边界内闭环完成调查、设计、开发、隔离验证、证据落盘、运行本地校验锁，并向主管输出标准化精简 JSON 回执。当用户或主管派发具体编号任务卡要求执行、留证、交接或提交复核时使用。
---

# 员工执行与标准化交付（Worker Delivery）

本 Skill 定义员工 Agent 的数据面执行纪律：**严守边界、证据说话、不越权自批、精简回报**。

## 执行步骤

### 1. 开工核对四件事

开始任务前，先读取本任务目录 `tasks/<TASK_ID>/` 下的 `task.json` 与 `progress.md`，并确认：
1. **代码/配置边界（`change_boundary`）**：只修改分配给本任务的文件与分支/工作树，绝不顺手修改公共总控文件或其他并行任务的产物。
2. **风险级别（`risk_tier`）**：确认本任务属于 `L1`、`L2` 还是 `L3`；如涉及 L3 生产变更且尚未获人类显式授权，只产出方案与预检证据，严禁越权执行生产操作。
3. **前置依赖**：确认依赖项已满足；若存在真实外部阻塞，记录准确阻断原因并更新为 `阻塞`，不伪造前提绕过。
4. **登记开工**：实际开始执行后再把 `task.json` 置为 `进行中` 并填写 `owner`，未实际开工不标 `进行中`。

### 2. 分离式文档沉淀（不把大方案塞进 task.json）

按产物类型各归其位，放进 `tasks/<TASK_ID>/`：
- `design.md`：改造方案与可审计设计决策记录（ADR，**不写模型原始思维链**，只写决策、备选方案、选择依据、证据路径与复核条件）。
- `validation.md`：本地/隔离验证、对账与基准测试证据（写清计时边界、样本范围、已知未覆盖项，避免把写盘耗时混入吞吐指标）。
- `change-plan.md`（L3 必备）：目标对象、操作前指纹、步骤、回退路径、观察窗口与授权依据。
- `progress.md`：顶部维护 15 行以内的“当前态摘要”，下方记录关键节点与交接说明；超过 25 KB 时将旧段落滚存至本目录 `history/YYYY-MM.md`。
- 大体积原始导出或对账切片写入 `.artifacts/<TASK_ID>/`，不要直接堆进 `tasks/<TASK_ID>/`。

### 3. 反口头完成自检与本地硬锁

准备提交复核前，逐条自查：
- 严格区分六层验收：代码写完 ≠ 单测通过 ≠ 发布存活 ≠ 业务验收通过 ≠ 下线清理完成。**绝不自批“业务验收通过”**。
- 更新 `task.json` 的 `evidence`（确保每个相对路径文件真实存在）、`updated_at`、`next_action`，并将 `status` 更新为 **`待主管复核`**（不要自行改为 `已完成`，除非属于明确授权的 L1 纯文档/脚本自验闭环且已补齐全部验收字段）。
- 在项目根目录运行确定性校验锁：
  ```bash
  python3 scripts/manage_tasks.py
  ```
  必须确保命令退出码为 `0` 后再提交汇报。

### 4. 输出事件驱动精简 JSON 回执

在阶段完成、发生真实阻塞或任务收尾提交复核时，向主管/用户发送固定结构的精简回执（同一进展只报一次，避免大段流水账）：

```json
{
  "task_id": "TASK-001",
  "risk_tier": "L1 | L2 | L3",
  "event": "stage_done | blocked | ready_for_review | completed",
  "artifact_fingerprint": "git-commit-or-sha256",
  "automated_checks": {
    "manage_tasks": "pass",
    "unit_test": "pass | skipped",
    "naming_check": "pass | n/a"
  },
  "delta_summary": "一句话说明本轮实际产出与验证范围",
  "evidence_paths": [
    "tasks/TASK-001/validation.md"
  ],
  "open_risks": [
    "尚未闭合的边界、待人类授权项或外部阻塞（无则填 []）"
  ],
  "next_action": "明确唯一的下一步"
}
```
