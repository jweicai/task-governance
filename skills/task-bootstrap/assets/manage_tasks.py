#!/usr/bin/env python3
"""校验独立任务卡（v2 七态 + 白名单 + 废弃词 lint + DAG 硬锁）并生成只读任务看板。

零第三方依赖，仅使用 Python 3 标准库；不会执行任何远端操作。
"""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TASKS_DIR = ROOT / 'tasks'
PROJECT_CONFIG_PATH = TASKS_DIR / 'project.json'

STATES = (
    '待开始',
    '进行中',
    '待主管复核',
    '已上线观察',
    '阻塞',
    '已完成',
    '暂缓',
)
RISK_TIERS = ('L1', 'L2', 'L3')
DEFAULT_CONFIG = {
    'project_name': '多 Agent 任务治理项目',
    'task_prefix': 'TASK',
    'goal': '请在 tasks/project.json 中补充本项目核心目标与显式排除范围。',
    'phases': [
        'P1 调研与基线',
        'P2 方案与契约',
        'P3 核心执行',
        'P4 联调与预演',
        'P5 发布与观察',
        'P6 复盘与收尾',
    ],
    'deprecated_terms': [],
    'max_task_json_bytes': 16384,
    'max_progress_bytes': 25600,
    'max_overview_lines': 200,
}


def load_project_config():
    config = dict(DEFAULT_CONFIG)
    if PROJECT_CONFIG_PATH.exists():
        user_cfg = json.loads(PROJECT_CONFIG_PATH.read_text(encoding='utf-8'))
        config.update(user_cfg)
    prefix = config['task_prefix']
    if not re.fullmatch(r'[A-Z][A-Z0-9]{1,9}', prefix):
        raise ValueError(f'tasks/project.json: 无效的 task_prefix: {prefix}')
    return config


def read_tasks(config):
    prefix = config['task_prefix']
    id_pattern = re.compile(rf'{re.escape(prefix)}-\d{{3}}(?:\.\d{{2}})?')
    tasks = []
    for task_file in sorted(TASKS_DIR.glob(f'{prefix}-*/task.json')):
        raw_text = task_file.read_text(encoding='utf-8')
        task = json.loads(raw_text)
        tid = task.get('id')
        if tid != task_file.parent.name:
            raise AssertionError(f'{task_file}: id ({tid}) 与目录名 ({task_file.parent.name}) 不一致')
        if not id_pattern.fullmatch(tid):
            raise AssertionError(f'{task_file}: 无效任务 ID {tid}（期望 {prefix}-NNN 或 {prefix}-NNN.MM）')
        if task.get('status') not in STATES:
            raise AssertionError(f'{task_file}: 无效状态 {task.get("status")}，允许值：{STATES}')
        if task.get('risk_tier', 'L2') not in RISK_TIERS:
            raise AssertionError(f'{task_file}: 无效风险级别 {task.get("risk_tier")}，允许值：{RISK_TIERS}')
        task['_raw_bytes'] = len(raw_text.encode('utf-8'))
        task['_raw_text'] = raw_text
        tasks.append(task)
    return tasks


def validate(tasks, config):
    warnings = []
    by_id = {t['id']: t for t in tasks}
    if len(by_id) != len(tasks):
        raise AssertionError('存在重复任务 ID')

    allowed_phases = set(config.get('phases') or [])
    deprecated_terms = config.get('deprecated_terms') or []
    max_task_bytes = config.get('max_task_json_bytes', 16384)
    max_progress_bytes = config.get('max_progress_bytes', 25600)

    for task in tasks:
        tid = task['id']
        for dep in task.get('dependencies', []):
            if dep not in by_id:
                raise AssertionError(f'{tid}: 依赖不存在 {dep}')
        if task.get('parent_id') and task['parent_id'] not in by_id:
            raise AssertionError(f'{tid}: 父任务不存在 {task["parent_id"]}')
        if allowed_phases and task.get('phase') not in allowed_phases:
            raise AssertionError(
                f'{tid}: 阶段 "{task.get("phase")}" 不在 project.json 白名单中：{sorted(allowed_phases)}'
            )
        if task['status'] == '进行中' and not task.get('owner'):
            raise AssertionError(f'{tid}: 进行中任务缺少负责人 owner')
        if task['status'] == '阻塞' and not task.get('blocker'):
            raise AssertionError(f'{tid}: 阻塞任务缺少具体阻断原因 blocker')
        for field in ('title', 'phase', 'scope', 'acceptance', 'artifacts', 'next_action', 'change_boundary'):
            if not task.get(field):
                raise AssertionError(f'{tid}: 缺少必填字段 {field}')

        for evidence in task.get('evidence', []):
            if not (ROOT / evidence).exists():
                raise AssertionError(f'{tid}: 证据文件不存在 {evidence}')

        if task['status'] == '已完成':
            if not (task.get('evidence') and task.get('verified_at') and task.get('review_note')):
                raise AssertionError(f'{tid}: 状态为已完成，但缺少 evidence / verified_at / review_note')
            unfinished_deps = [d for d in task.get('dependencies', []) if by_id[d]['status'] != '已完成']
            if unfinished_deps:
                raise AssertionError(f'{tid}: 前置依赖尚未完成：{unfinished_deps}')
            for child in task.get('required_children', []):
                if child not in by_id or by_id[child]['status'] != '已完成':
                    raise AssertionError(f'{tid}: 必需子任务未完成 {child}')

        if task['status'] == '已上线观察' and not task.get('evidence'):
            raise AssertionError(f'{tid}: 状态为已上线观察，但缺少发布/验证 evidence')

        progress_path = TASKS_DIR / tid / 'progress.md'
        if not progress_path.exists():
            raise AssertionError(f'{tid}: 缺少独立进度文档 {progress_path.relative_to(ROOT)}')

        # 轻量防膨胀与废弃词提示（Warning，不阻断但持续暴露熵增）
        if task['_raw_bytes'] > max_task_bytes:
            warnings.append(f'{tid}: task.json 体积 {task["_raw_bytes"]}B 超过建议上限 {max_task_bytes}B，请将历史回执移至独立文件')
        prog_bytes = progress_path.stat().st_size
        if prog_bytes > max_progress_bytes:
            warnings.append(f'{tid}: progress.md 体积 {prog_bytes}B 超过建议上限 {max_progress_bytes}B，建议滚存旧段落至 history/')
        if task['status'] != '已完成':
            for term in deprecated_terms:
                if term and term in task['_raw_text']:
                    warnings.append(f'{tid}: task.json 仍包含已废弃规则词 "{term}"')

    # DAG 环检测
    visited, active = set(), set()

    def visit(tid):
        if tid in active:
            raise AssertionError(f'检测到依赖循环：{tid}')
        if tid in visited:
            return
        active.add(tid)
        for dep in by_id[tid].get('dependencies', []):
            visit(dep)
        active.remove(tid)
        visited.add(tid)

    for tid in by_id:
        visit(tid)

    overview_path = ROOT / '00-项目任务总控.md'
    max_overview_lines = config.get('max_overview_lines', 200)
    if overview_path.exists():
        line_count = len(overview_path.read_text(encoding='utf-8').splitlines())
        if line_count > max_overview_lines:
            warnings.append(f'00-项目任务总控.md 当前 {line_count} 行，超过建议上限 {max_overview_lines} 行，建议将历史播报滚存至 logs/')

    return warnings


def _esc(text):
    return str(text).replace('|', r'\|').replace('\n', ' ')


def render(tasks, config):
    by_id = {t['id']: t for t in tasks}
    counts = Counter(t['status'] for t in tasks)
    lines = [
        f"# {config['project_name']} 任务看板",
        '',
        '> 由 `scripts/manage_tasks.py` 自动生成。唯一状态源为各任务目录的 `task.json`，请勿手改本文件。',
        '',
        f"**核心目标**：{config['goal']}",
        '',
        '| 总任务 | ' + ' | '.join(STATES) + ' |',
        '|---:|' + '---:|' * len(STATES),
        f'| {len(tasks)} | ' + ' | '.join(str(counts[s]) for s in STATES) + ' |',
        '',
        '> 完成数量仅代表登记任务卡数量，不代表最终业务目标达成度、工时或整体交付百分比。',
        '',
    ]

    # 重点关注：待主管复核 & 阻塞
    review_queue = [t for t in tasks if t['status'] == '待主管复核']
    blocked_queue = [t for t in tasks if t['status'] == '阻塞']

    lines += ['## 待主管复核队列（短期动作态）', '']
    if review_queue:
        lines += ['| 任务 | 风险 | 负责人 | 下一步 |', '|---|---|---|---|']
        for t in review_queue:
            lines.append(
                f"| [{t['id']} {_esc(t['title'])}]({t['id']}/README.md) | {t.get('risk_tier', 'L2')} | {_esc(t.get('owner') or '未登记')} | {_esc(t['next_action'])} |"
            )
    else:
        lines.append('- 当前无待主管复核任务。')
    lines.append('')

    lines += ['## 当前阻塞项', '']
    if blocked_queue:
        lines += ['| 任务 | 风险 | 负责人 | 阻断原因 | 下一步 |', '|---|---|---|---|---|']
        for t in blocked_queue:
            lines.append(
                f"| [{t['id']} {_esc(t['title'])}]({t['id']}/README.md) | {t.get('risk_tier', 'L2')} | {_esc(t.get('owner') or '未登记')} | {_esc(t.get('blocker', ''))} | {_esc(t['next_action'])} |"
            )
    else:
        lines.append('- 当前全局阻塞为 0。')
    lines.append('')

    lines += ['## 可立即推进（依赖已满足）', '']
    ready_tasks = [
        t for t in tasks
        if t['status'] == '待开始' and all(by_id[d]['status'] == '已完成' for d in t.get('dependencies', []))
    ]
    if ready_tasks:
        for t in ready_tasks:
            lines.append(f"- [{t['id']} {t['title']}]({t['id']}/README.md)（{t.get('risk_tier', 'L2')}）：{t['next_action']}")
    else:
        lines.append('- 当前无新的可领取待开始任务。')
    lines.append('')

    # 按阶段分组展示
    phase_order = list(config.get('phases') or [])
    for t in tasks:
        if t['phase'] not in phase_order:
            phase_order.append(t['phase'])

    for phase in phase_order:
        phase_tasks = [t for t in tasks if t['phase'] == phase]
        if not phase_tasks:
            continue
        lines += [
            f'## {phase}',
            '',
            '| 任务 | 状态 | 风险 | 负责人 | 前置依赖 | 下一步 |',
            '|---|---|---|---|---|---|',
        ]
        for t in phase_tasks:
            deps = '、'.join(t.get('dependencies', [])) or '无'
            owner = t.get('owner') or '待领取'
            lines.append(
                f"| [{t['id']} {_esc(t['title'])}]({t['id']}/README.md) | {t['status']} | {t.get('risk_tier', 'L2')} | {_esc(owner)} | {_esc(deps)} | {_esc(t['next_action'])} |"
            )
        lines.append('')

    (TASKS_DIR / 'README.md').write_text('\n'.join(lines).rstrip() + '\n', encoding='utf-8')

    # 渲染单任务只读 README
    for t in tasks:
        directory = TASKS_DIR / t['id']
        card = [
            f"# {t['id']} {t['title']}",
            '',
            '> 由 `scripts/manage_tasks.py` 从 `task.json` 自动生成，请勿直接修改本文件。',
            '',
            f"- **状态**：{t['status']}",
            f"- **风险级别**：{t.get('risk_tier', 'L2')}",
            f"- **负责人**：{t.get('owner') or '待领取'}",
            f"- **阶段**：{t['phase']}",
            f"- **更新日期**：{t.get('updated_at', '未记录')}",
            f"- **前置依赖**：{'、'.join(t.get('dependencies', [])) or '无'}",
            f"- **修改/交付边界**：{t['change_boundary']}",
            '',
            '## 目标与范围',
            '',
            t['scope'],
            '',
            '## 验收标准',
            '',
        ]
        card += [f'- [ ] {c}' for c in t['acceptance']]
        card += [
            '',
            '> 复选项仅为基线清单；实际逐项结论与运行证据记录在 `progress.md` 或 `validation.md`，不能仅凭勾选宣告完成。',
            '',
            '## 交付物',
            '',
        ]
        card += [f'- {a}' for a in t['artifacts']]
        card += ['', '## 已有输入与证据', '']
        refs = t.get('inputs', []) + t.get('evidence', [])
        if refs:
            card += [f'- [{p}](../../{p})' for p in refs]
        else:
            card.append('- 暂无')
        if t.get('blocker'):
            card += ['', '## 当前阻塞', '', t['blocker']]
        if t.get('review_note'):
            card += ['', '## 复核 / 验收结论', '', t['review_note']]
        card += [
            '',
            '## 下一步',
            '',
            t['next_action'],
            '',
            '## 关联文档',
            '',
            '- [进度与交接](progress.md)',
            '- [状态源文件](task.json)',
            '- [全局看板](../README.md)',
        ]
        (directory / 'README.md').write_text('\n'.join(card).rstrip() + '\n', encoding='utf-8')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='仅校验任务卡，不写入看板或任务 README')
    parser.add_argument('--strict-warnings', action='store_true', help='将防膨胀/废弃词 Warning 视为非零退出错误')
    args = parser.parse_args(argv)

    config = load_project_config()
    tasks = read_tasks(config)
    if not tasks:
        raise AssertionError(f'在 {TASKS_DIR} 下未找到任何 {config["task_prefix"]}-*/task.json')
    warnings = validate(tasks, config)
    if not args.check:
        render(tasks, config)

    counts = dict(Counter(t['status'] for t in tasks))
    print(f'任务校验通过：{len(tasks)} 项；状态：{counts}')
    if warnings:
        print(f'治理提醒（{len(warnings)} 项）：')
        for w in warnings:
            print(f'  - [WARN] {w}')
        if args.strict_warnings:
            sys.exit(2)


if __name__ == '__main__':
    main()
