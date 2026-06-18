# skill: obsidian-sync

**team:** trae-work
**member:** obsidian-keeper
**trigger:** cron:10min
**description:** 同步协作系统的知识到 Obsidian vault — 任务摘要、决策记录、知识库更新

## Preconditions
- Trae Work has obsidian-cli and obsidian-markdown tools available
- Obsidian vault path is configured (check `.collab/mcp-registry.json` → `private.trae-work.obsidian-cli`)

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
Use obsidian-cli and obsidian-markdown to write notes to the configured vault.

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
