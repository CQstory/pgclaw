# -*- coding: utf-8 -*-
"""初始化多 Agent 协作系统目录结构和基础配置文件"""
import os
import json
from datetime import datetime, timezone

BASE_DIR = r"d:\桌面\虾"
COLLAB_DIR = os.path.join(BASE_DIR, ".collab")

# 目录结构
DIRS = [
    "tasks/pending",
    "tasks/preassigned",
    "tasks/assigned",
    "tasks/in_progress",
    "tasks/done",
    "tasks/rejected",
    "logs",
    "reports",
    "docs",
    "skills/shared",
    "skills/claude",
    "skills/trae",
    "skills/trae-work",
    "skills/workbuddy",
]

def create_dirs():
    for d in DIRS:
        full = os.path.join(COLLAB_DIR, d)
        os.makedirs(full, exist_ok=True)
    print(f"[OK] 已创建 {len(DIRS)} 个目录")

def write_json(path, data):
    full = os.path.join(COLLAB_DIR, path)
    with open(full, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"[OK] {path}")

def write_text(path, content):
    full = os.path.join(COLLAB_DIR, path)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"[OK] {path}")

def now_iso():
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")

if __name__ == "__main__":
    os.makedirs(COLLAB_DIR, exist_ok=True)
    create_dirs()

    # teams.json
    write_json("teams.json", {
        "claude": {
            "description": "主力开发引擎 + 总调度",
            "members": [
                {"id": "architect", "role": "架构设计 + 任务调度"},
                {"id": "backend-dev", "role": "后端/业务逻辑开发"},
                {"id": "reviewer", "role": "任务审核"},
                {"id": "scheduler", "role": "Skill 分发"},
                {"id": "dashboard-builder", "role": "Dashboard 大改"},
            ]
        },
        "trae": {
            "description": "前端UI + Git管理 + 预览",
            "members": [
                {"id": "ui-dev", "role": "前端/小程序 UI 开发"},
                {"id": "git-mgr", "role": "Git 分支/提交管理"},
                {"id": "web-searcher", "role": "联网搜索"},
                {"id": "previewer", "role": "浏览器预览+终端"},
            ]
        },
        "trae-work": {
            "description": "运维中枢",
            "members": [
                {"id": "task-triager", "role": "任务初分配"},
                {"id": "cron-runner", "role": "定时任务执行"},
                {"id": "dashboard-updater", "role": "Dashboard 增量刷新"},
                {"id": "monitor", "role": "用户操作监测+汇报"},
                {"id": "obsidian-keeper", "role": "Obsidian 知识库同步"},
            ]
        },
        "workbuddy": {
            "description": "办公汇报 + 多端分发",
            "members": [
                {"id": "qq-reporter", "role": "QQ 消息推送"},
                {"id": "wechat-reporter", "role": "微信消息推送"},
                {"id": "feishu-reporter", "role": "飞书消息推送"},
                {"id": "summarizer", "role": "总结报告生成"},
            ]
        }
    })

    # mcp-registry.json
    write_json("mcp-registry.json", {
        "global": {
            "codegraph": {
                "description": "Code intelligence knowledge graph",
                "accessible_by": ["claude"],
                "tools": ["codegraph_explore", "codegraph_search",
                         "codegraph_callers", "codegraph_callees", "codegraph_impact"],
                "maintained_by": "claude"
            }
        },
        "private": {
            "claude": {},
            "trae": {
                "web_search": {"description": "联网搜索", "added": now_iso()[:10]},
                "browser_preview": {"description": "浏览器预览", "added": now_iso()[:10]},
                "terminal": {"description": "终端执行", "added": now_iso()[:10]}
            },
            "trae-work": {
                "obsidian": {"description": "Obsidian vault access", "added": now_iso()[:10]},
                "cron": {"description": "定时任务调度", "added": now_iso()[:10]},
                "browser_preview": {"description": "网页操作", "added": now_iso()[:10]}
            },
            "workbuddy": {
                "qq": {"description": "QQ messaging", "added": now_iso()[:10]},
                "wechat": {"description": "微信 messaging", "added": now_iso()[:10]},
                "feishu": {"description": "飞书 messaging", "added": now_iso()[:10]},
                "office_suite": {"description": "办公生态整合", "added": now_iso()[:10]}
            }
        }
    })

    # skills/registry.json
    write_json("skills/registry.json", {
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
    })

    # tasks/TASK_TEMPLATE.json
    write_json("tasks/TASK_TEMPLATE.json", {
        "id": "YYYYMMDD-NNN-short-slug",
        "title": "任务标题",
        "description": "详细描述",
        "status": "pending",
        "priority": 2,
        "author": {"team": "claude", "member": "architect"},
        "assignee": {"team": "trae", "member": "ui-dev"},
        "reviewer": {"team": "claude", "member": "reviewer"},
        "created": now_iso(),
        "deadline": now_iso(),
        "tags": ["tag1", "tag2"],
        "context": {},
        "history": []
    })

    # docs/TASK_FORMAT.md
    write_text("docs/TASK_FORMAT.md", """# Task File Format

## 命名约定
`{YYYYMMDD}-{NNN}-{short-slug}.json`

例如: `20260618-001-ui-login.json`

## 状态流转
pending → preassigned → assigned → in_progress → done → confirmed
                                          ↓
                                       rejected → pending

## 优先级
1 = 紧急, 2 = 高, 3 = 普通, 4 = 低

## 文件位置
| 状态 | 目录 |
|------|------|
| pending | tasks/pending/ |
| preassigned | tasks/preassigned/ |
| assigned | tasks/assigned/ |
| in_progress | tasks/in_progress/ |
| done | tasks/done/ |
| rejected | tasks/rejected/ |

## 协议
1. 先写入临时文件，再改名（原子操作，避免文件被读到一半）
2. 改变状态前，先在 history 数组中追加记录
3. author/assignee/reviewer 使用 `{team:member}` 格式
""")

    # dashboard-data.js 初始数据
    write_text("dashboard-data.js", """// dashboard-data.js — Dashboard 数据源
// 由 trae-work:dashboard-updater 定时更新，或 claude:dashboard-builder 重建
// 请勿手动编辑

const DASHBOARD_DATA = {
  "generated": "%TIMESTAMP%",
  "generated_by": "trae-work:dashboard-updater",
  "project": {
    "name": "虾",
    "description": "多Agent协作项目",
    "path": "d:\\\\桌面\\\\虾"
  },
  "git": {
    "branch": "",
    "last_commit_hash": "",
    "last_commit_msg": "",
    "last_commit_time": "",
    "last_commit_author": "",
    "total_commits": 0,
    "pending_changes": [],
    "untracked_files": [],
    "staged_files": [],
    "modified_files": [],
    "recent_commits": []
  },
  "summary": {
    "pending": 0,
    "preassigned": 0,
    "assigned": 0,
    "in_progress": 0,
    "done": 0,
    "rejected": 0,
    "total_files_tracked": 0
  },
  "tasks": [],
  "members": [
    {"team": "trae-work", "member": "cron-runner", "role": "定时任务执行", "load": 0},
    {"team": "trae-work", "member": "dashboard-updater", "role": "Dashboard 增量刷新", "load": 0}
  ],
  "recent_activity": [],
  "project_stats": {
    "total_files": 0,
    "total_lines": 0,
    "file_types": {},
    "last_scan_time": "%TIMESTAMP%"
  },
  "plantuml_sm": "@startuml\\nstart\\n:No tasks yet;\\nstop\\n@enduml"
};
""".replace("%TIMESTAMP%", now_iso()))

    print("\n=== 初始化完成 ===")
    print(f"协作目录: {COLLAB_DIR}")
