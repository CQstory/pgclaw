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
