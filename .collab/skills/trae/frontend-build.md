# skill: frontend-build

**team:** trae
**member:** ui-dev
**trigger:** event:assigned/* with tags=["frontend","ui","mini-program"]
**description:** Receive frontend/mini-program UI development tasks, use browser preview for visual development

## Preconditions
- Task assigned to `trae:ui-dev` in `.collab/tasks/assigned/`
- Trae has WebSearch, agent-browser, and RunCommand tools available

## Instructions

### 1. Scan for assigned UI tasks
Read `.collab/tasks/assigned/` for tasks with:
- `assignee.team` = "trae" AND `assignee.member` = "ui-dev"
- OR `tags` contains "frontend", "ui", or "mini-program"

### 2. Claim task
For each found task:
1. Move from `.collab/tasks/assigned/{id}.json` to `.collab/tasks/in_progress/{id}.json`
2. Update `status` to `"in_progress"`
3. Append to `history`: `{"time": "ISO8601", "from_status": "assigned", "to_status": "in_progress", "by": "trae:ui-dev"}`
4. Log: `[ISO8601] [TASK_START] task={id}` to `.collab/logs/trae-ui-dev.log`

### 3. Context check
Before starting development:
- Read task's `context` field for previous findings
- Check `.collab/logs/mcp-trace.log` for related searches
- If Claude has provided architecture decisions -> review them

### 4. Develop UI
For mini-program tasks:
- Create/edit `.wxml`, `.wxss`, `.js`, `.json` files in the project
- Use WebSearch for best practices
- Use agent-browser for visual verification
- Use RunCommand for build/testing commands

For general frontend tasks:
- Create/edit HTML/CSS/JS files
- Use agent-browser for live preview

### 5. Report results to task context
When done or making progress:
- Update task's `context` field with:
  - Files created/modified
  - Screenshot paths (if applicable)
  - Any discoveries or decisions

### 6. Complete task
1. Update `status` to `"done"`
2. Append to `history`: `{"time": "ISO8601", "from_status": "in_progress", "to_status": "done", "by": "trae:ui-dev"}`
3. Move file to `.collab/tasks/done/{id}.json`
4. Log: `[ISO8601] [TASK_DONE] task={id} artifact={file_list}`

### 7. Report MCP usage
Log any MCP tool calls to `.collab/logs/mcp-trace.log`:
```
[ISO8601] [trae:ui-dev] WebSearch: "query" -> N results
[ISO8601] [trae:ui-dev] agent-browser: file=path -> status
```

## Postconditions
- UI task completed, files created
- MCP trace logged for context visibility
- Task moved to done/
