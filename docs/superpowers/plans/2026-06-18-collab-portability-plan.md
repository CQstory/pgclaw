# Collab System Portability — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Transform the `.collab/` collaboration infrastructure into a portable, versioned, open-source package — `template/` + `bin/setup.sh` + docs — installable into any project with one command.

**Architecture:** All current `.collab/` files move under `template/`. A POSIX-compatible `bin/setup.sh` handles install and upgrade. Metadata in `package.json` drives versioning. Runtime state stays git-ignored per user's chosen strategy.

**Tech Stack:** POSIX sh (setup.sh), JSON (config), Markdown (docs), plain HTML/JS (dashboard).

---

## File Structure Map

```
d:\桌面\虾\
├── template/
│   └── .collab/
│       ├── project.json              ← Task 7 (placeholder, filled by setup)
│       ├── teams.json                ← Task 2 (moved from root)
│       ├── mcp-registry.json         ← Task 2 (moved)
│       ├── dashboard.html            ← Task 2 (moved)
│       ├── skills/                   ← Task 2 (moved)
│       │   ├── registry.json
│       │   ├── claude/
│       │   ├── trae/
│       │   ├── trae-work/
│       │   └── workbuddy/
│       └── docs/
│           ├── TASK_TEMPLATE.json    ← Task 2 (moved)
│           └── TASK_FORMAT.md        ← Task 2 (moved)
├── bin/
│   └── setup.sh                      ← Task 8 (install + upgrade)
├── docs/                             ← Task 9-11 (new docs, separate from template)
│   ├── QUICKSTART.md
│   ├── ARCHITECTURE.md
│   └── CONTRIBUTING.md
├── package.json                      ← Task 3
├── LICENSE                           ← Task 4 (MIT)
├── README.md                         ← Task 5
├── CHANGELOG.md                      ← Task 6
└── .gitignore                        ← Task 12 (update for new structure)
```

Runtime (still in project root `.collab/` after install, gitignored per strategy):
```
.collab/
├── tasks/
├── logs/
├── reports/
└── dashboard-data.js
```

---

### Task 1: Create package directory scaffolding

**Files:**
- Create: `template/.collab/` (empty parent)
- Create: `bin/`
- Create: `docs/` (root-level docs, separate from template)

- [ ] **Step 1: Create directories**

```bash
mkdir -p template/.collab
mkdir -p bin
# root-level docs/ already exists — verify
ls docs/
```

- [ ] **Step 2: Verify structure**

```bash
ls -d template/.collab bin docs
```
Expected: all three paths exist.

---

### Task 2: Move .collab/ config files into template/

**Files:**
- Move: `.collab/*` → `template/.collab/*` (except runtime dirs: tasks/, logs/, reports/)
- Keep: empty `.collab/` at root (will be recreated by setup or left as is)

- [ ] **Step 1: Move all config files to template/**

```bash
# Move config files (not runtime dirs)
mv .collab/teams.json template/.collab/
mv .collab/mcp-registry.json template/.collab/
mv .collab/dashboard.html template/.collab/
mv .collab/dashboard-data.js template/.collab/ 2>/dev/null || true
mv .collab/skills template/.collab/
mv .collab/docs template/.collab/
```

- [ ] **Step 2: Verify moved files exist in template/**

```bash
find template/.collab -type f | sort
```
Expected output includes teams.json, mcp-registry.json, dashboard.html, all skills, docs.

- [ ] **Step 3: Verify old locations are gone**

```bash
ls .collab/teams.json 2>/dev/null && echo "FAIL: still exists" || echo "OK: moved"
ls .collab/mcp-registry.json 2>/dev/null && echo "FAIL" || echo "OK"
ls .collab/dashboard.html 2>/dev/null && echo "FAIL" || echo "OK"
ls .collab/skills 2>/dev/null && echo "FAIL" || echo "OK"
ls .collab/docs 2>/dev/null && echo "FAIL" || echo "OK"
```

- [ ] **Step 4: Remove empty runtime dirs from template (they should not exist in template)**

```bash
# template/ should NOT have tasks/, logs/, reports/
rm -rf template/.collab/tasks template/.collab/logs template/.collab/reports 2>/dev/null || true
# Also remove dashboard-data.js from template — it's generated at install
rm -f template/.collab/dashboard-data.js 2>/dev/null || true
```

- [ ] **Step 5: Commit**

```bash
git add -A
git commit -m "refactor: move .collab/ config into template/.collab/"
```

---

### Task 3: Create package.json

**Files:**
- Create: `package.json`

- [ ] **Step 1: Write package.json**

```json
{
  "name": "collab-system",
  "version": "1.0.0",
  "description": "Multi-AI Agent collaboration system — file-based, asynchronous task coordination for Claude, Trae, Trae Work, and WorkBuddy",
  "bin": {
    "setup-collab": "./bin/setup.sh"
  },
  "files": [
    "template/",
    "bin/",
    "docs/",
    "README.md",
    "LICENSE",
    "CHANGELOG.md"
  ],
  "keywords": [
    "ai-agent",
    "collaboration",
    "multi-agent",
    "task-management",
    "claude",
    "trae",
    "workbuddy"
  ],
  "license": "MIT",
  "repository": {
    "type": "git",
    "url": "https://github.com/user/collab-system"
  }
}
```

- [ ] **Step 2: Validate JSON**

```bash
python -c "import json; json.load(open('package.json')); print('OK')"
```

- [ ] **Step 3: Commit**

```bash
git add package.json
git commit -m "feat: add package.json"
```

---

### Task 4: Create LICENSE (MIT)

**Files:**
- Create: `LICENSE`

- [ ] **Step 1: Write LICENSE**

```
MIT License

Copyright (c) 2026 Collab System Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

- [ ] **Step 2: Commit**

```bash
git add LICENSE
git commit -m "feat: add MIT license"
```

---

### Task 5: Create README.md

**Files:**
- Create: `README.md`

- [ ] **Step 1: Write README.md**

```markdown
# 🤖 Collab System

**Multi-AI Agent collaboration system** — file-based, asynchronous task coordination.

Claude (主力开发), Trae (UI+Git), Trae Work (运维中枢), and WorkBuddy (办公汇报) coordinate through a shared `.collab/` directory. The filesystem is the message bus.

## Quick Install

```bash
git clone https://github.com/user/collab-system.git
cd collab-system
./bin/setup.sh /path/to/your-project
```

That's it. Open `.collab/dashboard.html` in your browser to see the progress panel.

## How It Works

1. **Any assistant writes a task** → `.collab/tasks/pending/`
2. **Trae Work scans & triages** → assigns to best team member
3. **Claude reviews** → approves or rejects
4. **Worker picks up** → executes and marks done
5. **You confirm/reject** → via interactive Dashboard

All communication through `.collab/tasks/` (task files) and `.collab/logs/` (activity traces). No server, no API, no real-time coupling.

## Assistant Roles

| Assistant | Role | Key MCPs |
|-----------|------|----------|
| **Claude** | Backend dev, task review, dashboard, skill scheduling | Codegraph, Agent, Skill, Workflow |
| **Trae** | Frontend/UI, Git management, web search, preview | WebSearch, Browser, Terminal |
| **Trae Work** | Cron, task triage, monitoring, Obsidian sync | Cron, Obsidian, Browser |
| **WorkBuddy** | Reports, QQ/WeChat/Feishu distribution | QQ, WeChat, Feishu |

## Upgrade

```bash
./bin/setup.sh /path/to/your-project --upgrade
```

Upgrades never touch your runtime data (tasks, logs, reports).

## Documentation

- [Quick Start](docs/QUICKSTART.md) — 5-minute onboarding
- [Architecture](docs/ARCHITECTURE.md) — system design
- [Task Format](template/.collab/docs/TASK_FORMAT.md) — task JSON schema
- [Contributing](docs/CONTRIBUTING.md) — how to contribute

## License

MIT
```

- [ ] **Step 2: Commit**

```bash
git add README.md
git commit -m "feat: add README.md"
```

---

### Task 6: Create CHANGELOG.md

**Files:**
- Create: `CHANGELOG.md`

- [ ] **Step 1: Write CHANGELOG.md**

```markdown
# Changelog

## [1.0.0] — 2026-06-18

### Added
- `.collab/` task pipeline with 7-status state machine
- Interactive Dashboard with Kanban, PlantUML, activity log, member load
- Teams: Claude (5 members), Trae (4), Trae Work (5), WorkBuddy (4)
- 10 skill definitions across 4 teams
- MCP tool registry with global + private sections
- Self-maintenance protocol for skills and MCPs
- `bin/setup.sh` one-command installer with interactive prompts
- 4 Git tracking strategies (config-only, tasks+logs, all, none)
- Upgrade mechanism with skip-list protection for user data
- `project.json` with assistant auto-registration
- MIT license
```

- [ ] **Step 2: Commit**

```bash
git add CHANGELOG.md
git commit -m "feat: add CHANGELOG.md"
```

---

### Task 7: Create template/.collab/project.json placeholder

**Files:**
- Create: `template/.collab/project.json`

- [ ] **Step 1: Write project.json placeholder**

```json
{
  "name": "",
  "type": "",
  "description": "",
  "created": "",
  "system_version": "",
  "install_source": "",
  "git_tracking": "",
  "assistants": []
}
```

- [ ] **Step 2: Validate JSON**

```bash
python -c "import json; json.load(open('template/.collab/project.json')); print('OK')"
```

- [ ] **Step 3: Commit**

```bash
git add template/.collab/project.json
git commit -m "feat: add project.json placeholder"
```

---

### Task 8: Create bin/setup.sh (install + upgrade script)

**Files:**
- Create: `bin/setup.sh`

This is the primary deliverable. A POSIX-compatible shell script that handles both `install` and `--upgrade` modes.

- [ ] **Step 1: Write bin/setup.sh**

```bash
#!/bin/sh
# collab-system setup — install or upgrade the multi-agent collaboration system
# Usage: ./bin/setup.sh <target-directory> [--upgrade]
# POSIX sh + Git Bash compatible

set -e

# === Colors (ANSI) ===
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# === Banner ===
echo ""
echo "${CYAN}╔══════════════════════════════════════╗${NC}"
echo "${CYAN}║    🤖 Collab System Installer       ║${NC}"
echo "${CYAN}╚══════════════════════════════════════╝${NC}"
echo ""

# === Parse arguments ===
MODE="install"
TARGET=""

for arg in "$@"; do
  case "$arg" in
    --upgrade|-u)
      MODE="upgrade"
      ;;
    --help|-h)
      echo "Usage: ./bin/setup.sh <target-directory> [--upgrade]"
      echo ""
      echo "  target-directory   Path to the project to install into"
      echo "  --upgrade          Upgrade an existing installation"
      exit 0
      ;;
    *)
      if [ -z "$TARGET" ]; then
        TARGET="$arg"
      fi
      ;;
  esac
done

if [ -z "$TARGET" ]; then
  echo "${RED}❌ 缺少参数: 目标项目路径${NC}"
  echo "Usage: ./bin/setup.sh <target-directory> [--upgrade]"
  exit 1
fi

# === Resolve paths ===
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
TEMPLATE_DIR="$PROJECT_ROOT/template/.collab"

# Resolve target to absolute path
case "$TARGET" in
  /*) TARGET_DIR="$TARGET" ;;
  .|./) TARGET_DIR="$(pwd)" ;;
  *) TARGET_DIR="$(cd "$TARGET" 2>/dev/null && pwd || echo "")" ;;
esac

# === Detect environment ===
echo "${BLUE}🔍 检测目标: $TARGET_DIR${NC}"

# Check if target exists
if [ ! -d "$TARGET_DIR" ]; then
  echo "${RED}❌ 目录不存在: $TARGET_DIR${NC}"
  exit 1
fi

# Check if target is a git repo
IS_GIT="no"
if [ -d "$TARGET_DIR/.git" ]; then
  IS_GIT="yes"
fi

# Check if already installed
IS_INSTALLED="no"
CURRENT_VERSION=""
if [ -f "$TARGET_DIR/.collab/project.json" ]; then
  IS_INSTALLED="yes"
  # Try to extract version
  CURRENT_VERSION=$(python3 -c "import json; print(json.load(open('$TARGET_DIR/.collab/project.json'))['system_version'])" 2>/dev/null || echo "unknown")
fi

# Get new version from package.json
NEW_VERSION=$(python3 -c "import json; print(json.load(open('$PROJECT_ROOT/package.json'))['version'])" 2>/dev/null || echo "0.0.0")

echo "  Git 仓库: $(if [ "$IS_GIT" = "yes" ]; then echo "${GREEN}✅${NC}"; else echo "${YELLOW}⚠️  否${NC}"; fi)"
echo "  已安装: $(if [ "$IS_INSTALLED" = "yes" ]; then echo "${GREEN}✅ (v$CURRENT_VERSION)${NC}"; else echo "❌"; fi)"

# === UPGRADE MODE ===
if [ "$MODE" = "upgrade" ]; then
  if [ "$IS_INSTALLED" != "yes" ]; then
    echo "${RED}❌ 未找到 .collab/project.json — 请先运行安装${NC}"
    exit 1
  fi

  if [ "$CURRENT_VERSION" = "$NEW_VERSION" ]; then
    echo "${GREEN}✅ 已是最新版本 v$CURRENT_VERSION${NC}"
    exit 0
  fi

  echo ""
  echo "${BLUE}📦 升级: v$CURRENT_VERSION → v$NEW_VERSION${NC}"
  echo ""

  # Compare template vs installed
  echo "变更清单:"
  CHANGED=0
  for src in $(cd "$TEMPLATE_DIR" && find . -type f | sort); do
    rel="${src#./}"
    dst="$TARGET_DIR/.collab/$rel"

    # Skip user data
    case "$rel" in
      tasks/*|logs/*|reports/*|dashboard-data.js|project.json) continue ;;
    esac

    if [ ! -f "$dst" ]; then
      echo "  ${GREEN}+${NC} $rel ${GREEN}[新增]${NC}"
      CHANGED=$((CHANGED + 1))
    elif ! cmp -s "$TEMPLATE_DIR/$rel" "$dst"; then
      echo "  ${YELLOW}~${NC} $rel ${YELLOW}[已修改]${NC}"
      CHANGED=$((CHANGED + 1))
    else
      # Unchanged — skip (don't even show)
      :
    fi
  done

  echo "  ${BLUE}=${NC} .collab/tasks/ ${BLUE}[跳过]${NC}"
  echo "  ${BLUE}=${NC} .collab/logs/ ${BLUE}[跳过]${NC}"
  echo "  ${BLUE}=${NC} .collab/reports/ ${BLUE}[跳过]${NC}"

  if [ "$CHANGED" -eq 0 ]; then
    echo ""
    echo "${GREEN}✅ 无变更${NC}"
    exit 0
  fi

  echo ""
  printf "应用 $CHANGED 项变更? [Y/n] "
  read -r CONFIRM
  if [ "$CONFIRM" = "n" ] || [ "$CONFIRM" = "N" ]; then
    echo "❌ 已取消"
    exit 0
  fi

  APPLIED=0
  SKIPPED=0
  for src in $(cd "$TEMPLATE_DIR" && find . -type f | sort); do
    rel="${src#./}"
    dst="$TARGET_DIR/.collab/$rel"

    case "$rel" in
      tasks/*|logs/*|reports/*|dashboard-data.js|project.json) continue ;;
    esac

    if [ ! -f "$dst" ]; then
      # New file — auto-apply
      mkdir -p "$(dirname "$dst")"
      cp "$TEMPLATE_DIR/$rel" "$dst"
      APPLIED=$((APPLIED + 1))
    elif ! cmp -s "$TEMPLATE_DIR/$rel" "$dst"; then
      # Modified — ask
      printf "  覆盖 $rel? [y/N/diff] "
      read -r CHOICE
      case "$CHOICE" in
        y|Y)
          cp "$TEMPLATE_DIR/$rel" "$dst"
          APPLIED=$((APPLIED + 1))
          ;;
        diff|d)
          diff -u "$dst" "$TEMPLATE_DIR/$rel" || true
          printf "  仍覆盖? [y/N] "
          read -r CHOICE2
          if [ "$CHOICE2" = "y" ] || [ "$CHOICE2" = "Y" ]; then
            cp "$TEMPLATE_DIR/$rel" "$dst"
            APPLIED=$((APPLIED + 1))
          else
            SKIPPED=$((SKIPPED + 1))
          fi
          ;;
        *)
          SKIPPED=$((SKIPPED + 1))
          ;;
      esac
    fi
  done

  # Update version in project.json
  python3 -c "
import json
p = json.load(open('$TARGET_DIR/.collab/project.json'))
p['system_version'] = '$NEW_VERSION'
json.dump(p, open('$TARGET_DIR/.collab/project.json', 'w'), indent=2, ensure_ascii=False)
" 2>/dev/null || echo "${YELLOW}⚠️  无法更新版本号${NC}"

  echo ""
  echo "${GREEN}✅ 升级完成 — $APPLIED 应用, $SKIPPED 跳过${NC}"
  exit 0
fi

# === INSTALL MODE ===
if [ "$IS_INSTALLED" = "yes" ]; then
  echo "${YELLOW}⚠️  已检测到现有安装 (v$CURRENT_VERSION)${NC}"
  printf "重新安装? [y/N] "
  read -r REINSTALL
  if [ "$REINSTALL" != "y" ] && [ "$REINSTALL" != "Y" ]; then
    echo "💡 使用 --upgrade 进行升级"
    exit 0
  fi
fi

echo ""

# === Interactive questions ===
echo "${CYAN}📋 项目信息:${NC}"

# Project name
DEFAULT_NAME=$(basename "$TARGET_DIR")
printf "  名称 [$DEFAULT_NAME]: "
read -r PROJECT_NAME
PROJECT_NAME="${PROJECT_NAME:-$DEFAULT_NAME}"

# Project type
echo "  类型:"
echo "    [1] web-app"
echo "    [2] mini-program"
echo "    [3] cli"
echo "    [4] lib"
echo "    [5] other"
printf "  选择 [2]: "
read -r TYPE_CHOICE
case "$TYPE_CHOICE" in
  1) PROJECT_TYPE="web-app" ;;
  3) PROJECT_TYPE="cli" ;;
  4) PROJECT_TYPE="lib" ;;
  5) PROJECT_TYPE="other" ;;
  *) PROJECT_TYPE="mini-program" ;;
esac

# Description
printf "  描述 (可选): "
read -r PROJECT_DESC

echo ""

# === Git tracking strategy ===
echo "${CYAN}🔄 Git 跟踪:${NC}"
echo "  [1] 仅配置 (teams, schema, skills, dashboard)"
echo "  [2] 任务+日志+配置 (可追溯协作记录)"
echo "  [3] 全部跟踪 (完整审计)"
echo "  [4] 完全排除 (.collab/ 纯本地)"
printf "  选择 [2]: "
read -r GIT_CHOICE
case "$GIT_CHOICE" in
  1) GIT_STRATEGY="config-only" ;;
  3) GIT_STRATEGY="all" ;;
  4) GIT_STRATEGY="none" ;;
  *) GIT_STRATEGY="tasks+logs" ;;
esac

echo ""

# === Copy template ===
echo "${BLUE}📁 复制模板...${NC}"
# Clean existing if reinstalling
if [ -d "$TARGET_DIR/.collab" ]; then
  # Only remove config files, keep runtime data
  rm -rf "$TARGET_DIR/.collab/skills" 2>/dev/null || true
  rm -rf "$TARGET_DIR/.collab/docs" 2>/dev/null || true
  rm -f "$TARGET_DIR/.collab/teams.json" 2>/dev/null || true
  rm -f "$TARGET_DIR/.collab/mcp-registry.json" 2>/dev/null || true
  rm -f "$TARGET_DIR/.collab/dashboard.html" 2>/dev/null || true
fi

# Copy all template files
for src in $(cd "$TEMPLATE_DIR" && find . -type f | sort); do
  rel="${src#./}"
  dst="$TARGET_DIR/.collab/$rel"

  # Skip project.json (will be written separately)
  case "$rel" in project.json) continue ;; esac

  mkdir -p "$(dirname "$dst")"
  cp "$TEMPLATE_DIR/$rel" "$dst"
done

echo "${GREEN}✅ .collab/ → $TARGET_DIR/.collab/${NC}"

# === Create runtime directories ===
echo "${BLUE}📁 创建运行时目录...${NC}"
mkdir -p "$TARGET_DIR/.collab/tasks/pending"
mkdir -p "$TARGET_DIR/.collab/tasks/preassigned"
mkdir -p "$TARGET_DIR/.collab/tasks/assigned"
mkdir -p "$TARGET_DIR/.collab/tasks/in_progress"
mkdir -p "$TARGET_DIR/.collab/tasks/done"
mkdir -p "$TARGET_DIR/.collab/tasks/rejected"
mkdir -p "$TARGET_DIR/.collab/logs"
mkdir -p "$TARGET_DIR/.collab/reports"

# Create empty dashboard-data.js
cat > "$TARGET_DIR/.collab/dashboard-data.js" << 'JSEOF'
const DASHBOARD_DATA = {
  "generated": "",
  "generated_by": "",
  "summary": { "pending": 0, "preassigned": 0, "assigned": 0, "in_progress": 0, "done": 0, "rejected": 0 },
  "tasks": [],
  "members": [],
  "recent_activity": [],
  "plantuml_sm": "@startuml\nstart\n:No tasks yet;\nstop\n@enduml"
};
JSEOF

echo "${GREEN}✅ 运行时目录已创建${NC}"

# === Fill project.json ===
echo "${BLUE}📋 写入 project.json...${NC}"
INSTALL_TIME=$(date -u +"%Y-%m-%dT%H:%M:%SZ" 2>/dev/null || date +"%Y-%m-%dT%H:%M:%S%z")
# Get remote URL for install_source
INSTALL_SOURCE=""
if [ -d "$PROJECT_ROOT/.git" ]; then
  INSTALL_SOURCE=$(cd "$PROJECT_ROOT" && git remote get-url origin 2>/dev/null || echo "local")
fi
INSTALL_SOURCE="${INSTALL_SOURCE:-local}"

python3 -c "
import json
p = json.load(open('$TEMPLATE_DIR/project.json'))
p['name'] = '$PROJECT_NAME'
p['type'] = '$PROJECT_TYPE'
p['description'] = '$PROJECT_DESC'
p['created'] = '$INSTALL_TIME'
p['system_version'] = '$NEW_VERSION'
p['install_source'] = '$INSTALL_SOURCE'
p['git_tracking'] = '$GIT_STRATEGY'
json.dump(p, open('$TARGET_DIR/.collab/project.json', 'w'), indent=2, ensure_ascii=False)
" 2>/dev/null || {
  # Fallback: manual JSON construction
  cat > "$TARGET_DIR/.collab/project.json" << JSONEOF
{
  "name": "$PROJECT_NAME",
  "type": "$PROJECT_TYPE",
  "description": "$PROJECT_DESC",
  "created": "$INSTALL_TIME",
  "system_version": "$NEW_VERSION",
  "install_source": "$INSTALL_SOURCE",
  "git_tracking": "$GIT_STRATEGY",
  "assistants": []
}
JSONEOF
}
echo "${GREEN}✅ project.json 已写入${NC}"

# === Merge .gitignore ===
echo "${BLUE}📝 合并 .gitignore...${NC}"

GITIGNORE="$TARGET_DIR/.gitignore"
COLLAB_HEADER="# Collab System (added by collab-system setup)"
ADDED=0

add_rule() {
  local rule="$1"
  if [ -f "$GITIGNORE" ] && grep -qF "$rule" "$GITIGNORE"; then
    echo "  ${YELLOW}⏭${NC}  已存在: $rule"
  else
    if [ $ADDED -eq 0 ]; then
      # Add header before first rule
      printf "\n%s\n" "$COLLAB_HEADER" >> "$GITIGNORE"
    fi
    echo "$rule" >> "$GITIGNORE"
    ADDED=$((ADDED + 1))
    echo "  ${GREEN}+${NC} $rule"
  fi
}

case "$GIT_STRATEGY" in
  config-only)
    add_rule ".collab/tasks/"
    add_rule ".collab/logs/"
    add_rule ".collab/reports/"
    add_rule ".collab/dashboard-data.js"
    ;;
  tasks+logs)
    add_rule ".collab/reports/"
    add_rule ".collab/dashboard-data.js"
    ;;
  all)
    echo "  ${BLUE}ℹ${NC}   全部跟踪 — 不添加忽略规则"
    ;;
  none)
    add_rule ".collab/"
    ;;
esac

echo "${GREEN}✅ .gitignore 已更新 ($ADDED 条规则)${NC}"

# === Done ===
echo ""
echo "${GREEN}╔══════════════════════════════════════╗${NC}"
echo "${GREEN}║       ✅ 安装完成                    ║${NC}"
echo "${GREEN}╚══════════════════════════════════════╝${NC}"
echo ""
echo "${CYAN}🚀 下一步:${NC}"
echo "  1. 检查 teams.json 调整团队成员"
echo "  2. 各助手上线后自动注册 MCP 和 Skill"
echo "  3. 打开 .collab/dashboard.html 查看进度面板"
echo ""
```

- [ ] **Step 2: Make setup.sh executable**

```bash
chmod +x bin/setup.sh
```

- [ ] **Step 3: Dry-run syntax check**

```bash
sh -n bin/setup.sh && echo "Syntax OK" || echo "SYNTAX ERROR"
```
Expected: `Syntax OK`

- [ ] **Step 4: Test --help output**

```bash
sh bin/setup.sh --help
```
Expected: shows usage info.

- [ ] **Step 5: Commit**

```bash
git add bin/setup.sh
git commit -m "feat: add bin/setup.sh installer with install and upgrade modes"
```

---

### Task 9: Create docs/QUICKSTART.md

**Files:**
- Create: `docs/QUICKSTART.md`

- [ ] **Step 1: Write QUICKSTART.md**

```markdown
# Quick Start — 5 分钟上手

## 1. 安装

```bash
git clone https://github.com/user/collab-system.git
cd collab-system
./bin/setup.sh /path/to/your-project
```

按提示输入项目名称、类型，选择 Git 跟踪策略。

## 2. 首次使用

安装后，`.collab/` 目录已创建：

```
your-project/
├── .collab/
│   ├── dashboard.html    ← 打开这个看进度
│   ├── teams.json        ← 检查团队配置
│   ├── tasks/            ← 任务书放这里
│   └── skills/           ← 各助手 Skill
└── .gitignore            ← 已自动合并
```

## 3. 写第一个任务

在 `.collab/tasks/pending/` 创建 JSON 文件：

```json
{
  "id": "20260618-001-hello",
  "title": "实现 Hello World",
  "description": "创建项目入口文件",
  "status": "pending",
  "priority": 2,
  "author": { "team": "claude", "member": "architect" },
  "assignee": null,
  "reviewer": null,
  "created": "2026-06-18T10:00:00+08:00",
  "deadline": null,
  "tags": ["backend"],
  "context": {},
  "history": []
}
```

## 4. 查看进度

浏览器打开 `.collab/dashboard.html`，可以看到：
- 📋 任务看板（拖拽改派）
- 📊 PlantUML 状态机
- 👥 成员负载
- 📜 活动日志

## 5. 升级

```bash
./bin/setup.sh /path/to/your-project --upgrade
```

升级永远不会修改你的任务、日志和报告数据。

## 任务流转自动化

各助手根据 Skill 定义自动处理任务：

| 步骤 | 执行者 | 触发 |
|------|--------|------|
| 写任务书 | 任意助手 | 手动 |
| 初分配 | Trae Work | cron 5min |
| 审核 | Claude | 检测 preassigned/ |
| 执行 | 对应 Worker | 认领 assigned/ |
| 确认 | 你 | Dashboard |

## 常见问题

**Q: 任务没有被自动分配？**
A: 确保 Trae Work 在线且其 Skill 定时任务在运行。

**Q: Dashboard 显示空白？**
A: 刷新浏览器，确认 `dashboard-data.js` 存在。Trae Work 会定时更新。

**Q: 如何添加新助手？**
A: 编辑 `teams.json` 添加团队，创建 `skills/{team}/` 目录。详见 [架构文档](ARCHITECTURE.md)。
```

- [ ] **Step 2: Commit**

```bash
git add docs/QUICKSTART.md
git commit -m "feat: add QUICKSTART.md"
```

---

### Task 10: Create docs/ARCHITECTURE.md

**Files:**
- Create: `docs/ARCHITECTURE.md`

- [ ] **Step 1: Write ARCHITECTURE.md**

```markdown
# Architecture

The Collab System is a file-based, asynchronous multi-agent coordination framework. See the [full design spec](superpowers/specs/2026-06-18-multi-agent-collaboration-design.md) for details.

## Overview

Four AI assistant instances coordinate through a shared `.collab/` directory. There is no server, no API, no real-time protocol. The filesystem is the message bus.

```
┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐
│  Claude  │ │   Trae   │ │Trae Work │ │WorkBuddy │
└────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘
     └─────────────┴────────────┴────────────┘
                        │
                 ┌──────▼──────┐
                 │  .collab/   │
                 │  (files)    │
                 └──────┬──────┘
                        │
                 ┌──────▼──────┐
                 │   用户 👤    │
                 │ dashboard   │
                 └─────────────┘
```

## Core Concepts

### Task Pipeline
Tasks flow through 7 statuses: `pending → preassigned → assigned → in_progress → done → confirmed/rejected`

### Agent Teams
Each assistant has a `teams.json`-defined set of members with specific roles. Actions are logged as `[team:member]` for full traceability.

### MCP Registry
`mcp-registry.json` catalogs all available tools across assistants, split into `global` (shared) and `private` (assistant-specific). Each assistant self-maintains its own entries.

### Skills
Markdown files in `.collab/skills/{team}/` define automated behaviors. Trae Work's cron-runner polls for triggers.

### Dashboard
Single-file HTML app (`dashboard.html`) reads `dashboard-data.js` for state. No build step, no dependencies.

## Directory Map

```
.collab/
├── tasks/            ← JSON task files, move between status dirs
├── logs/             ← Activity traces [team:member]
├── reports/          ← Generated reports
├── skills/           ← Skill definitions per team
├── teams.json        ← Team and member definitions
├── mcp-registry.json ← MCP tool catalog
├── project.json      ← Project metadata
├── dashboard.html    ← Interactive progress panel
└── dashboard-data.js ← Auto-generated data for dashboard
```

## Extending

To add a new assistant:
1. Edit `teams.json` — add team + members
2. Edit `mcp-registry.json` — add private MCP tools
3. Create `.collab/skills/{team}/` — add skill files
4. Claude regenerates Dashboard to include new team
```

- [ ] **Step 2: Commit**

```bash
git add docs/ARCHITECTURE.md
git commit -m "feat: add ARCHITECTURE.md"
```

---

### Task 11: Create docs/CONTRIBUTING.md

**Files:**
- Create: `docs/CONTRIBUTING.md`

- [ ] **Step 1: Write CONTRIBUTING.md**

```markdown
# Contributing

## Ways to Contribute

- **Add a skill** — write a new `.md` skill file and publish to `shared/`
- **Improve the Dashboard** — enhance `dashboard.html` with new features
- **Fix bugs** — found an issue in setup.sh or the task pipeline? PR welcome
- **Add MCP support** — register new tools in `mcp-registry.json`
- **Document** — improve docs, add examples, translate

## Development

```bash
git clone https://github.com/user/collab-system.git
cd collab-system
```

The `template/` directory is the source of truth for installed files. Test changes by running the installer against a test project:

```bash
./bin/setup.sh /tmp/test-project
```

## Testing setup.sh

```bash
# Syntax check
sh -n bin/setup.sh

# Test help
sh bin/setup.sh --help

# Test install (dry run by inspecting output)
mkdir -p /tmp/test-install
./bin/setup.sh /tmp/test-install
ls -la /tmp/test-install/.collab/

# Test upgrade
# (bump version in package.json first)
./bin/setup.sh /tmp/test-install --upgrade

# Cleanup
rm -rf /tmp/test-install
```

## Skill Format

Skills are Markdown files with YAML-like frontmatter:

```markdown
# skill: skill-name

**team:** team-name
**member:** member-id
**trigger:** cron:5min | event:dir/* | user-request
**description:** What this skill does

## Instructions
1. Step one
2. Step two
```

## Release Process

1. Update `CHANGELOG.md`
2. Bump version: `npm version patch|minor|major`
3. Tag and push: `git push --tags origin main`
4. Create GitHub Release from tag
```

- [ ] **Step 2: Commit**

```bash
git add docs/CONTRIBUTING.md
git commit -m "feat: add CONTRIBUTING.md"
```

---

### Task 12: Update root .gitignore for new structure

**Files:**
- Modify: `.gitignore`

The current `.gitignore` has task-specific rules from the original install. After moving config to `template/`, the root `.gitignore` should be for the **collab-system package itself**, not for installed projects.

- [ ] **Step 1: Rewrite .gitignore for the package**

```bash
cat > .gitignore << 'EOF'
# Superpowers brainstorming artifacts
.superpowers/

# Installed project artifacts (only relevant when testing setup.sh locally)
.collab/
EOF
```

- [ ] **Step 2: Verify**

```bash
cat .gitignore
```
Expected: `.superpowers/` and `.collab/` (package-level, not project-level).

- [ ] **Step 3: Commit**

```bash
git add .gitignore
git commit -m "chore: update .gitignore for package structure"
```

---

### Task 13: Test install on current project + final commit

**Files:**
- Run: `bin/setup.sh` on the current directory

- [ ] **Step 1: Run setup on current project**

```bash
# Install into current directory (re-install mode)
echo "2" | sh bin/setup.sh . 2>&1 || true
# We expect it to detect existing install and prompt for reinstall
```

- [ ] **Step 2: Verify the installed .collab/ matches template/**

```bash
# Config files should be identical
diff template/.collab/teams.json .collab/teams.json && echo "teams.json: OK"
diff template/.collab/mcp-registry.json .collab/mcp-registry.json && echo "mcp-registry.json: OK"
diff template/.collab/dashboard.html .collab/dashboard.html && echo "dashboard.html: OK"
diff -r template/.collab/skills .collab/skills && echo "skills/: OK"
diff -r template/.collab/docs .collab/docs && echo "docs/: OK"
```

- [ ] **Step 3: Verify runtime directories exist**

```bash
for d in tasks/{pending,preassigned,assigned,in_progress,done,rejected} logs reports; do
  if [ -d ".collab/$d" ]; then echo "✅ .collab/$d"; else echo "❌ MISSING .collab/$d"; fi
done
```

- [ ] **Step 4: Verify project.json was created**

```bash
python3 -c "import json; p=json.load(open('.collab/project.json')); print(f'project.json: {p[\"name\"]} v{p[\"system_version\"]} tracking={p[\"git_tracking\"]}')"
```

- [ ] **Step 5: Verify dashboard-data.js was created**

```bash
head -3 .collab/dashboard-data.js
```
Expected: `const DASHBOARD_DATA = {`

- [ ] **Step 6: Final commit**

```bash
git add -A
git commit -m "feat: complete portability transformation

- Moved config to template/.collab/
- Added bin/setup.sh with install and --upgrade modes
- Interactive prompts for project name, type, git strategy
- 4 git tracking strategies (config-only, tasks+logs, all, none)
- project.json with auto-fill and assistant registration
- Documentation: README, QUICKSTART, ARCHITECTURE, CONTRIBUTING
- Package metadata: package.json, LICENSE (MIT), CHANGELOG
- Reinstalled into current project for verification

Co-Authored-By: Claude <noreply@anthropic.com>"
```

- [ ] **Step 7: Show final file tree**

```bash
find . -maxdepth 3 -not -path './.git/*' -not -path './.superpowers/*' -not -path './.collab/tasks/*' -not -path './.collab/logs/*' -not -path './.collab/reports/*' -type f | sort
```
