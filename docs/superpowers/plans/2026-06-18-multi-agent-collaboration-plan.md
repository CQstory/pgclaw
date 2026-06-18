# Multi-Agent Collaboration System — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the `.collab/` file-based collaboration infrastructure — directory structure, task format, config files, skill definitions, and interactive Dashboard — enabling four AI assistants (Claude, Trae, Trae Work, WorkBuddy) to coordinate asynchronously.

**Architecture:** All communication through a Git-ignored `.collab/` directory. Filesystem is the message bus. JSON task files move between status directories. A single-file HTML Dashboard reads `dashboard-data.js` for progress visualization. Each assistant self-maintains its own skills and MCP entries in the shared registry.

**Tech Stack:** Plain JSON, Markdown, vanilla HTML/CSS/JS (zero-dependency Dashboard), PlantUML (server-rendered).

---

## File Structure Map

```
d:\桌面\虾\
├── .gitignore                                    ← add .collab/ and .superpowers/
├── .collab/
│   ├── tasks/
│   │   ├── pending/            (empty dir)
│   │   ├── preassigned/        (empty dir)
│   │   ├── assigned/           (empty dir)
│   │   ├── in_progress/        (empty dir)
│   │   ├── done/               (empty dir)
│   │   └── rejected/           (empty dir)
│   ├── logs/                   (empty dir)
│   ├── reports/                (empty dir)
│   ├── mcp-registry.json       ← Task 4
│   ├── teams.json              ← Task 3
│   ├── skills/
│   │   ├── registry.json       ← Task 5
│   │   ├── shared/             (empty dir)
│   │   ├── claude/
│   │   │   ├── task-review.md         ← Task 9
│   │   │   └── dashboard-rebuild.md   ← Task 10
│   │   ├── trae/
│   │   │   ├── frontend-build.md      ← Task 17
│   │   │   └── git-manage.md          ← Task 18
│   │   ├── trae-work/
│   │   │   ├── task-triage.md         ← Task 7
│   │   │   ├── dashboard-incremental.md ← Task 12
│   │   │   ├── monitor-user-actions.md  ← Task 13
│   │   │   └── obsidian-sync.md         ← Task 14
│   │   └── workbuddy/
│   │       ├── report-generate.md       ← Task 15
│   │       └── office-distribute.md     ← Task 16
│   ├── dashboard.html          ← Task 11
│   └── dashboard-data.js       ← Task 6
└── docs/
    └── superpowers/
        ├── specs/2026-06-18-multi-agent-collaboration-design.md  (exists)
        └── plans/2026-06-18-multi-agent-collaboration-plan.md    (this file)
```

---

### Task 1: Create .gitignore and directory scaffold

**Files:**
- Create: `.gitignore`
- Create: `.collab/` directory tree

- [ ] **Step 1: Write .gitignore**

```bash
cat > .gitignore << 'EOF'
# Collaboration system (local, not for git)
.collab/

# Superpowers brainstorming artifacts
.superpowers/
EOF
```

- [ ] **Step 2: Verify .gitignore content**

```bash
cat .gitignore
```
Expected: shows both entries.

- [ ] **Step 3: Create .collab/ directory tree**

```bash
mkdir -p .collab/tasks/{pending,preassigned,assigned,in_progress,done,rejected}
mkdir -p .collab/logs
mkdir -p .collab/reports
mkdir -p .collab/skills/{shared,claude,trae,trae-work,workbuddy}
```

- [ ] **Step 4: Verify directory structure**

```bash
find .collab -type d | sort
```
Expected output:
```
.collab
.collab/logs
.collab/reports
.collab/skills
.collab/skills/claude
.collab/skills/shared
.collab/skills/trae
.collab/skills/trae-work
.collab/skills/workbuddy
.collab/tasks
.collab/tasks/assigned
.collab/tasks/done
.collab/tasks/in_progress
.collab/tasks/pending
.collab/tasks/preassigned
.collab/tasks/rejected
```

- [ ] **Step 5: Commit**

```bash
git add .gitignore .collab/
git commit -m "feat: init .collab/ collaboration directory and .gitignore"
```

---

### Task 2: Create task file template document

**Files:**
- Create: `.collab/tasks/TASK_TEMPLATE.json` (reference template)
- Create: `.collab/docs/TASK_FORMAT.md` (format documentation)

- [ ] **Step 1: Create docs directory**

```bash
mkdir -p .collab/docs
```

- [ ] **Step 2: Write task template**

Write to `.collab/tasks/TASK_TEMPLATE.json`:

```json
{
  "id": "YYYYMMDD-NNN-short-slug",
  "title": "任务标题",
  "description": "详细描述",
  "status": "pending",
  "priority": 2,
  "author": { "team": "起草者team", "member": "起草者member" },
  "assignee": { "team": "执行者team", "member": "执行者member" },
  "reviewer": { "team": "claude", "member": "reviewer" },
  "created": "ISO8601-timestamp",
  "deadline": "ISO8601-timestamp",
  "tags": ["tag1", "tag2"],
  "context": {},
  "history": []
}
```

- [ ] **Step 3: Write task format documentation**

Write to `.collab/docs/TASK_FORMAT.md`:

```markdown
# Task File Format

## Naming Convention
`{YYYYMMDD}-{NNN}-{short-slug}.json`

Example: `20260618-001-ui-login.json`

## Status Values
`pending` → `preassigned` → `assigned` → `in_progress` → `done` → `confirmed`
                                                                   → `rejected` → `pending`

## Priority Levels
1 = urgent, 2 = high, 3 = normal, 4 = low

## File Location by Status
| Status       | Directory              |
|-------------|------------------------|
| pending     | tasks/pending/         |
| preassigned | tasks/preassigned/     |
| assigned    | tasks/assigned/        |
| in_progress | tasks/in_progress/     |
| done        | tasks/done/            |
| rejected    | tasks/rejected/        |
| confirmed   | tasks/done/ (status field only) |

## Protocol
1. Write task to temp file first, then rename (atomic for file watchers)
2. Always append to `history` array before changing status
3. Use `[team:member]` format for all author/assignee/reviewer references
```

- [ ] **Step 4: Verify files exist**

```bash
ls -la .collab/tasks/TASK_TEMPLATE.json .collab/docs/TASK_FORMAT.md
```

- [ ] **Step 5: Commit**

```bash
git add .collab/tasks/TASK_TEMPLATE.json .collab/docs/TASK_FORMAT.md
git commit -m "feat: add task template and format documentation"
```

---

### Task 3: Create teams.json

**Files:**
- Create: `.collab/teams.json`

- [ ] **Step 1: Write teams.json**

```json
{
  "claude": {
    "description": "主力开发引擎 + 总调度",
    "members": [
      { "id": "architect", "role": "架构设计 + 任务调度" },
      { "id": "backend-dev", "role": "后端/业务逻辑开发" },
      { "id": "reviewer", "role": "任务审核" },
      { "id": "scheduler", "role": "Skill 分发" },
      { "id": "dashboard-builder", "role": "Dashboard 大改" }
    ]
  },
  "trae": {
    "description": "前端UI + Git管理 + 预览",
    "members": [
      { "id": "ui-dev", "role": "前端/小程序 UI 开发" },
      { "id": "git-mgr", "role": "Git 分支/提交管理" },
      { "id": "web-searcher", "role": "联网搜索" },
      { "id": "previewer", "role": "浏览器预览+终端" }
    ]
  },
  "trae-work": {
    "description": "运维中枢",
    "members": [
      { "id": "task-triager", "role": "任务初分配" },
      { "id": "cron-runner", "role": "定时任务执行" },
      { "id": "dashboard-updater", "role": "Dashboard 增量刷新" },
      { "id": "monitor", "role": "用户操作监测+汇报" },
      { "id": "obsidian-keeper", "role": "Obsidian 知识库同步" }
    ]
  },
  "workbuddy": {
    "description": "办公汇报 + 多端分发",
    "members": [
      { "id": "qq-reporter", "role": "QQ 消息推送" },
      { "id": "wechat-reporter", "role": "微信消息推送" },
      { "id": "feishu-reporter", "role": "飞书消息推送" },
      { "id": "summarizer", "role": "总结报告生成" }
    ]
  }
}
```

- [ ] **Step 2: Validate JSON**

```bash
python -c "import json; json.load(open('.collab/teams.json')); print('Valid JSON')"
```
Expected: `Valid JSON`

- [ ] **Step 3: Commit**

```bash
git add .collab/teams.json
git commit -m "feat: add teams.json with 4 teams and 18 members"
```

---

### Task 4: Create mcp-registry.json

**Files:**
- Create: `.collab/mcp-registry.json`

- [ ] **Step 1: Write mcp-registry.json**

```json
{
  "global": {
    "codegraph": {
      "description": "Code intelligence knowledge graph",
      "accessible_by": ["claude"],
      "tools": [
        "codegraph_explore",
        "codegraph_search",
        "codegraph_callers",
        "codegraph_callees",
        "codegraph_impact",
        "codegraph_files",
        "codegraph_node",
        "codegraph_status"
      ],
      "maintained_by": "claude"
    }
  },
  "private": {
    "claude": {},
    "trae": {
      "web_search": {
        "description": "联网搜索",
        "added": "2026-06-18"
      },
      "browser_preview": {
        "description": "浏览器预览",
        "added": "2026-06-18"
      },
      "terminal": {
        "description": "终端执行",
        "added": "2026-06-18"
      }
    },
    "trae-work": {
      "obsidian": {
        "description": "Obsidian vault access",
        "added": "2026-06-18"
      },
      "cron": {
        "description": "定时任务调度 (CronCreate, CronDelete, CronList)",
        "added": "2026-06-18"
      },
      "browser_preview": {
        "description": "网页操作",
        "added": "2026-06-18"
      }
    },
    "workbuddy": {
      "qq": {
        "description": "QQ messaging",
        "added": "2026-06-18"
      },
      "wechat": {
        "description": "微信 messaging",
        "added": "2026-06-18"
      },
      "feishu": {
        "description": "飞书 messaging",
        "added": "2026-06-18"
      },
      "office_suite": {
        "description": "办公生态整合",
        "added": "2026-06-18"
      }
    }
  }
}
```

- [ ] **Step 2: Validate JSON**

```bash
python -c "import json; json.load(open('.collab/mcp-registry.json')); print('Valid JSON')"
```

- [ ] **Step 3: Commit**

```bash
git add .collab/mcp-registry.json
git commit -m "feat: add mcp-registry.json with global and private MCP tools"
```

---

### Task 5: Create skills/registry.json

**Files:**
- Create: `.collab/skills/registry.json`

- [ ] **Step 1: Write registry.json (empty scaffold, filled by assistants)**

```json
{
  "claude": {
    "task-review": "claude/task-review.md",
    "dashboard-rebuild": "claude/dashboard-rebuild.md"
  },
  "trae": {
    "frontend-build": "trae/frontend-build.md",
    "git-manage": "trae/git-manage.md"
  },
  "trae-work": {
    "task-triage": "trae-work/task-triage.md",
    "dashboard-incremental": "trae-work/dashboard-incremental.md",
    "monitor-user-actions": "trae-work/monitor-user-actions.md",
    "obsidian-sync": "trae-work/obsidian-sync.md"
  },
  "workbuddy": {
    "report-generate": "workbuddy/report-generate.md",
    "office-distribute": "workbuddy/office-distribute.md"
  },
  "shared": {}
}
```

- [ ] **Step 2: Validate JSON**

```bash
python -c "import json; json.load(open('.collab/skills/registry.json')); print('Valid JSON')"
```

- [ ] **Step 3: Commit**

```bash
git add .collab/skills/registry.json
git commit -m "feat: add skills/registry.json index"
```

---

### Task 6: Create initial dashboard-data.js

**Files:**
- Create: `.collab/dashboard-data.js`

- [ ] **Step 1: Write empty dashboard-data.js scaffold**

```javascript
// dashboard-data.js — Data source for dashboard.html
// Generated by: trae-work:dashboard-updater (incremental) or claude:dashboard-builder (rebuild)
// DO NOT edit manually — use the Dashboard UI or write task files directly.

const DASHBOARD_DATA = {
  "generated": "2026-06-18T00:00:00+08:00",
  "generated_by": "claude:dashboard-builder",
  "summary": {
    "pending": 0,
    "preassigned": 0,
    "assigned": 0,
    "in_progress": 0,
    "done": 0,
    "rejected": 0
  },
  "tasks": [],
  "members": [],
  "recent_activity": [],
  "plantuml_sm": "@startuml\nstart\n:No tasks yet;\nstop\n@enduml"
};
```

- [ ] **Step 2: Verify the JS syntax by loading and logging**

```bash
node -e "const DASHBOARD_DATA = $(node -e "console.log(JSON.stringify(require('./.collab/dashboard-data.js'.replace('.js',''))))" 2>/dev/null || echo 'Cannot eval JS in node — syntax check:')" 2>/dev/null; node -e "const fs=require('fs'); const c=fs.readFileSync('.collab/dashboard-data.js','utf8'); new Function(c); console.log('JS syntax OK')"
```
Expected: `JS syntax OK`

- [ ] **Step 3: Commit**

```bash
git add .collab/dashboard-data.js
git commit -m "feat: add initial dashboard-data.js scaffold"
```

---

### Task 7: Create trae-work/task-triage.md skill

**Files:**
- Create: `.collab/skills/trae-work/task-triage.md`

- [ ] **Step 1: Write task-triage skill**

```markdown
# skill: task-triage

**team:** trae-work
**member:** task-triager
**trigger:** cron:5min
**description:** 扫描 pending 任务，根据团队能力和负载进行初分配

## Preconditions
- `.collab/teams.json` exists and is valid
- `.collab/mcp-registry.json` exists
- `.collab/logs/` directory exists

## Instructions

### 1. Scan pending tasks
Read all JSON files in `.collab/tasks/pending/`. Skip `TASK_TEMPLATE.json`.

### 2. For each pending task:
a. Parse the task JSON
b. Analyze `tags` and `description` fields
c. Match against `teams.json` member roles:
   - `frontend`, `ui`, `小程序` → trae:ui-dev
   - `backend`, `api`, `logic`, `数据库` → claude:backend-dev
   - `report`, `汇报`, `总结` → workbuddy:summarizer
   - `git`, `merge`, `branch` → trae:git-mgr
   - `obsidian`, `知识库`, `文档` → trae-work:obsidian-keeper
   - Default / unclear → claude:architect (for human routing)

### 3. Check current load
For each candidate member, count lines matching `TASK_START\|TASK_ASSIGN` in `.collab/logs/{team}-{member}.log`.
Prefer members with lower load.

### 4. Write assignee to task
Update the task JSON:
```json
{
  "assignee": { "team": "matched-team", "member": "matched-member" },
  "reviewer": { "team": "claude", "member": "reviewer" }
}
```

### 5. Move task to preassigned
Write updated task to `.collab/tasks/preassigned/{id}.json` (write temp → rename).
Delete original from `pending/`.

### 6. Log assignment
Append to `.collab/logs/trae-work-task-triager.log`:
```
[ISO8601] [TASK_ASSIGN] task={id} target={team}:{member} priority={priority}
```

### 7. Update skills/registry.json
If this is the first run, ensure registry entry exists:
```json
"trae-work": { "task-triage": "trae-work/task-triage.md" }
```

## Postconditions
- All pending tasks now in `preassigned/`
- Each task has `assignee` and `reviewer` set
- Assignment logged
```

- [ ] **Step 2: Commit**

```bash
git add .collab/skills/trae-work/task-triage.md
git commit -m "feat: add trae-work task-triage skill"
```

---

### Task 8: Create sample task for testing

**Files:**
- Create: `.collab/tasks/pending/20260618-001-sample-ui-login.json`

- [ ] **Step 1: Write sample task file**

```json
{
  "id": "20260618-001-sample-ui-login",
  "title": "实现登录页 UI",
  "description": "微信小程序登录页，含手机号验证码登录表单，需要支持微信一键登录按钮",
  "status": "pending",
  "priority": 2,
  "author": { "team": "claude", "member": "architect" },
  "assignee": null,
  "reviewer": null,
  "created": "2026-06-18T10:00:00+08:00",
  "deadline": "2026-06-19T18:00:00+08:00",
  "tags": ["frontend", "login", "wechat-miniprogram", "ui"],
  "context": {},
  "history": []
}
```

- [ ] **Step 2: Validate JSON**

```bash
python -c "import json; json.load(open('.collab/tasks/pending/20260618-001-sample-ui-login.json')); print('Valid')"
```

- [ ] **Step 3: Commit**

```bash
git add .collab/tasks/pending/20260618-001-sample-ui-login.json
git commit -m "feat: add sample task for pipeline testing"
```

---

### Task 9: Create claude/task-review.md skill

**Files:**
- Create: `.collab/skills/claude/task-review.md`

- [ ] **Step 1: Write task-review skill**

```markdown
# skill: task-review

**team:** claude
**member:** reviewer
**trigger:** event:preassigned/*  (poll 30s, run when files exist)
**description:** 审核 Trae Work 的初分配，通过或驳回

## Preconditions
- Tasks exist in `.collab/tasks/preassigned/`

## Instructions

### 1. Scan preassigned tasks
Read all JSON files in `.collab/tasks/preassigned/`.

### 2. For each task, review:
a. **Assignee match** — Does the assigned team:member match the task's tags and description?
   - If wrong team → correct assignee
b. **Priority check** — Is priority appropriate given deadline proximity?
   - Deadline within 24h → upgrade to priority 1
c. **Completeness** — Are description, tags, and deadline filled?
   - If missing critical info → reject with reason
d. **Dependency check** — Does this task depend on another task not yet done?
   - If blocked → reject with dependency note

### 3. Decision: Approve
If all checks pass:
- Update `status` to `"assigned"`
- Append to `history`: `{"time": "ISO8601", "from_status": "preassigned", "to_status": "assigned", "by": "claude:reviewer"}`
- Move file to `.collab/tasks/assigned/{id}.json`
- Log: `[ISO8601] [TASK_APPROVE] task={id} assignee={team}:{member}`

### 4. Decision: Reject
If checks fail:
- Update `status` to `"pending"`
- Append to `history`: `{"time": "ISO8601", "from_status": "preassigned", "to_status": "pending", "by": "claude:reviewer", "reason": "具体原因"}`
- Move file back to `.collab/tasks/pending/{id}.json`
- Log: `[ISO8601] [TASK_REJECT] task={id} reason={reason}`

### 5. Log all reviews
Write to `.collab/logs/claude-reviewer.log`.

## Postconditions
- All preassigned tasks are either approved → assigned/ or rejected → pending/
```

- [ ] **Step 2: Commit**

```bash
git add .collab/skills/claude/task-review.md
git commit -m "feat: add claude task-review skill"
```

---

### Task 10: Create claude/dashboard-rebuild.md skill

**Files:**
- Create: `.collab/skills/claude/dashboard-rebuild.md`

- [ ] **Step 1: Write dashboard-rebuild skill**

```markdown
# skill: dashboard-rebuild

**team:** claude
**member:** dashboard-builder
**trigger:** user-request
**description:** Dashboard 大版本重构 — 新增模块、布局变更、PlantUML结构更新、teams.json 变更适配

## When to invoke
- User requests new Dashboard feature (e.g., "add business dashboard panel")
- `teams.json` structure changes (new team added/removed)
- Dashboard layout needs restructuring
- PlantUML state machine diagram needs structural update

## Instructions

### 1. Read current state
- Read `.collab/teams.json` for current team/member list
- Read all task JSON files from all `.collab/tasks/` subdirectories
- Read recent activity from `.collab/logs/`

### 2. Plan changes
Determine what needs to change:
- New panel/module? → Add HTML section + CSS grid area + JS rendering logic
- Layout restructure? → Redesign CSS Grid template
- PlantUML update? → Regenerate state diagram from actual task states
- Team changes? → Update team filter dropdowns, member lists, load visualization

### 3. Edit `.collab/dashboard.html`
Make structural changes to the HTML file. Key areas:
- `<style>` block: CSS Grid layout, team color variables
- `<section id="kanban">`: task columns
- `<section id="members">`: member load view
- `<section id="activity">`: activity timeline
- `<section id="plantuml">`: PlantUML diagram
- `<script>` block: data processing and rendering

### 4. Generate PlantUML state diagram
Based on actual task counts per status, generate a state-machine diagram:
```
@startuml
[*] --> pending : draft
pending --> preassigned : trae-work triage
preassigned --> assigned : claude approve
preassigned --> pending : claude reject
assigned --> in_progress : worker pickup
in_progress --> done : complete
done --> confirmed : user confirm
done --> rejected : user reject
rejected --> pending : re-triage
@enduml
```
Write to `.collab/dashboard-data.js` → `plantuml_sm` field.

### 5. Update `.collab/dashboard-data.js`
Regenerate full data object with current tasks, members, and activity.

### 6. Log rebuild
Append to `.collab/logs/claude-dashboard-builder.log`:
```
[ISO8601] [DASHBOARD_REBUILD] reason={change description}
```

## Postconditions
- dashboard.html updated with new structure
- dashboard-data.js fully regenerated
- Rebuild logged
```

- [ ] **Step 2: Commit**

```bash
git add .collab/skills/claude/dashboard-rebuild.md
git commit -m "feat: add claude dashboard-rebuild skill"
```

---

### Task 11: Create dashboard.html

**Files:**
- Create: `.collab/dashboard.html`

This is the largest single artifact. A single-file, zero-dependency Kanban dashboard with PlantUML rendering via public server and interactive task management.

- [ ] **Step 1: Write dashboard.html — HTML structure + CSS**

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>协作面板 — Multi-Agent Dashboard</title>
<style>
:root {
  --bg: #0d1117;
  --card: #161b22;
  --border: #30363d;
  --text: #c9d1d9;
  --muted: #8b949e;
  --claude: #6c63ff;
  --trae: #e94560;
  --traework: #0f3460;
  --workbuddy: #16c79a;
  --pending: #58a6ff;
  --preassigned: #bc8cff;
  --assigned: #d29922;
  --inprogress: #6c63ff;
  --done: #3fb950;
  --rejected: #e94560;
}
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:var(--bg);color:var(--text);min-height:100vh}
header{background:var(--card);border-bottom:1px solid var(--border);padding:16px 24px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px}
header h1{font-size:20px;font-weight:600}
header .meta{font-size:12px;color:var(--muted)}
.refresh-btn{background:var(--border);color:var(--text);border:none;padding:6px 16px;border-radius:6px;cursor:pointer;font-size:13px}
.refresh-btn:hover{background:#484f58}
.summary-bar{display:flex;gap:8px;padding:16px 24px;flex-wrap:wrap}
.summary-card{flex:1;min-width:120px;background:var(--card);border:1px solid var(--border);border-radius:8px;padding:12px 16px;text-align:center}
.summary-card .count{font-size:28px;font-weight:700}
.summary-card .label{font-size:11px;color:var(--muted);margin-top:4px;text-transform:uppercase}
.summary-card.pending .count{color:var(--pending)}
.summary-card.assigned .count{color:var(--assigned)}
.summary-card.in_progress .count{color:var(--inprogress)}
.summary-card.done .count{color:var(--done)}
.summary-card.rejected .count{color:var(--rejected)}
main{padding:0 24px 24px;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:auto auto;gap:20px}
@media(max-width:900px){main{grid-template-columns:1fr}}
.kanban-panel{grid-column:1/-1;background:var(--card);border:1px solid var(--border);border-radius:8px;overflow:hidden}
.kanban-panel h2{padding:12px 16px;font-size:15px;border-bottom:1px solid var(--border);background:#1c2128}
.kanban-columns{display:flex;gap:0;overflow-x:auto;padding:0}
.kanban-col{flex:1;min-width:160px;border-right:1px solid var(--border);padding:12px}
.kanban-col:last-child{border-right:none}
.kanban-col h3{font-size:12px;text-transform:uppercase;margin-bottom:10px;padding:4px 8px;border-radius:4px;display:inline-block;font-weight:600}
.kanban-col h3.pending{background:var(--pending);color:#fff}
.kanban-col h3.assigned{background:var(--assigned);color:#fff}
.kanban-col h3.in_progress{background:var(--inprogress);color:#fff}
.kanban-col h3.done{background:var(--done);color:#fff}
.task-card{background:var(--bg);border:1px solid var(--border);border-radius:6px;padding:10px 12px;margin-bottom:8px;font-size:12px;cursor:grab;transition:border-color 0.2s;position:relative}
.task-card:hover{border-color:#58a6ff}
.task-card.dragging{opacity:0.5}
.task-card .task-title{font-weight:600;margin-bottom:4px}
.task-card .task-meta{font-size:11px;color:var(--muted);display:flex;gap:8px;flex-wrap:wrap}
.task-card .priority{display:inline-block;padding:1px 6px;border-radius:3px;font-size:10px;font-weight:700}
.task-card .priority.p1{background:#e94560;color:#fff}
.task-card .priority.p2{background:#d29922;color:#fff}
.task-card .priority.p3{background:#3fb950;color:#fff}
.task-card .priority.p4{background:var(--muted);color:#fff}
.task-card .actions{margin-top:8px;display:flex;gap:6px;flex-wrap:wrap}
.task-card .actions button{padding:2px 10px;border-radius:4px;border:none;cursor:pointer;font-size:11px;font-weight:600}
.btn-confirm{background:var(--done);color:#fff}
.btn-reject{background:var(--rejected);color:#fff}
.btn-reassign{background:var(--assigned);color:#000}
.activity-panel{background:var(--card);border:1px solid var(--border);border-radius:8px;overflow:hidden}
.activity-panel h2{padding:12px 16px;font-size:15px;border-bottom:1px solid var(--border);background:#1c2128}
.activity-list{padding:8px 12px;max-height:300px;overflow-y:auto;font-size:11px;font-family:monospace;line-height:1.8}
.activity-list .entry{color:var(--muted)}
.activity-list .entry .time{color:#58a6ff}
.activity-list .entry .team{font-weight:700}
.activity-list .entry .team.claude{color:var(--claude)}
.activity-list .entry .team.trae{color:var(--trae)}
.activity-list .entry .team.trae-work{color:#58a6ff}
.activity-list .entry .team.workbuddy{color:var(--workbuddy)}
.plantuml-panel{background:var(--card);border:1px solid var(--border);border-radius:8px;overflow:hidden}
.plantuml-panel h2{padding:12px 16px;font-size:15px;border-bottom:1px solid var(--border);background:#1c2128}
.plantuml-panel img{width:100%;padding:12px}
.plantuml-panel .raw{font-size:10px;color:var(--muted);padding:0 12px 12px;white-space:pre-wrap;font-family:monospace}
.members-panel{background:var(--card);border:1px solid var(--border);border-radius:8px;overflow:hidden}
.members-panel h2{padding:12px 16px;font-size:15px;border-bottom:1px solid var(--border);background:#1c2128}
.member-row{display:flex;justify-content:space-between;align-items:center;padding:8px 16px;border-bottom:1px solid var(--border);font-size:13px}
.member-row:last-child{border-bottom:none}
.member-row .team-tag{font-size:10px;padding:2px 8px;border-radius:4px;font-weight:700}
.member-row .team-tag.claude{background:var(--claude);color:#fff}
.member-row .team-tag.trae{background:var(--trae);color:#fff}
.member-row .team-tag.trae-work{background:var(--traework);color:#fff}
.member-row .team-tag.workbuddy{background:var(--workbuddy);color:#000}
.load-bar{flex:1;margin:0 12px;height:6px;background:var(--border);border-radius:3px;overflow:hidden}
.load-bar .fill{height:100%;border-radius:3px;transition:width 0.5s}
.load-bar .fill.low{background:var(--done)}
.load-bar .fill.med{background:var(--assigned)}
.load-bar .fill.high{background:var(--rejected)}
.load-num{font-size:12px;font-weight:700;min-width:30px;text-align:right}
.empty-state{text-align:center;padding:40px;color:var(--muted);font-size:14px}
</style>
</head>
<body>
<header>
  <div>
    <h1>🤖 多Agent协作面板</h1>
    <div class="meta">Generated: <span id="genTime">--</span> by <span id="genBy">--</span></div>
  </div>
  <button class="refresh-btn" onclick="location.reload()">🔄 刷新</button>
</header>

<div class="summary-bar" id="summaryBar"></div>

<main>
  <div class="kanban-panel">
    <h2>📋 任务看板 <span style="font-weight:400;font-size:11px;color:var(--muted);margin-left:8px;">拖拽卡片改派 | done列可确认/驳回</span></h2>
    <div class="kanban-columns" id="kanbanColumns"></div>
  </div>

  <div class="activity-panel">
    <h2>📜 活动日志</h2>
    <div class="activity-list" id="activityList"></div>
  </div>

  <div class="plantuml-panel">
    <h2>📊 任务状态机</h2>
    <img id="plantumlImg" src="" alt="PlantUML State Machine" onerror="this.style.display='none';document.getElementById('plantumlRaw').style.display='block'">
    <div class="raw" id="plantumlRaw" style="display:none"></div>
  </div>

  <div class="members-panel">
    <h2>👥 成员负载</h2>
    <div id="membersList"></div>
  </div>
</main>

<script>
const DATA = window.DASHBOARD_DATA || {
  generated: "--", generated_by: "--",
  summary: { pending:0, preassigned:0, assigned:0, in_progress:0, done:0, rejected:0 },
  tasks: [], members: [], recent_activity: [], plantuml_sm: ""
};

document.getElementById('genTime').textContent = DATA.generated;
document.getElementById('genBy').textContent = DATA.generated_by;

// Summary bar
const sb = document.getElementById('summaryBar');
const statuses = [
  { key:'pending', label:'待初分配', cls:'pending' },
  { key:'preassigned', label:'待审核', cls:'pending' },  // reuse pending color
  { key:'assigned', label:'待执行', cls:'assigned' },
  { key:'in_progress', label:'执行中', cls:'in_progress' },
  { key:'done', label:'待确认', cls:'done' },
  { key:'rejected', label:'已驳回', cls:'rejected' }
];
statuses.forEach(s => {
  const count = DATA.summary[s.key] || 0;
  const div = document.createElement('div');
  div.className = `summary-card ${s.cls}`;
  div.innerHTML = `<div class="count">${count}</div><div class="label">${s.label}</div>`;
  sb.appendChild(div);
});

// Kanban columns (show: assigned, in_progress, done — these are the actionable ones)
const kanban = document.getElementById('kanbanColumns');
const columns = [
  { key:'assigned', label:'⚡ 待执行', cls:'assigned' },
  { key:'in_progress', label:'🔧 执行中', cls:'in_progress' },
  { key:'done', label:'✅ 待确认', cls:'done' }
];
columns.forEach(col => {
  const colDiv = document.createElement('div');
  colDiv.className = 'kanban-col';
  colDiv.setAttribute('data-status', col.key);
  colDiv.innerHTML = `<h3 class="${col.cls}">${col.label}</h3>`;
  colDiv.addEventListener('dragover', e => { e.preventDefault(); colDiv.style.background='#1c2128'; });
  colDiv.addEventListener('dragleave', () => { colDiv.style.background=''; });
  colDiv.addEventListener('drop', e => {
    e.preventDefault();
    colDiv.style.background='';
    const taskId = e.dataTransfer.getData('text/plain');
    const card = document.querySelector(`[data-task-id="${taskId}"]`);
    if (card && colDiv !== card.parentElement) {
      colDiv.appendChild(card);
      logUserAction('MOVE', taskId, card.getAttribute('data-old-status') || '?', col.key);
      card.setAttribute('data-old-status', col.key);
    }
  });
  kanban.appendChild(colDiv);
});

// Render tasks
DATA.tasks.forEach(task => {
  if (!['assigned','in_progress','done'].includes(task.status)) return;
  const col = kanban.querySelector(`[data-status="${task.status}"]`);
  if (!col) return;
  const card = document.createElement('div');
  card.className = 'task-card';
  card.setAttribute('draggable', 'true');
  card.setAttribute('data-task-id', task.id);
  card.setAttribute('data-old-status', task.status);
  card.addEventListener('dragstart', e => {
    e.dataTransfer.setData('text/plain', task.id);
    card.classList.add('dragging');
  });
  card.addEventListener('dragend', () => card.classList.remove('dragging'));

  const pcls = task.priority <= 1 ? 'p1' : task.priority === 2 ? 'p2' : task.priority === 3 ? 'p3' : 'p4';
  const assignee = task.assignee ? `${task.assignee.team}:${task.assignee.member}` : 'unassigned';
  card.innerHTML = `
    <div class="task-title">${escapeHtml(task.title)}</div>
    <div class="task-meta">
      <span>${assignee}</span>
      <span class="priority ${pcls}">P${task.priority}</span>
      ${task.deadline ? `<span>⏰ ${task.deadline.slice(5,10)}</span>` : ''}
    </div>
    ${task.status === 'done' ? `
    <div class="actions">
      <button class="btn-confirm" onclick="confirmTask('${task.id}', this)">👍 确认</button>
      <button class="btn-reject" onclick="rejectTask('${task.id}', this)">👎 驳回</button>
    </div>` : ''}
  `;
  col.appendChild(card);
});

// Members list
const ml = document.getElementById('membersList');
if (DATA.members.length === 0) {
  ml.innerHTML = '<div class="empty-state">暂无成员数据 — 等待助手上线注册</div>';
} else {
  DATA.members.forEach(m => {
    const row = document.createElement('div');
    row.className = 'member-row';
    const load = m.load || 0;
    const loadLevel = load >= 5 ? 'high' : load >= 3 ? 'med' : 'low';
    row.innerHTML = `
      <span class="team-tag ${m.team.replace('-','')}">${m.team}</span>
      <span style="font-size:13px;">${m.member}</span>
      <div class="load-bar"><div class="fill ${loadLevel}" style="width:${Math.min(load*20,100)}%"></div></div>
      <span class="load-num">${load}</span>
    `;
    ml.appendChild(row);
  });
}

// Activity list
const al = document.getElementById('activityList');
if (DATA.recent_activity.length === 0) {
  al.innerHTML = '<div class="empty-state">暂无活动 — 任务流转后将在此显示</div>';
} else {
  DATA.recent_activity.slice(-50).forEach(a => {
    const div = document.createElement('div');
    div.className = 'entry';
    const teamCls = (a.team || '').replace('-','');
    div.innerHTML = `<span class="time">[${a.time}]</span> <span class="team ${teamCls}">[${a.team}:${a.member}]</span> ${a.action} task=${a.task || '?'}`;
    al.appendChild(div);
  });
}

// PlantUML rendering
const sm = DATA.plantuml_sm || '';
if (sm && sm.includes('@startuml')) {
  const encoded = plantumlEncode(sm);
  document.getElementById('plantumlImg').src = `https://www.plantuml.com/plantuml/svg/${encoded}`;
  document.getElementById('plantumlRaw').textContent = sm;
} else {
  document.getElementById('plantumlImg').style.display = 'none';
}

// === Utility functions ===
function escapeHtml(s) {
  const d = document.createElement('div');
  d.textContent = s;
  return d.innerHTML;
}

function plantumlEncode(text) {
  // PlantUML's deflate + base64 encoding for public server
  // Simplified: use hex encoding fallback
  let encoded = '';
  for (let i = 0; i < text.length; i++) {
    encoded += text.charCodeAt(i).toString(16).padStart(2, '0');
  }
  return '~h' + encoded;  // hex prefix for plantuml server
}

function logUserAction(action, taskId, from, to) {
  // Log user action to a hidden textarea for Trae Work to pick up
  const ts = new Date().toISOString();
  const entry = `[${ts}] [USER_${action}] task=${taskId} from=${from} to=${to}`;
  console.log(entry);
  // Store in localStorage so Trae Work can read it
  const actions = JSON.parse(localStorage.getItem('collab_user_actions') || '[]');
  actions.push({ time: ts, action, taskId, from, to });
  localStorage.setItem('collab_user_actions', JSON.stringify(actions.slice(-100)));
  // Flash feedback
  showToast(`${action}: ${taskId}`);
}

function confirmTask(taskId, btn) {
  btn.disabled = true;
  btn.textContent = '已确认 ✓';
  logUserAction('CONFIRM', taskId, 'done', 'confirmed');
  const card = btn.closest('.task-card');
  card.style.opacity = '0.5';
  card.style.borderColor = 'var(--done)';
}

function rejectTask(taskId, btn) {
  btn.disabled = true;
  btn.textContent = '已驳回 ✗';
  logUserAction('REJECT', taskId, 'done', 'rejected');
  const card = btn.closest('.task-card');
  card.style.opacity = '0.5';
  card.style.borderColor = 'var(--rejected)';
}

function showToast(msg) {
  const toast = document.createElement('div');
  toast.style.cssText = 'position:fixed;bottom:20px;right:20px;background:#3fb950;color:#000;padding:8px 16px;border-radius:6px;font-size:13px;font-weight:600;z-index:999;';
  toast.textContent = msg;
  document.body.appendChild(toast);
  setTimeout(() => toast.remove(), 2000);
}

// Auto-refresh every 30 seconds
setTimeout(() => location.reload(), 30000);
</script>
</body>
</html>
```

- [ ] **Step 2: Validate HTML is well-formed by checking it doesn't crash a basic parse**

```bash
python -c "
with open('.collab/dashboard.html', 'r', encoding='utf-8') as f:
    content = f.read()
assert '<!DOCTYPE html>' in content
assert '</html>' in content
assert 'dashboard.html' not in content.split('title>')[1].split('<')[0]
print('HTML structure OK')
"
```

- [ ] **Step 3: Commit**

```bash
git add .collab/dashboard.html
git commit -m "feat: add interactive dashboard.html with kanban, activity log, plantuml, and member load"
```

---

### Task 12: Create trae-work/dashboard-incremental.md skill

**Files:**
- Create: `.collab/skills/trae-work/dashboard-incremental.md`

- [ ] **Step 1: Write dashboard-incremental skill**

```markdown
# skill: dashboard-incremental

**team:** trae-work
**member:** dashboard-updater
**trigger:** cron:1min
**description:** 扫描任务状态变化，增量更新 dashboard-data.js 的计数器、进度条和活动日志

## Preconditions
- `.collab/dashboard-data.js` exists
- Task files exist in `.collab/tasks/` subdirectories

## Instructions

### 1. Read current dashboard-data.js
Parse the `DASHBOARD_DATA` object from `.collab/dashboard-data.js`.

### 2. Scan all task directories
Read all JSON files from each `.collab/tasks/` subdirectory.
Skip `TASK_TEMPLATE.json`.

### 3. Update summary counts
Count tasks per status:
```javascript
summary: {
  pending: count in tasks/pending/,
  preassigned: count in tasks/preassigned/,
  assigned: count in tasks/assigned/,
  in_progress: count in tasks/in_progress/,
  done: count in tasks/done/,
  rejected: count in tasks/rejected/
}
```

### 4. Update tasks array
For each task file, extract:
- `id`, `title`, `status`, `priority`, `assignee`, `deadline`
Include all tasks (not just actionable ones).

### 5. Update member loads
Read all `.collab/logs/{team}-{member}.log` files.
Count lines matching `TASK_START` or `TASK_ASSIGN` (active tasks) per member.
Subtract `TASK_DONE` counts.

### 6. Update recent activity
Read last 50 lines from all `.collab/logs/*.log` files.
Parse into structured entries: `{ time, team, member, action, task }`.
Sort by time descending.

### 7. Check for user actions
Read `collab_user_actions` from Dashboard's localStorage (persisted in `.collab/user-actions.json` if Trae Work writes it).
New user actions since last scan → append to recent_activity.

### 8. Preserve plantuml_sm
Keep the existing `plantuml_sm` field unchanged (only Claude updates this).

### 9. Write dashboard-data.js
Write updated data to temp file, then rename:
```bash
# In script:
write to .collab/dashboard-data.js.tmp
rename .collab/dashboard-data.js.tmp to .collab/dashboard-data.js
```

### 10. Log update
Only log if changes were detected:
```
[ISO8601] [DASHBOARD_UPDATE] changes=5 pending=3→2 assigned=1→2
```
Write to `.collab/logs/trae-work-dashboard-updater.log`.

## Postconditions
- dashboard-data.js reflects current task state
- Counters, member loads, and activity feed are up-to-date
```

- [ ] **Step 2: Commit**

```bash
git add .collab/skills/trae-work/dashboard-incremental.md
git commit -m "feat: add trae-work dashboard-incremental skill"
```

---

### Task 13: Create trae-work/monitor-user-actions.md skill

**Files:**
- Create: `.collab/skills/trae-work/monitor-user-actions.md`

- [ ] **Step 1: Write monitor-user-actions skill**

```markdown
# skill: monitor-user-actions

**team:** trae-work
**member:** monitor
**trigger:** cron:30s
**description:** 检测用户在 Dashboard 中的操作（确认/驳回/改派），写入日志并同步到 user-actions.json

## Preconditions
- `.collab/dashboard.html` exists (user opens it in browser)
- User interacts with Dashboard buttons

## Instructions

### 1. Check for new user actions
Read `.collab/user-actions.json` if it exists:
```json
{
  "last_synced": "ISO8601 of last sync",
  "actions": [
    { "time": "ISO8601", "action": "CONFIRM|REJECT|MOVE", "taskId": "...", "from": "...", "to": "..." }
  ]
}
```

Also check if the Dashboard has written new actions to its localStorage — this requires the Dashboard to persist to a file. As an alternative, when the user clicks confirm/reject in Dashboard, the Dashboard writes a pending action file:

```
.collab/user-actions/{timestamp}-{action}-{taskId}.json
```

### 2. Process each pending user action

**CONFIRM action:**
- Read the task from `.collab/tasks/done/{taskId}.json`
- Update `status` to `"confirmed"`
- Append to `history`: `{"time": "ISO8601", "from_status": "done", "to_status": "confirmed", "by": "user"}`
- Keep file in `done/` (confirmed stays in done/)
- Log: `[ISO8601] [USER_CONFIRM] task={taskId}`

**REJECT action:**
- Read the task from `.collab/tasks/done/{taskId}.json`
- Update `status` to `"pending"`
- Append to `history`: `{"time": "ISO8601", "from_status": "done", "to_status": "rejected", "by": "user"}`
- Move file to `.collab/tasks/rejected/{taskId}.json`
- Log: `[ISO8601] [USER_REJECT] task={taskId}`

**MOVE (reassign) action:**
- Read the task from current location
- Update `status` to `"assigned"` (re-enters the pipeline)
- Append to `history`: `{"time": "ISO8601", "from_status": "{old}", "to_status": "assigned", "by": "user", "note": "manually reassigned via dashboard"}`
- Move file to `.collab/tasks/assigned/{taskId}.json`
- Log: `[ISO8601] [USER_REASSIGN] task={taskId} from={old_status}`

### 3. Clean up processed actions
Delete the processed `.collab/user-actions/{action-file}.json` files.

### 4. Generate monitoring report (on demand / daily)
If a monitoring report is requested, generate `.collab/reports/YYYY-MM-DD-user-monitor.md`:
```markdown
# 用户操作监测报告 — YYYY-MM-DD

## 确认的任务
- {taskId}: {title} — confirmed at {time}

## 驳回的任务
- {taskId}: {title} — rejected at {time}

## 改派的任务
- {taskId}: {title} — moved from {from} to {to} at {time}

## 操作统计
- 总操作数: N
- 确认: C, 驳回: R, 改派: A
```

### 5. Log all monitoring activity
Write to `.collab/logs/trae-work-monitor.log`.

## Postconditions
- User actions processed and reflected in task statuses
- Monitoring report generated if requested
- Action files cleaned up
```

- [ ] **Step 2: Commit**

```bash
git add .collab/skills/trae-work/monitor-user-actions.md
git commit -m "feat: add trae-work monitor-user-actions skill"
```

---

### Task 14: Create trae-work/obsidian-sync.md skill

**Files:**
- Create: `.collab/skills/trae-work/obsidian-sync.md`

- [ ] **Step 1: Write obsidian-sync skill**

```markdown
# skill: obsidian-sync

**team:** trae-work
**member:** obsidian-keeper
**trigger:** cron:10min
**description:** 同步协作系统的知识到 Obsidian vault — 任务摘要、决策记录、知识库更新

## Preconditions
- Trae Work has Obsidian MCP access
- Obsidian vault path is configured (check `.collab/mcp-registry.json` → `private.trae-work.obsidian`)

## Instructions

### 1. Generate task summary note
Scan all task files across `.collab/tasks/` subdirectories.
Generate Obsidian note `.collab/reports/obsidian/task-summary-{date}.md`:
```markdown
# 任务摘要 — {{date}}

## 进行中
- [ ] {{task.title}} [P{{task.priority}}] → {{task.assignee.team}}:{{task.assignee.member}}

## 待确认
- [ ] {{task.title}} — completed, waiting for user review

## 已确认
- [x] {{task.title}} — confirmed at {{time}}
```

### 2. Generate decision log
Extract decisions from task history:
- Tasks with `to_status: "confirmed"` or `to_status: "rejected"` with `by: "user"`
- Format: `- {{time}}: {{task.title}} — {{decision}}`

### 3. Sync to Obsidian
Use Obsidian MCP to write notes to the configured vault.

### 4. Cross-link with existing knowledge
If Obsidian vault has related notes (matched by tags), add `[[wikilinks]]`.

### 5. Log sync
Append to `.collab/logs/trae-work-obsidian-keeper.log`:
```
[ISO8601] [OBSIDIAN_SYNC] notes_created=3 files_synced=5
```

## Postconditions
- Task summaries and decisions synced to Obsidian
- Cross-links created with existing notes
```

- [ ] **Step 2: Commit**

```bash
git add .collab/skills/trae-work/obsidian-sync.md
git commit -m "feat: add trae-work obsidian-sync skill"
```

---

### Task 15: Create workbuddy/report-generate.md skill

**Files:**
- Create: `.collab/skills/workbuddy/report-generate.md`

- [ ] **Step 1: Write report-generate skill**

```markdown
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
# {{type}}报告 — {{date_range}}

## 总体进度
- 完成任务: {{done_count}}
- 确认任务: {{confirmed_count}}
- 驳回任务: {{rejected_count}}
- 进行中: {{in_progress_count}}

## 各团队产出
| 团队 | 完成任务 | 进行中 | 活跃成员 |
|------|---------|--------|---------|
| Claude | N | N | ... |
| Trae | N | N | ... |
| Trae Work | N | N | ... |
| WorkBuddy | N | N | ... |

## 用户决策
- {{decision_1}}
- {{decision_2}}

## 待关注
- 高优先级阻塞任务: {{blocked_list}}
- 逾期任务: {{overdue_list}}

## 下阶段计划
- {{next_steps}}
```

### 4. Publish to shared
Copy report to `.collab/skills/shared/report-generate.md` if useful for other assistants.

### 5. Log generation
Write to `.collab/logs/workbuddy-summarizer.log`:
```
[ISO8601] [REPORT_GEN] type={type} file=YYYY-MM-DD-{type}-report.md
```

## Postconditions
- Report file exists in `.collab/reports/`
- (Optional) Report distributed via office-distribute skill
```

- [ ] **Step 2: Commit**

```bash
git add .collab/skills/workbuddy/report-generate.md
git commit -m "feat: add workbuddy report-generate skill"
```

---

### Task 16: Create workbuddy/office-distribute.md skill

**Files:**
- Create: `.collab/skills/workbuddy/office-distribute.md`

- [ ] **Step 1: Write office-distribute skill**

```markdown
# skill: office-distribute

**team:** workbuddy
**member:** qq-reporter | wechat-reporter | feishu-reporter
**trigger:** on-report-ready
**description:** 将生成的报告通过 QQ/微信/飞书分发到指定群组或联系人

## Preconditions
- Report file exists in `.collab/reports/`
- MCP tools for QQ/微信/飞书 are available

## Instructions

### 1. Check report availability
Scan `.collab/reports/` for new reports since last distribution.
Read distribution preferences from `.collab/mcp-registry.json`:
```json
"workbuddy": {
  "distribution": {
    "qq": { "target": "group:开发群" },
    "wechat": { "target": "group:项目群" },
    "feishu": { "target": "chat:协作频道" }
  }
}
```

### 2. Format for each platform
- **QQ/微信**: Short text summary + key stats (character limits apply)
- **飞书**: Rich message card with structured data

### 3. Distribute
Use each platform's MCP tool to send the report:
- QQ: send message to target group
- 微信: send message to target group
- 飞书: send rich card to target chat

### 4. Handle failures
If a platform fails:
- Retry once
- Log failure: `[ISO8601] [DISTRIBUTE_FAIL] platform={platform} reason={error}`
- Continue with other platforms

### 5. Log distribution
Write to `.collab/logs/workbuddy-{member}.log`:
```
[ISO8601] [DISTRIBUTE] platform=qq target=开发群 report=YYYY-MM-DD-daily-report.md status=success
```

## Postconditions
- Report distributed to configured platforms
- Distribution logged per platform
```

- [ ] **Step 2: Commit**

```bash
git add .collab/skills/workbuddy/office-distribute.md
git commit -m "feat: add workbuddy office-distribute skill"
```

---

### Task 17: Create trae/frontend-build.md skill

**Files:**
- Create: `.collab/skills/trae/frontend-build.md`

- [ ] **Step 1: Write frontend-build skill**

```markdown
# skill: frontend-build

**team:** trae
**member:** ui-dev
**trigger:** event:assigned/* with tags=["frontend","ui","小程序"]
**description:** 接收前端/小程序 UI 开发任务，使用浏览器预览进行可视化开发

## Preconditions
- Task assigned to `trae:ui-dev` in `.collab/tasks/assigned/`
- Trae has web_search, browser_preview, and terminal MCP tools available

## Instructions

### 1. Scan for assigned UI tasks
Read `.collab/tasks/assigned/` for tasks with:
- `assignee.team` = "trae" AND `assignee.member` = "ui-dev"
- OR `tags` contains "frontend", "ui", or "小程序"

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
- If Claude has provided architecture decisions → review them

### 4. Develop UI
For 小程序 (mini-program) tasks:
- Create/edit `.wxml`, `.wxss`, `.js`, `.json` files in the project
- Use web_search for best practices
- Use browser_preview for visual verification (if applicable)
- Use terminal for build/testing commands

For general frontend tasks:
- Create/edit HTML/CSS/JS files
- Use browser_preview for live preview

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
[ISO8601] [trae:ui-dev] web_search: "query" → N results
[ISO8601] [trae:ui-dev] browser_preview: file=path → status
```

## Postconditions
- UI task completed, files created
- MCP trace logged for context visibility
- Task moved to done/
```

- [ ] **Step 2: Commit**

```bash
git add .collab/skills/trae/frontend-build.md
git commit -m "feat: add trae frontend-build skill"
```

---

### Task 18: Create trae/git-manage.md skill

**Files:**
- Create: `.collab/skills/trae/git-manage.md`

- [ ] **Step 1: Write git-manage skill**

```markdown
# skill: git-manage

**team:** trae
**member:** git-mgr
**trigger:** event:done/* with tags=["git","merge","release"] | user-request
**description:** Git 分支管理 — 合并已完成的功能分支、处理冲突、打 tag

## Preconditions
- Task assigned to `trae:git-mgr` or tags include "git"
- Trae has terminal MCP access

## Instructions

### 1. Scan for git tasks
Read `.collab/tasks/assigned/` for tasks with:
- `assignee.team` = "trae" AND `assignee.member` = "git-mgr"
- OR `tags` contains "git", "merge", "branch", "release"

### 2. Claim and execute
1. Move to `in_progress/`, update status and history
2. Check current git status:
```bash
git status
git branch -a
```

### 3. Execute git operation based on task tags
- **"merge"**: `git merge {branch}` or `git merge --no-ff {feature-branch}`
- **"branch"**: `git checkout -b {branch-name}` or `git branch -d {branch-name}`
- **"release"**: `git tag -a v{version} -m "Release {version}"` + `git push --tags`
- **"commit"**: `git add {files}` + `git commit -m "{message}"`

### 4. Handle conflicts
If merge conflict:
- Report conflicting files in task `context`
- Log conflict details
- Await user resolution or delegate to original developer

### 5. Complete
1. Move task to `done/`
2. Log to `.collab/logs/trae-git-mgr.log`:
```
[ISO8601] [GIT_OP] operation={merge|branch|tag} detail={branch/tag name} status=success
```

### 6. Report MCP usage
Log terminal calls to `.collab/logs/mcp-trace.log`:
```
[ISO8601] [trae:git-mgr] terminal: "git merge feature/login" → success
```

## Postconditions
- Git operation completed
- Task moved to done/
- MCP trace logged
```

- [ ] **Step 2: Commit**

```bash
git add .collab/skills/trae/git-manage.md
git commit -m "feat: add trae git-manage skill"
```

---

### Task 19: Final validation — verify all files and structure

**Files:**
- Check all created files exist and are valid

- [ ] **Step 1: List all .collab/ contents**

```bash
find .collab -type f | sort
```
Expected: all files from the file structure map are present.

- [ ] **Step 2: Validate all JSON files**

```bash
for f in $(find .collab -name "*.json"); do
  echo -n "$f: "
  python -c "import json; json.load(open('$f')); print('OK')" || echo "INVALID"
done
```
Expected: All files show "OK".

- [ ] **Step 3: Verify task directories are empty of template (move template out)**

```bash
# Template should not be in pending/ as it would confuse task scanners
mv .collab/tasks/TASK_TEMPLATE.json .collab/docs/ 2>/dev/null || true
# Verify only sample task is in pending/
ls .collab/tasks/pending/
```
Expected: Only `20260618-001-sample-ui-login.json`

- [ ] **Step 4: Check dashboard.html can be parsed by Python HTML parser**

```bash
python -c "
with open('.collab/dashboard.html','r',encoding='utf-8') as f:
    html = f.read()
assert '<script>' in html
assert '</html>' in html
assert 'kanbanColumns' in html
assert 'plantumlEncode' in html
print('Dashboard HTML: all sections present')
"
```

- [ ] **Step 5: Check .gitignore covers both directories**

```bash
grep -E "\.collab|\.superpowers" .gitignore
```
Expected: both `.collab/` and `.superpowers/` present.

- [ ] **Step 6: Final commit**

```bash
git add -A .collab/ .gitignore
git commit -m "feat: complete multi-agent collaboration system infrastructure

Phase 1-4 complete:
- Directory structure and config files
- Task pipeline skills (triage + review)
- Dashboard with kanban, plantuml, activity log
- All 10 skill definitions across 4 teams
- MCP registry and skill index
- Sample task for testing

Co-Authored-By: Claude <noreply@anthropic.com>"
```

- [ ] **Step 7: Show final tree**

```bash
find .collab -type f | sort | head -30
echo "---"
echo "Total files in .collab/: $(find .collab -type f | wc -l)"
```
