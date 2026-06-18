# skill: git-manage

**team:** trae
**member:** git-mgr
**trigger:** event:done/* with tags=["git","merge","release"] | user-request
**description:** Git branch management - merge completed feature branches, handle conflicts, tag releases

## Preconditions
- Task assigned to `trae:git-mgr` or tags include "git"
- Trae has RunCommand tool access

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
Log RunCommand calls to `.collab/logs/mcp-trace.log`:
```
[ISO8601] [trae:git-mgr] RunCommand: "git merge feature/login" -> success
```

## Postconditions
- Git operation completed
- Task moved to done/
- MCP trace logged
