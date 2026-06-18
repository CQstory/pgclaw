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
