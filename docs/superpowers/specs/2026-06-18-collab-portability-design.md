# Collab System — Portability & Distribution Design

**Date:** 2026-06-18
**Status:** Approved
**Depends on:** [Multi-Agent Collaboration System Design](../specs/2026-06-18-multi-agent-collaboration-design.md)

---

## 1. Goal

Transform the `.collab/` collaboration infrastructure into a portable, versioned, open-source package that can be dropped into any existing project with one command.

---

## 2. Package Structure

```
collab-system/                    ← Git 仓库，独立发布
├── README.md
├── LICENSE                       ← MIT
├── package.json                  ← 版本号 + bin 入口
├── CHANGELOG.md
│
├── template/                     ← 纯净模板（安装时复制）
│   └── .collab/
│       ├── project.json
│       ├── teams.json
│       ├── mcp-registry.json
│       ├── dashboard.html
│       ├── skills/
│       │   ├── registry.json
│       │   ├── claude/
│       │   ├── trae/
│       │   ├── trae-work/
│       │   └── workbuddy/
│       └── docs/
│           ├── TASK_TEMPLATE.json
│           └── TASK_FORMAT.md
│
├── bin/
│   └── setup.sh                  ← POSIX sh + Git Bash 兼容
│
├── docs/
│   ├── QUICKSTART.md
│   ├── ARCHITECTURE.md
│   └── CONTRIBUTING.md
│
└── .github/
    └── workflows/                ← CI（可选）
```

### 2.1 template/ vs runtime

`template/` is the installable skeleton — no runtime data, no empty task dirs. The setup script creates runtime directories (`tasks/`, `logs/`, `reports/`) after copying the template.

Files tracked in git vs ignored at install time:

| File | In template/ git? | Copied at install? |
|------|-------------------|-------------------|
| `project.json` | ✅ (placeholder) | ✅ (filled by setup) |
| `teams.json` | ✅ | ✅ |
| `mcp-registry.json` | ✅ | ✅ |
| `dashboard.html` | ✅ | ✅ |
| `skills/` | ✅ | ✅ |
| `docs/` | ✅ | ✅ |
| `tasks/` | ❌ | Created empty by setup |
| `logs/` | ❌ | Created empty by setup |
| `reports/` | ❌ | Created empty by setup |
| `dashboard-data.js` | ❌ | Created empty by setup |

---

## 3. Install Flow

### 3.1 Command

```bash
./bin/setup.sh <target-project-path>
```

### 3.2 Steps

```
1. 检测目标环境
   → 路径存在? 是目录? 含有 .git?
   → 已安装过? (检查 .collab/project.json)
   → 失败则报错退出

2. 交互式问答
   a. 项目名称 (默认: 目录名)
   b. 项目类型: web-app | mini-program | cli | lib | other
   c. 项目描述 (可选)

3. Git 跟踪策略选择
   [1] 仅配置 — teams, schema, skills, dashboard
   [2] 任务+日志+配置 — 可追溯协作记录
   [3] 全部跟踪 — 完整审计
   [4] 完全排除 — .collab/ 纯本地

4. 复制 template/.collab/ → target/.collab/
   (排除 template 内部标记文件)

5. 填充 project.json
   → name, type, description, system_version, git_tracking

6. 合并 .gitignore
   → 根据策略写入对应规则
   → 已有规则不重复
   → 策略 4 (完全排除): 写 .collab/
   → 策略 1 (仅配置): 写 tasks/, logs/, reports/, dashboard-data.js
   → 策略 2 (任务+日志+配置): 写 reports/, dashboard-data.js
   → 策略 3 (全部跟踪): 不写任何忽略规则

7. 创建运行时目录
   → tasks/{pending,preassigned,assigned,in_progress,done,rejected}
   → logs/
   → reports/
   → 创建空 dashboard-data.js

8. ✅ 完成，打印下一步指引
```

### 3.3 Interactive Output Example

```
$ ./bin/setup.sh ~/my-miniapp

🔍 检测目标: ~/my-miniapp
   Git 仓库: ✅  已有 .gitignore: ✅  已安装: ❌

📋 项目信息:
  名称 [my-miniapp]:
  类型 [web-app / mini-program / cli / lib / other]: mini-program
  描述 (可选): 电商小程序

🔄 Git 跟踪:
  [1] 仅配置  [2] 任务+日志+配置  [3] 全部  [4] 排除
  选择 [2]:

✅ .collab/ → ~/my-miniapp/.collab/
📝 .gitignore 已更新 (2 条规则)
📋 project.json 已写入
📁 运行时目录已创建

🚀 下一步:
  1. 检查 teams.json 调整团队成员
  2. 各助手上线后自动注册 MCP 和 Skill
  3. 打开 .collab/dashboard.html 查看进度面板
```

---

## 4. project.json Schema

```json
{
  "name": "my-project",
  "type": "mini-program",
  "description": "微信小程序电商项目",
  "created": "2026-06-18T15:00:00+08:00",
  "system_version": "1.0.0",
  "install_source": "github:user/collab-system",
  "git_tracking": "tasks+logs",
  "assistants": []
}
```

### 4.1 Fields

| Field | Set by | Description |
|-------|--------|-------------|
| `name` | setup | 项目名称 |
| `type` | setup | 项目类型 (used by skills for context) |
| `description` | setup | 项目描述 |
| `created` | setup | 安装时间 |
| `system_version` | setup / upgrade | collab-system 版本号 |
| `install_source` | setup | 安装来源 (git URL or npm package) |
| `git_tracking` | setup | Git 跟踪策略标识 |
| `assistants` | assistants (auto) | 首次上线时自动追加 |

### 4.2 Assistant Auto-Registration

When an assistant first detects `.collab/project.json`:

```json
"assistants": [
  {
    "team": "claude",
    "first_seen": "2026-06-18T15:30:00+08:00",
    "last_seen": "2026-06-18T15:30:00+08:00"
  }
]
```

On subsequent visits, assistant updates `last_seen`. Used by Dashboard to show which assistants have been active.

---

## 5. Upgrade Mechanism

### 5.1 Command

```bash
./bin/setup.sh <target-project-path> --upgrade
```

### 5.2 Steps

```
1. 读取 target/.collab/project.json → current_version
2. 读取 template/package.json → new_version
3. 如 current == new → "已是最新版本"
4. 对比 template/.collab/ 和 target/.collab/:
   → 新增文件: 标记为 [+]
   → 内容变更: 标记为 [~]
   → 仅用户修改: 标记为 [M] (需确认)
   → 用户数据: 标记为 [=] (跳过)
5. 显示变更清单，请求确认
6. 应用变更:
   → [+] 直接复制
   → [~] 交互确认 (y/n/diff)
   → [M] 交互确认 (y/n/diff)
   → [=] 跳过
7. 更新 project.json → system_version
8. ✅ 完成
```

### 5.3 Skip-List (never modified by upgrade)

- `tasks/` — runtime data
- `logs/` — runtime data
- `reports/` — generated output
- `dashboard-data.js` — auto-generated
- `project.json` → `assistants`, `name`, `type`, `description`, `created` — project-specific

### 5.4 Upgrade Output Example

```
$ ./bin/setup.sh ~/my-miniapp --upgrade

🔍 当前版本: 1.0.0 → 目标版本: 1.1.0

变更:
  + .collab/skills/shared/code-review.md       [已新增]
  + .collab/docs/CONTEXT_GAP.md                [已新增]
  ~ .collab/dashboard.html                     [已修改]
  = .collab/tasks/                             [跳过]

应用变更? [Y/n]
```

---

## 6. .gitignore Merge Rules

### 6.1 Strategy-Specific Rules

| 策略 | 忽略规则 |
|------|---------|
| `config-only` | `.collab/tasks/` `.collab/logs/` `.collab/reports/` `.collab/dashboard-data.js` |
| `tasks+logs` | `.collab/reports/` `.collab/dashboard-data.js` |
| `all` | (no rules added — everything tracked) |
| `none` | `.collab/` |

### 6.2 Merge Algorithm

```bash
# For each rule to add:
1. Read existing .gitignore
2. Check if rule already present (exact or equivalent)
3. If not present → append to end with header comment
4. If present → skip with message: "⏭ 已存在: .collab/tasks/"
```

Appended rules are grouped under a header:
```gitignore
# Collab System (added by collab-system setup)
.collab/reports/
.collab/dashboard-data.js
```

---

## 7. CI / Publishing (Future)

- GitHub Actions: lint `setup.sh` with shellcheck
- Version bump: `npm version patch|minor|major`
- Tag → Release: publish as GitHub Release with tarball
- Optional: publish to npm as `create-collab`

---

## 8. Files to Create/Modify

### New files
| File | Purpose |
|------|---------|
| `bin/setup.sh` | Install/upgrade script |
| `docs/QUICKSTART.md` | 5-minute onboarding guide |
| `docs/ARCHITECTURE.md` | Architecture overview (link to spec) |
| `docs/CONTRIBUTING.md` | How to contribute |
| `README.md` | Project homepage |
| `LICENSE` | MIT |
| `package.json` | Version metadata |
| `CHANGELOG.md` | Version history |
| `template/.collab/project.json` | Placeholder (filled by setup) |

### Modified files
| File | Change |
|------|--------|
| `.gitignore` | Move from project root to template/ |
| All `.collab/` files | Move to `template/.collab/` |

### Current project changes
| Action | Detail |
|--------|--------|
| Move `.collab/` → `template/.collab/` | Template-ify |
| Run `bin/setup.sh .` | Install back into current project |
| Update root `.gitignore` | Per selected strategy |
