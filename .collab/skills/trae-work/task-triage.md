# skill: task-triage

**team:** trae-work
**member:** task-triager
**trigger:** cron:5min
**description:** 扫描 pending 任务，根据团队能力、负载和优先级进行智能初分配

## Preconditions
- `.collab/teams.json` exists and is valid
- `.collab/mcp-registry.json` exists
- `.collab/logs/` directory exists
- `.collab/tasks/pending/` directory exists

## Instructions

### 1. Initialize environment
- Create logs directory if not exists: `.collab/logs/`
- Create preassigned directory if not exists: `.collab/tasks/preassigned/`

### 2. Scan pending tasks
Read all JSON files in `.collab/tasks/pending/`. 
- Skip `TASK_TEMPLATE.json`
- Skip files with invalid JSON format
- Record skipped files in error log

### 3. For each pending task:
#### 3.1 Parse and validate task
- Parse the task JSON
- Validate required fields: `id`, `title`, `status`, `priority`, `author`, `created`
- If validation fails, move to `.collab/tasks/invalid/` with error note

#### 3.2 Analyze task characteristics
- Extract `tags` and `description` fields
- Identify task type, complexity, and required skills
- Determine priority level (P1-P4)

#### 3.3 Match against team capabilities
Use enhanced tag matching rules:
| Tag/Keyword | Target Member | Confidence |
|-------------|---------------|------------|
| frontend, ui, 小程序, web, h5 | trae:ui-dev | high |
| backend, api, logic, 数据库, server | claude:backend-dev | high |
| report, 汇报, 总结, summary | workbuddy:summarizer | high |
| git, merge, branch, repo | trae:git-mgr | high |
| obsidian, 知识库, 文档, 笔记 | trae-work:obsidian-keeper | high |
| auth, login, 用户, 权限 | claude:backend-dev | medium |
| design, 设计, 样式, css | trae:ui-dev | medium |
| cron, schedule, 定时 | trae-work:cron-runner | high |
| monitor, 监控, 日志 | trae-work:monitor | high |
| dashboard, ui-panel | trae-work:dashboard-updater | medium |
| default / unclear | claude:architect | - |

#### 3.4 Check current member load
For each candidate member:
- Count active tasks from `.collab/logs/{team}-{member}.log`
- Count lines matching `TASK_START` or `TASK_ASSIGN` minus `TASK_DONE`
- Consider priority weight: P1 tasks count as 2x load
- Prefer members with lower load

#### 3.5 Apply priority-based routing
- P1 tasks: Assign to most available skilled member immediately
- P2 tasks: Balance load across qualified members
- P3/P4 tasks: Batch process, consider queue depth

### 4. Update task metadata
Update the task JSON with:
```json
{
  "assignee": { "team": "matched-team", "member": "matched-member" },
  "reviewer": { "team": "claude", "member": "reviewer" },
  "status": "preassigned",
  "assigned_at": "ISO8601",
  "assigned_by": "trae-work:task-triager",
  "history": [
    { "time": "ISO8601", "from_status": "pending", "to_status": "preassigned", "by": "trae-work:task-triager" }
  ]
}
```

### 5. Move task to preassigned
- Write updated task to `.collab/tasks/preassigned/{id}.json.tmp`
- Rename temp file to `.collab/tasks/preassigned/{id}.json`
- Delete original from `pending/`
- Handle file operations atomically to prevent data loss

### 6. Log assignment details
Append detailed log to `.collab/logs/trae-work-task-triager.log`:
```
[ISO8601] [TASK_ASSIGN] task={id} title="{title}" target={team}:{member} priority=P{priority} load={load} confidence={confidence}
```

### 7. Generate assignment summary
Every 10 tasks or at end of batch, write summary:
```
[ISO8601] [BATCH_SUMMARY] processed=N assigned=M skipped=K time=Xms
```

### 8. Update skills/registry.json
If this is the first run, ensure registry entry exists:
```json
"trae-work": { "task-triage": "trae-work/task-triage.md" }
```

### 9. Handle edge cases
- **Unassigned tasks**: Log warning and escalate to claude:architect
- **High-priority backlog**: Trigger immediate reassessment
- **Member overload**: Skip and try next qualified member
- **Network/IO errors**: Retry up to 3 times with backoff

## Postconditions
- All valid pending tasks moved to `preassigned/`
- Each task has `assignee`, `reviewer`, and `assigned_at` set
- Task history updated with assignment record
- Detailed logs written to triager log file
- Batch summary generated

## Error Handling
- Log errors to `.collab/logs/trae-work-task-triager-errors.log`
- Invalid tasks moved to `tasks/invalid/` with error details
- Notify monitoring system on persistent failures

## Performance
- Process tasks in batches of 10 for efficiency
- Use async file operations where possible
- Maintain in-memory load cache to reduce I/O
