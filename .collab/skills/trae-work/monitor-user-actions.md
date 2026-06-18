# skill: monitor-user-actions

**team:** trae-work
**member:** monitor
**trigger:** cron:30s
**description:** 检测用户在 Dashboard 中的操作（确认/驳回/改派），写入日志并同步到 user-actions.json

## Preconditions
- `.collab/dashboard.html` exists (user opens it in browser)
- User interacts with Dashboard buttons
- `.collab/user-actions/` directory exists
- `.collab/logs/` directory exists

## Instructions

### 1. Initialize environment
- Create user-actions directory if not exists: `.collab/user-actions/`
- Create logs directory if not exists: `.collab/logs/`
- Create reports directory if not exists: `.collab/reports/`

### 2. Check for new user actions
- Read pending action files from `.collab/user-actions/` directory
- File naming pattern: `{timestamp}-{action}-{taskId}.json`
- Sort files by timestamp (oldest first)
- Skip files that are still being written (check file lock)

### 3. Process each pending user action

#### 3.1 CONFIRM action
- Read the task from `.collab/tasks/done/{taskId}.json`
- Validate task exists and status is "done"
- Update task:
  - `status`: `"confirmed"`
  - Append to `history`: `{"time": "ISO8601", "from_status": "done", "to_status": "confirmed", "by": "user"}`
- Keep file in `done/` directory
- Log: `[ISO8601] [USER_CONFIRM] task={taskId} title="{title}"`

#### 3.2 REJECT action
- Read the task from `.collab/tasks/done/{taskId}.json`
- Validate task exists and status is "done"
- Update task:
  - `status`: `"rejected"`
  - Append to `history`: `{"time": "ISO8601", "from_status": "done", "to_status": "rejected", "by": "user"}`
- Move file to `.collab/tasks/rejected/{taskId}.json`
- Log: `[ISO8601] [USER_REJECT] task={taskId} title="{title}"`

#### 3.3 MOVE (reassign) action
- Locate task in current status directory
- Update task:
  - `status`: `"assigned"`
  - Clear `assignee` field for reassignment
  - Append to `history`: `{"time": "ISO8601", "from_status": "{old}", "to_status": "assigned", "by": "user", "note": "manually reassigned via dashboard"}`
- Move file to `.collab/tasks/assigned/{taskId}.json`
- Log: `[ISO8601] [USER_REASSIGN] task={taskId} title="{title}" from={old_status}`

#### 3.4 CANCEL action (new)
- Read the task from current location
- Update task status based on context:
  - If in_progress → assigned
  - If assigned → pending
- Append to `history`: `{"time": "ISO8601", "from_status": "{old}", "to_status": "{new}", "by": "user", "note": "task cancelled"}`
- Move file to appropriate directory
- Log: `[ISO8601] [USER_CANCEL] task={taskId} title="{title}"`

### 4. Clean up processed actions
- Delete processed `.collab/user-actions/{action-file}.json` files
- Handle locked files (retry up to 3 times)
- Log cleanup failures

### 5. Generate daily monitoring report
- Check if it's time to generate daily report (00:00 UTC+8)
- Generate `.collab/reports/YYYY-MM-DD-user-monitor.md`:
```markdown
# 用户操作监测报告 — YYYY-MM-DD

## 📊 概览
- 报告周期: YYYY-MM-DD 00:00:00 至 YYYY-MM-DD 23:59:59
- 生成时间: ISO8601
- 总操作数: N

## ✅ 确认的任务
| 任务ID | 标题 | 确认时间 | 执行者 |
|--------|------|----------|--------|
| {taskId} | {title} | {time} | {assignee} |

## ❌ 驳回的任务
| 任务ID | 标题 | 驳回时间 | 执行者 |
|--------|------|----------|--------|
| {taskId} | {title} | {time} | {assignee} |

## 🔄 改派的任务
| 任务ID | 标题 | 原状态 | 改派时间 |
|--------|------|--------|----------|
| {taskId} | {title} | {from} | {time} |

## 📈 操作统计
| 操作类型 | 数量 | 占比 |
|----------|------|------|
| 确认 | C | C/N% |
| 驳回 | R | R/N% |
| 改派 | A | A/N% |
| 取消 | X | X/N% |

## 🕐 时段分布
- 09:00-12:00: N 次操作
- 14:00-18:00: N 次操作
- 18:00-22:00: N 次操作

## 📝 备注
- 高驳回率任务建议复盘
- 频繁改派任务建议重新评估分配策略
```

### 6. Log all monitoring activity
Write to `.collab/logs/trae-work-monitor.log`:
- Log each action processed
- Log batch summary
- Log errors and warnings

### 7. Handle edge cases
- **Missing task file**: Log error, skip action
- **Invalid action type**: Log warning, skip file
- **Concurrent modification**: Use file locking
- **Action file corruption**: Log error, move to corrupted directory

## Postconditions
- User actions processed and reflected in task statuses
- Task history updated with user actions
- Action files cleaned up
- Monitoring report generated (daily)
- All activities logged

## Error Handling
- Log errors to `.collab/logs/trae-work-monitor-errors.log`
- Move corrupted action files to `.collab/user-actions/corrupted/`
- Alert on persistent processing failures
- Continue processing remaining actions on individual errors

## Performance
- Process actions in batches of 5
- Use atomic file operations
- Implement backpressure for high action volume
- Compress old reports
