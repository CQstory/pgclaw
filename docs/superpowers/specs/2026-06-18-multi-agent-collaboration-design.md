# Multi-Agent Collaboration System — Design Spec

**Date:** 2026-06-18
**Status:** Approved
**Project:** 小程序全栈 + 业务扩展 + 不定小作业

---

## 1. Overview

A file-based, asynchronous multi-agent collaboration system where four AI assistant instances (Claude, Trae, Trae Work, WorkBuddy) coordinate through a shared local `.collab/` directory. The user acts as the human orchestrator, reviewing and adjusting task assignments via an interactive HTML dashboard.

### Design Goals

1. **Non-blocking parallelism** — Claude delegates UI/Git work to Trae and continues unblocked tasks
2. **Async worker model** — tasks wait in mailbox for workers to come online; no real-time coupling
3. **Human-in-the-loop** — user can reassign, reprioritize, confirm, or reject any task from dashboard
4. **Full traceability** — every action logged with `[team:member]` identifier for tuning
5. **Extensible** — new assistants, MCP tools, and agent teams can be added via JSON config

---

## 2. System Architecture

### 2.1 Participants

```
┌─────────────┐   ┌─────────────┐   ┌─────────────┐   ┌─────────────┐
│   Claude    │   │    Trae     │   │  Trae Work  │   │  WorkBuddy  │
│ 主力开发     │   │ UI+Git+预览  │   │ 运维中枢     │   │ 办公汇报     │
└──────┬──────┘   └──────┬──────┘   └──────┬──────┘   └──────┬──────┘
       │                 │                 │                 │
       └────────┬────────┴────────┬────────┴────────┬────────┘
                │                 │                 │
          ┌─────▼─────────────────▼─────────────────▼─────┐
          │            .collab/ (本地文件系统)              │
          │  tasks/ · logs/ · reports/ · dashboard.html   │
          └──────────────────────┬────────────────────────┘
                                 │
                          ┌──────▼──────┐
                          │   用户 👤    │
                          │ 浏览器打开    │
                          │ dashboard.html│
                          └─────────────┘
```

### 2.2 Communication Principle

All inter-assistant communication goes through the `.collab/` directory. No direct IPC, no network protocol. Each assistant reads/writes files in their own session. The filesystem is the message bus.

### 2.3 Project Bootstrapping

When a new project adopts this collaboration system, **Claude** is responsible for one-time initialization:

| Action | Who | Notes |
|--------|-----|-------|
| Create `.collab/` directory tree | **Claude** | Full directory structure with all subdirectories |
| Add `.collab/` to `.gitignore` | **Claude** | Prevents collaboration data from being committed |
| Initialize `teams.json` | **Claude** | Define all known teams and members |
| Initialize `mcp-registry.json` | **Claude** | Empty scaffold with `global` and `private` sections |
| Initialize `skills/registry.json` | **Claude** | Empty scaffold |
| Generate initial `dashboard.html` | **Claude** | First Dashboard version (Dashboard 大改 role) |
| Generate initial `dashboard-data.js` | **Claude** | Empty data scaffold |

**After bootstrap**, when each assistant first comes online:
1. Checks if `.collab/skills/{team}/` is empty
2. If empty → self-populates its skill definitions
3. Updates `.collab/skills/registry.json` with its skills
4. Checks `.collab/mcp-registry.json` → updates its `private.{team}` section with current MCP tools
5. Logs: `[BOOTSTRAP] {team}:{member} skills and MCP registered`

This gives Claude the architect role for bootstrapping while keeping ongoing maintenance decentralized.

---

## 3. `.collab/` Directory Structure

Located at project root, added to `.gitignore`.

```
.collab/
├── tasks/
│   ├── pending/        ← 待初分配（任何助手可写入）
│   ├── preassigned/    ← Trae Work 初分配完成，等 Claude 审核
│   ├── assigned/       ← Claude 审核通过，待 Worker 执行
│   ├── in_progress/    ← Worker 已认领
│   ├── done/           ← 完成待用户确认
│   └── rejected/       ← 用户驳回
├── logs/
│   └── {team}-{member}.log    ← 每个成员一个日志文件
├── reports/
│   └── YYYY-MM-DD-{type}.md   ← 汇报输出
├── mcp-registry.json          ← MCP聚合视图（各助手自更新）
├── teams.json                 ← Agent Team 定义
├── skills/
│   ├── registry.json          ← Skill 总索引（team → skill → location）
│   ├── shared/                ← 共享技能池（可跨助手微调复用）
│   │   └── {skill-name}.md
│   ├── claude/                ← Claude 自维护
│   ├── trae/                  ← Trae 自维护
│   ├── trae-work/             ← Trae Work 自维护
│   └── workbuddy/             ← WorkBuddy 自维护
├── dashboard.html             ← 交互式进度面板
└── dashboard-data.js          ← 面板数据源（JSON）
```

### 3.1 Task File Format

Each task is a JSON file: `{timestamp}-{short-slug}.json`

```json
{
  "id": "20260618-001-ui-login",
  "title": "实现登录页 UI",
  "description": "微信小程序登录页，含手机号验证码登录",
  "status": "pending",
  "priority": 2,
  "author": { "team": "claude", "member": "architect" },
  "assignee": { "team": "trae", "member": "ui-dev" },
  "reviewer": { "team": "claude", "member": "reviewer" },
  "created": "2026-06-18T10:00:00+08:00",
  "deadline": "2026-06-19T18:00:00+08:00",
  "tags": ["frontend", "login", "wechat-miniprogram"],
  "history": [
    { "time": "...", "from_status": "pending", "to_status": "preassigned", "by": "trae-work:task-triager" }
  ]
}
```

File moves between status directories when status changes. The `history` array provides the full audit trail.

---

## 4. Task Lifecycle State Machine

```
                    ✍️ 任意助手起草
                         │
                         ▼
                 ┌─── pending ───┐
                 │  (tasks/pending/)  │
                 └───────┬───────┘
                         │ Trae Work 定时扫描 + 初分配
                         ▼
                 ┌── preassigned ──┐
                 │ (tasks/preassigned/) │
                 └───────┬───────┘
                         │ Claude 审核
                    ┌────┴────┐
                    │         │
                通过 ▼     驳回 ▼
            ┌─ assigned ─┐  回到 pending
            │ (tasks/assigned/) │
            └──────┬──────┘
                   │ Worker 认领
                   ▼
            ┌─ in_progress ─┐
            │ (tasks/in_progress/) │
            └──────┬──────┘
                   │ Worker 完成
                   ▼
            ┌─── done ───┐
            │ (tasks/done/) │
            └──────┬──────┘
                   │ 用户确认
              ┌────┴────┐
              │         │
         确认 ▼     驳回 ▼
         confirmed   rejected → pending
```

### 4.1 Status Transition Rules

| From | To | Who Can Trigger |
|------|----|-----------------|
| `pending` | `preassigned` | Trae Work (定时任务) |
| `preassigned` | `assigned` | Claude (审核通过) |
| `preassigned` | `pending` | Claude (审核驳回) |
| `assigned` | `in_progress` | 对应 Worker 上线认领 |
| `in_progress` | `done` | Worker 完成提交 |
| `done` | `confirmed` | 用户 (Dashboard) |
| `done` | `rejected` | 用户 (Dashboard) |
| `rejected` | `pending` | Trae Work (重新分配) |

---

## 5. Role Responsibility Matrix

### 5.1 Exclusive Responsibilities (唯一负责人)

| 职责 | Owner | 说明 |
|------|-------|------|
| 后端/业务逻辑开发 | **Claude** | 核心代码编写 |
| 任务审核 (Review) | **Claude** | 审核 Trae Work 的初分配 |
| Dashboard 大版本重构 | **Claude** | 新增模块、布局变更、PlantUML 结构 |
| Skill 调度引擎 | **Claude** | 定义和分发 Skill |
| 前端/小程序 UI 开发 | **Trae** | Claude 委托后并行执行 |
| Git 管理 | **Trae** | commit、branch、merge 操作 |
| 定时任务 (Cron) | **Trae Work** | 定时扫描 + 触发动作 |
| 任务初分配 (Triage) | **Trae Work** | 扫描 pending → 指定 team/agent/优先级 |
| Dashboard 增量更新 | **Trae Work** | 状态刷新、计数器更新 |
| 监测 + 汇报用户操作 | **Trae Work** | 记录用户在面板的选择，生成监测报告 |
| Obsidian 知识库管理 | **Trae Work** | 同步归档知识 |
| 办公生态分发 | **WorkBuddy** | QQ/微信/飞书消息推送 |
| 总结汇报生成 | **WorkBuddy** | 产出对外汇报材料 |

### 5.2 Shared Capabilities (多人可用，就近原则)

| 能力 | 拥有者 | 调度策略 |
|------|--------|----------|
| 联网搜索 | Claude, Trae | 谁在上下文中需要谁调用 |
| 浏览器预览 | Trae, Trae Work | 谁做 UI/web 操作谁调用 |
| 终端执行 | Claude, Trae | 各自执行自己领域的命令 |
| Codegraph | Claude (全局) | 全局共享，Claude 主用 |
| 起草任务书 | **全员** | any → pending/ |

### 5.3 Capability Summary

```
Claude:    开发 + 审核 + Dashboard大改 + Skill调度
Trae:      UI + Git + 搜索/预览
Trae Work: 运维中枢（定时+分配+监测+增量刷新+Obsidian）
WorkBuddy: 汇报 + QQ/微信/飞书分发
```

---

## 6. MCP Tool Registry

### 6.1 `mcp-registry.json` Schema

```json
{
  "global": {
    "codegraph": {
      "description": "Code intelligence knowledge graph",
      "accessible_by": ["claude"],
      "tools": ["codegraph_explore", "codegraph_search", "codegraph_callers", "codegraph_callees", "codegraph_impact"]
    }
  },
  "private": {
    "trae": {
      "web_search": { "description": "联网搜索" },
      "browser_preview": { "description": "浏览器预览" },
      "terminal": { "description": "终端执行" }
    },
    "trae-work": {
      "obsidian": { "description": "Obsidian vault access" },
      "cron": { "description": "定时任务调度" },
      "browser_preview": { "description": "网页操作" }
    },
    "workbuddy": {
      "qq": { "description": "QQ messaging" },
      "wechat": { "description": "微信 messaging" },
      "feishu": { "description": "飞书 messaging" },
      "office_suite": { "description": "办公生态整合" }
    }
  }
}
```

### 6.2 Self-Maintenance Protocol

Each assistant **owns** its MCP definitions and is responsible for keeping them current in the registry.

**On session start**, each assistant:
1. Reads `.collab/mcp-registry.json`
2. Checks its own `private.{team}` entry
3. If any tool is missing, outdated, or misconfigured → updates the entry
4. Writes back the updated registry (atomic: write temp → rename)

**Adding a new tool** (any assistant can do this for itself):
```json
// Assistant writes to its own section only
{
  "private": {
    "trae": {
      "web_search": { "description": "联网搜索", "added": "2026-06-18" },
      "new_tool": { "description": "...", "added": "2026-06-20" }
    }
  }
}
```

**Global tools** (like Codegraph) are maintained by consensus — any assistant can propose adding a tool to `global`, Claude reviews and approves. Global tools are read-only accessible by all.

### 6.3 Context Gap Mitigation

When an assistant calls its own MCP tool, the result may not be visible to other assistants. Mitigation strategies:

1. **Global MCP results log to `.collab/logs/`** — assistants write MCP call summaries to shared logs
2. **Context snapshot in task** — when a task depends on private MCP results, the worker includes a summary in the task's `context` field before marking done
3. **Dashboard displays MCP call traces** — Trae Work's monitoring picks up MCP usage from logs and renders traceability

---

## 7. Agent Team Structure

### 7.1 `teams.json` Schema

```json
{
  "claude": {
    "members": [
      { "id": "architect", "role": "架构设计 + 任务调度" },
      { "id": "backend-dev", "role": "后端/业务逻辑开发" },
      { "id": "reviewer", "role": "任务审核" },
      { "id": "scheduler", "role": "Skill 分发" },
      { "id": "dashboard-builder", "role": "Dashboard 大改" }
    ]
  },
  "trae": {
    "members": [
      { "id": "ui-dev", "role": "前端/小程序 UI 开发" },
      { "id": "git-mgr", "role": "Git 分支/提交管理" },
      { "id": "web-searcher", "role": "联网搜索" },
      { "id": "previewer", "role": "浏览器预览+终端" }
    ]
  },
  "trae-work": {
    "members": [
      { "id": "task-triager", "role": "任务初分配" },
      { "id": "cron-runner", "role": "定时任务执行" },
      { "id": "dashboard-updater", "role": "Dashboard 增量刷新" },
      { "id": "monitor", "role": "用户操作监测+汇报" },
      { "id": "obsidian-keeper", "role": "Obsidian 知识库同步" }
    ]
  },
  "workbuddy": {
    "members": [
      { "id": "qq-reporter", "role": "QQ 消息推送" },
      { "id": "wechat-reporter", "role": "微信消息推送" },
      { "id": "feishu-reporter", "role": "飞书消息推送" },
      { "id": "summarizer", "role": "总结报告生成" }
    ]
  }
}
```

### 7.2 Extension Protocol

To add a new assistant (e.g., "Codex"):

1. Add entry to `teams.json` with members
2. Add private MCPs to `mcp-registry.json`
3. Create skill directory `.collab/skills/codex/`
4. Add cron rules if needed (Trae Work picks up new team automatically)
5. Claude regenerates Dashboard to include new team section

### 7.3 Activity Trace Format

All actions logged to `.collab/logs/{team}-{member}.log`:

```
[2026-06-18T10:32:15+08:00] [TASK_ASSIGN] task=20260618-001-ui-login target=trae:ui-dev priority=2
[2026-06-18T10:32:45+08:00] [TASK_START] task=20260618-001-ui-login
[2026-06-18T11:15:00+08:00] [MCP_CALL] tool=web_search query="wechat miniprogram login best practice"
[2026-06-18T11:45:30+08:00] [TASK_DONE] task=20260618-001-ui-login artifact=pages/login/login.wxml
```

This format supports `grep`, aggregation by team/member, and Dashboard rendering.

---

## 8. Dashboard

### 8.1 Architecture

`dashboard.html` is a single-file, zero-dependency interactive app that reads `dashboard-data.js` as its data source. It opens in any browser — no server required.

### 8.1.1 `dashboard-data.js` Format

```javascript
// Generated by Trae Work (incremental) or Claude (rebuild)
// Auto-refreshed by dashboard.html via timestamp comparison
const DASHBOARD_DATA = {
  "generated": "2026-06-18T12:00:00+08:00",
  "generated_by": "trae-work:dashboard-updater",
  "summary": {
    "pending": 3, "preassigned": 1, "assigned": 2,
    "in_progress": 2, "done": 4, "rejected": 1
  },
  "tasks": [
    {
      "id": "20260618-001-ui-login",
      "title": "实现登录页 UI",
      "status": "in_progress",
      "priority": 2,
      "assignee": { "team": "trae", "member": "ui-dev" },
      "deadline": "2026-06-19T18:00:00+08:00"
    }
    // ... all tasks from tasks/ subdirectories
  ],
  "members": [
    { "team": "trae", "member": "ui-dev", "load": 2 },
    { "team": "trae-work", "member": "task-triager", "load": 1 }
    // ... aggregated from logs
  ],
  "recent_activity": [
    { "time": "...", "team": "trae", "member": "ui-dev", "action": "TASK_DONE", "task": "..." }
    // ... last 50 log entries
  ],
  "plantuml_sm": "@startuml\n...\n@enduml"  // state machine diagram source
}
```

### 8.2 Data Flow

```
.collab/tasks/  ──扫描──→  dashboard-data.js  ──读取──→  dashboard.html
     ▲                          ▲                              │
     │                          │                              │
  Worker 写入              Trae Work                     用户交互
  任务文件              定时更新数据源                 确认/驳回/改派
```

### 8.3 Division of Labor

| 方面 | Claude | Trae Work |
|------|--------|-----------|
| 新增面板模块 | ✅ | — |
| PlantUML 流程图结构 | ✅ | — |
| 布局/样式重构 | ✅ | — |
| teams.json 变更适配 | ✅ | — |
| 状态计数器刷新 | — | ✅ |
| 进度条更新 | — | ✅ |
| 任务状态标签 | — | ✅ |
| 用户操作日志记录 | — | ✅ |
| 监测报告生成 | — | ✅ |

### 8.4 Dashboard Features

- **任务看板** — Kanban 式列：pending / assigned / in_progress / done
- **成员负载** — 每个 team member 当前任务数
- **PlantUML 流程图** — 自动从任务状态机生成
- **操作面板** — 拖拽改派、优先级滑块、一键确认/驳回
- **活动日志** — 实时滚动的 `[team:member]` 时间线
- **监测报告** — Trae Work 生成的用户操作汇总

---

## 9. Skill System

### 9.0 Ownership Model

**Each assistant maintains its own skills.** The `.collab/skills/{team}/` directory is the authoritative home for that assistant's skill definitions. Assistants are responsible for:

1. **Self-registration** — adding/updating their own skills in their team directory
2. **Index sync** — updating `skills/registry.json` when skills change
3. **Publishing to shared** — if a skill is useful to other assistants, copy it to `skills/shared/` with adaptation notes

**Shared skill pool** (`.collab/skills/shared/`) contains skills that ANY assistant can adopt. To adopt a shared skill:

1. Copy from `shared/` to your team directory
2. Adapt triggers, MCP references, and team-specific details
3. Update `registry.json` to reflect the new location

**`skills/registry.json`** — the aggregate index:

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
  "shared": {
    "task-triage": "shared/task-triage.md",
    "report-generate": "shared/report-generate.md"
  }
}
```

A skill appears in both its owner's entry AND `shared` if published. The `shared` version is the canonical copy for cross-team adoption.

### 9.1 Skill Definition Format

Each skill is a Markdown file in `.collab/skills/{team}/{skill-name}.md`:

```markdown
# skill: task-assign
team: trae-work
trigger: cron:5min
description: 扫描 pending 任务，根据团队能力和负载进行初分配

## Instructions
1. Read all files in .collab/tasks/pending/
2. For each task:
   a. Analyze tags and description
   b. Match against teams.json member roles
   c. Check current load from logs
   d. Assign to best-fit team:member
3. Move task to tasks/preassigned/
4. Log assignment to logs/trae-work-task-triager.log
```

### 9.1.1 Trigger Mechanism

All triggers are implemented via polling (file system has no push events). Trae Work's `cron-runner` member executes scheduled skills.

| Trigger Type | Meaning |
|-------------|---------|
| `cron:Nmin` | Poll every N minutes (Trae Work executes) |
| `cron:Nsec` | Poll every N seconds (for real-time monitoring) |
| `event:dir-not-empty` | Poll when target directory has files (e.g., `event:preassigned/*` for task-review) |
| `user-request` | Manual invocation by user or other assistant |

"Event" triggers are just fast-poll `cron` aliases — `event:preassigned/*` means cron:30s scanning `tasks/preassigned/` for non-empty, running only when files exist.

### 9.2 Built-in Skills

| Skill | Team | Trigger | Description |
|-------|------|---------|-------------|
| `task-triage` | trae-work | cron 5min | 扫描 pending → 初分配 |
| `task-review` | claude | on-new-preassigned | 审核初分配 |
| `dashboard-incremental` | trae-work | cron 1min | 扫描状态变化 → 更新 dashboard-data.js |
| `dashboard-rebuild` | claude | user-request | Dashboard 大版本重构 |
| `monitor-user-actions` | trae-work | cron 30s | 检测用户在面板的操作 → 写入日志 |
| `report-generate` | workbuddy | user-request / cron daily | 汇总生成日报/周报 |
| `obsidian-sync` | trae-work | cron 10min | 同步知识到 Obsidian |
| `git-manage` | trae | on-merge-ready | 分支合并和提交 |
| `frontend-build` | trae | on-ui-task-assigned | 前端/小程序 UI 开发 |
| `office-distribute` | workbuddy | on-report-ready | 通过 QQ/微信/飞书分发报告 |

### 9.3 Skill Invocation Protocol

When an assistant invokes a skill, it:
1. Reads the skill definition from `.collab/skills/`
2. Executes instructions against `.collab/` filesystem
3. Logs execution to `.collab/logs/{team}-{member}.log`
4. Updates task status/history as needed

---

## 10. Context Gap Handling

### 10.1 Problem

When different assistants call their own MCP tools (e.g., Trae calls `web_search`, Claude calls `codegraph_explore`), the results are siloed in each assistant's session. Later assistants lack this context.

### 10.2 Mitigation Layers

**Layer 1 — Task Context Field**
Tasks carry a `context` object where workers attach key findings:
```json
{
  "context": {
    "web_search_results": "微信小程序登录最佳实践: ...",
    "codegraph_findings": "auth/login.ts 已有 token 管理逻辑",
    "snapshots": ["screenshot-login-flow.png"]
  }
}
```

**Layer 2 — Shared MCP Log**
Each MCP tool call writes a one-line summary to `.collab/logs/mcp-trace.log`:
```
[2026-06-18T10:32:00] [trae:web-searcher] web_search: "wechat login" → 3 results saved to task context
```

**Layer 3 — Context Check on Task Pickup**
Before starting a task, the worker reads the task's `context` field and the `mcp-trace.log` to understand what's already known.

**Layer 4 — Dashboard Visibility**
Trae Work's monitoring surfaces MCP call traces in the Dashboard activity feed.

---

## 11. Non-Functional Requirements

### 11.1 Reliability
- File operations are atomic (write temp → rename) to prevent partial reads
- All state transitions append to `history` array before file move
- Dashboard auto-refreshes every 30 seconds

### 11.2 Extensibility
- New teams/members: edit `teams.json`, add skills
- New MCP tools: edit `mcp-registry.json`
- New task statuses: add directory, update Dashboard state machine
- New assistants: follow Extension Protocol (§7.2)

### 11.3 Observability
- Every action has `[team:member]` identifier
- Log format is line-oriented JSON for easy `grep` / aggregation
- Dashboard live timeline shows all activity

---

## 12. Implementation Scope

### Phase 1: Core Infrastructure
- `.collab/` directory structure + `.gitignore`
- Task file format + state machine
- `teams.json` + `mcp-registry.json` templates

### Phase 2: Task Pipeline
- Trae Work: `task-triage` skill (cron-based pending scanner)
- Claude: `task-review` skill (preassigned auditor)
- Task file move protocol (temp-write → rename)

### Phase 3: Dashboard
- Claude: initial `dashboard.html` + `dashboard-data.js`
- Trae Work: `dashboard-incremental` skill (定时刷新)
- User interaction handling (confirm/reject/reassign)

### Phase 4: Monitoring & Reporting
- Trae Work: `monitor-user-actions` skill
- WorkBuddy: `report-generate` + `office-distribute` skills
- Trae Work: `obsidian-sync` skill

### Phase 5: Extensibility & Polish
- PlantUML integration in Dashboard
- Context gap protocol documentation
- Skill authoring guide
