# skill: dashboard-incremental

**team:** trae-work
**member:** dashboard-updater
**trigger:** cron:1min
**description:** 扫描任务状态变化，增量更新 dashboard-data.js 的计数器、进度条和活动日志

## Preconditions
- `.collab/dashboard-data.js` exists
- Task files exist in `.collab/tasks/` subdirectories
- `.collab/logs/` directory exists

## Instructions

### 1. Initialize environment
- Create logs directory if not exists: `.collab/logs/`
- Create user-actions directory if not exists: `.collab/user-actions/`

### 2. Read current dashboard-data.js
- Parse the `DASHBOARD_DATA` object from `.collab/dashboard-data.js`
- Handle missing file gracefully (create default structure)
- Store previous state for change detection

### 3. Scan all task directories
- Read all JSON files from `.collab/tasks/{pending,preassigned,assigned,in_progress,done,rejected}/`
- Skip `TASK_TEMPLATE.json` and temp files (*.tmp)
- Validate JSON format, skip invalid files
- Track last modified times for incremental updates

### 4. Update summary counts
Count tasks per status:
```json
{
  "pending": count,
  "preassigned": count,
  "assigned": count,
  "in_progress": count,
  "done": count,
  "rejected": count
}
```

### 5. Build tasks array
For each valid task file, extract:
```json
{
  "id": "task-id",
  "title": "任务标题",
  "status": "current-status",
  "priority": 1-4,
  "assignee": { "team": "team", "member": "member" },
  "deadline": "ISO8601",
  "created": "ISO8601",
  "tags": ["tag1", "tag2"]
}
```

### 6. Calculate member loads
Read all `.collab/logs/{team}-{member}.log` files:
- Count `TASK_START` or `TASK_ASSIGN` entries (active tasks)
- Subtract `TASK_DONE` entries (completed tasks)
- Apply priority weighting: P1 tasks = 2x weight
- Handle missing log files gracefully

### 7. Compile recent activity
- Read last 100 lines from all `.collab/logs/*.log` files
- Parse log entries into structured format:
  ```json
  { "time": "ISO8601", "team": "team", "member": "member", "action": "ACTION_TYPE", "task": "task-id" }
  ```
- Filter out noise entries (e.g., DEBUG logs)
- Sort by time descending, keep top 100

### 8. Process user actions
- Read pending action files from `.collab/user-actions/`
- Parse each action file: `{timestamp}-{action}-{taskId}.json`
- Merge valid user actions into recent_activity
- Mark processed files for cleanup

### 9. Preserve plantuml_sm
Keep the existing `plantuml_sm` field unchanged (only Claude updates this).
If missing, use default empty state.

### 10. Detect changes
Compare current state with previous state:
- Check summary count differences
- Check task list differences (using task IDs)
- Check member load differences
- Check activity timestamp differences

### 11. Write dashboard-data.js (only if changes detected)
- Write to temp file: `.collab/dashboard-data.js.tmp`
- Format JSON with proper indentation
- Validate syntax before final write
- Rename temp file to `.collab/dashboard-data.js`
- Update `generated` timestamp and `generated_by` field

### 12. Clean up processed user actions
- Delete processed action files from `.collab/user-actions/`
- Handle locked files gracefully (retry later)

### 13. Log update details
Write to `.collab/logs/trae-work-dashboard-updater.log`:
```
[ISO8601] [DASHBOARD_UPDATE] changes=N pending=O→N assigned=O→N in_progress=O→N done=O→N rejected=O→N tasks_total=N members=N activity=N duration=Xms
```
- Only log when changes were detected
- Include performance metrics

### 14. Handle edge cases
- **Missing task directories**: Create on-demand
- **Corrupt JSON files**: Log error, skip file
- **Concurrent updates**: Use file locking or atomic writes
- **High load periods**: Reduce update frequency temporarily

## Postconditions
- dashboard-data.js reflects current task state
- Counters, member loads, and activity feed are up-to-date
- Only updated when actual changes detected
- User actions processed and cleaned up

## Error Handling
- Log errors to `.collab/logs/trae-work-dashboard-updater-errors.log`
- Continue processing on individual file errors
- Alert on persistent failures

## Performance
- Use incremental scanning (only check modified files)
- Batch file reads for efficiency
- Limit activity history to 100 entries
- Skip processing if no changes detected
