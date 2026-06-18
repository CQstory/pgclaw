# skill: report-generate

**team:** workbuddy
**member:** summarizer
**trigger:** user-request | cron:daily
**description:** 汇总生成日报/周报/里程碑报告

## Preconditions
- Task data and logs exist in `.collab/`
- MCP tools for QQ/微信/飞书 are available (for distribution)

## Instructions

### 1. Determine report type
- `daily`: last 24 hours
- `weekly`: last 7 days
- `milestone`: user-specified range
- Default: daily at 18:00

### 2. Collect data
Scan:
- Task status changes from `.collab/logs/*.log` in the time range
- User confirmations/rejections from `.collab/logs/trae-work-monitor.log`
- Member activity counts per team from all logs

### 3. Generate report
Write to `.collab/reports/YYYY-MM-DD-{type}-report.md`:

```markdown
# {type}报告 — {date_range}

## 总体进度
- 完成任务: {done_count}
- 确认任务: {confirmed_count}
- 驳回任务: {rejected_count}
- 进行中: {in_progress_count}

## 各团队产出
| 团队 | 完成任务 | 进行中 | 活跃成员 |
|------|---------|--------|---------|
| Claude | N | N | ... |
| Trae | N | N | ... |
| Trae Work | N | N | ... |
| WorkBuddy | N | N | ... |

## 用户决策
- {decision_1}
- {decision_2}

## 待关注
- 高优先级阻塞任务: {blocked_list}
- 逾期任务: {overdue_list}

## 下阶段计划
- {next_steps}
```

### 4. Publish to shared
Copy report to `.collab/skills/shared/` if useful for other assistants.

### 5. Log generation
Write to `.collab/logs/workbuddy-summarizer.log`:
```
[ISO8601] [REPORT_GEN] type={type} file=YYYY-MM-DD-{type}-report.md
```

## Postconditions
- Report file exists in `.collab/reports/`
