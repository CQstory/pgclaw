# -*- coding: utf-8 -*-
"""
trae-work:cron-runner + trae-work:dashboard-updater
=====================================================
定时任务:
  1. 监测 Git 仓库状态(分支、提交、变更文件)
  2. 扫描项目文件统计
  3. 读取 .collab/tasks/ 下的任务并汇总
  4. 生成/更新 .collab/dashboard-data.js
  5. 写入 .collab/logs/ 日志

用法:
  python monitor_and_update.py              # 单次执行
  python monitor_and_update.py --daemon     # 守护模式(每5分钟)
  python monitor_and_update.py --interval 3 # 自定义间隔(分钟)
"""

import os
import sys
import json
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

# ==================== 配置 ====================
BASE_DIR = r"d:\桌面\虾"
COLLAB_DIR = os.path.join(BASE_DIR, ".collab")
LOG_DIR = os.path.join(COLLAB_DIR, "logs")
TASKS_DIR = os.path.join(COLLAB_DIR, "tasks")
DATA_FILE = os.path.join(COLLAB_DIR, "dashboard-data.js")

LOG_FILE = os.path.join(LOG_DIR, "trae-work-cron-runner.log")
STATE_FILE = os.path.join(COLLAB_DIR, "monitor_state.json")

IGNORE_DIRS = {".git", ".collab", ".superpowers", "node_modules", "__pycache__", ".venv", "venv", ".workbuddy"}
IGNORE_EXTS = {".pyc", ".class", ".o", ".obj", ".exe", ".dll", ".so", ".dylib", ".bin"}

# ================================================


def now_iso():
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def log(msg, level="INFO"):
    """写入日志文件"""
    os.makedirs(LOG_DIR, exist_ok=True)
    line = f"[{now_iso()}] [{level}] [trae-work:cron-runner] {msg}\n"
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line)
    print(line.strip())


def run_git(args):
    """执行 git 命令并返回输出"""
    try:
        result = subprocess.run(
            ["git"] + args,
            cwd=BASE_DIR,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30
        )
        return result.stdout.strip(), result.stderr.strip(), result.returncode
    except Exception as e:
        return "", str(e), -1


def check_git_repo():
    """检查是否为 Git 仓库"""
    _, _, code = run_git(["rev-parse", "--is-inside-work-tree"])
    return code == 0


def get_git_info():
    """获取 Git 仓库的详细信息"""
    info = {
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
        "deleted_files": [],
        "recent_commits": [],
        "has_remote": False,
        "remote_branch": "",
        "ahead": 0,
        "behind": 0,
    }

    if not check_git_repo():
        log("当前目录不是 Git 仓库", "WARN")
        info["branch"] = "(非 Git 仓库)"
        return info

    # 分支
    stdout, _, _ = run_git(["rev-parse", "--abbrev-ref", "HEAD"])
    info["branch"] = stdout if stdout else "(空分支)"

    # 检查是否有提交
    stdout, _, code = run_git(["rev-parse", "HEAD"])
    if code != 0 or not stdout:
        log("仓库暂无提交", "INFO")
        info["total_commits"] = 0
    else:
        info["last_commit_hash"] = stdout[:12]

        # 最近一次提交详情
        stdout, _, _ = run_git(["log", "-1", "--pretty=format:%H|%s|%ai|%an"])
        if "|" in stdout:
            parts = stdout.split("|", 3)
            info["last_commit_hash"] = parts[0][:12]
            info["last_commit_msg"] = parts[1] if len(parts) > 1 else ""
            info["last_commit_time"] = parts[2] if len(parts) > 2 else ""
            info["last_commit_author"] = parts[3] if len(parts) > 3 else ""

        # 总提交数
        stdout, _, _ = run_git(["rev-list", "--count", "HEAD"])
        try:
            info["total_commits"] = int(stdout) if stdout else 0
        except:
            info["total_commits"] = 0

        # 最近 10 次提交
        stdout, _, _ = run_git(["log", "-10", "--pretty=format:%h|%s|%ai|%an"])
        for line in stdout.split("\n"):
            if line.strip() and "|" in line:
                parts = line.split("|", 3)
                info["recent_commits"].append({
                    "hash": parts[0],
                    "message": parts[1] if len(parts) > 1 else "",
                    "time": parts[2] if len(parts) > 2 else "",
                    "author": parts[3] if len(parts) > 3 else "",
                })

    # 工作区状态 (porcelain 格式)
    stdout, _, _ = run_git(["status", "--porcelain"])
    staged, modified, untracked, deleted = [], [], [], []
    for line in stdout.split("\n"):
        if not line.strip():
            continue
        status, filename = line[:2], line[3:].strip()
        if status[0] in ("M", "A", "D", "R", "C"):
            staged.append(filename)
        if status[1] in ("M",):
            modified.append(filename)
        if status[1] in ("D",):
            deleted.append(filename)
        if status == "??":
            untracked.append(filename)

    info["staged_files"] = staged
    info["modified_files"] = modified
    info["deleted_files"] = deleted
    info["untracked_files"] = untracked
    info["pending_changes"] = list(set(staged + modified + untracked + deleted))

    # 检查是否有远程分支
    stdout, _, _ = run_git(["remote"])
    if stdout.strip():
        info["has_remote"] = True
        remote = stdout.strip().split("\n")[0]
        info["remote_name"] = remote
        # 检查领先/落后
        remote_branch = f"{remote}/{info['branch']}"
        info["remote_branch"] = remote_branch
        ahead_out, _, _ = run_git(["rev-list", "--count", f"{remote_branch}..HEAD"])
        behind_out, _, _ = run_git(["rev-list", "--count", f"HEAD..{remote_branch}"])
        try:
            info["ahead"] = int(ahead_out) if ahead_out else 0
        except:
            info["ahead"] = 0
        try:
            info["behind"] = int(behind_out) if behind_out else 0
        except:
            info["behind"] = 0

    return info


def scan_project_files():
    """扫描项目文件统计"""
    stats = {
        "total_files": 0,
        "total_lines": 0,
        "file_types": {},
        "largest_files": [],
        "last_scan_time": now_iso(),
    }

    try:
        base = Path(BASE_DIR)
        files_info = []

        for root, dirs, files in os.walk(base):
            # 过滤目录
            dirs[:] = [d for d in dirs if d not in IGNORE_DIRS and not d.startswith(".")]

            for file in files:
                if file.startswith("."):
                    continue

                filepath = os.path.join(root, file)
                _, ext = os.path.splitext(file)
                ext = ext.lower() if ext else "(无扩展名)"

                if ext in IGNORE_EXTS:
                    continue

                stats["total_files"] += 1
                stats["file_types"][ext] = stats["file_types"].get(ext, 0) + 1

                # 统计行数(文本文件)
                lines = 0
                try:
                    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                        for i, _ in enumerate(f):
                            if i > 100000:  # 限制单文件行数
                                break
                            lines += 1
                except:
                    pass
                stats["total_lines"] += lines
                files_info.append((filepath, lines))

        # 最大的 10 个文件
        files_info.sort(key=lambda x: -x[1])
        stats["largest_files"] = [
            {"path": os.path.relpath(fp, BASE_DIR), "lines": ln}
            for fp, ln in files_info[:10]
        ]

    except Exception as e:
        log(f"文件扫描出错: {e}", "ERROR")

    return stats


def scan_tasks():
    """扫描 .collab/tasks/ 下的任务文件"""
    result = {
        "pending": [], "preassigned": [], "assigned": [],
        "in_progress": [], "done": [], "rejected": [],
    }
    counts = {k: 0 for k in result.keys()}

    for status in result.keys():
        task_dir = os.path.join(TASKS_DIR, status)
        if not os.path.exists(task_dir):
            continue

        for fname in os.listdir(task_dir):
            if not fname.endswith(".json") or fname == "TASK_TEMPLATE.json":
                continue

            fpath = os.path.join(task_dir, fname)
            try:
                with open(fpath, "r", encoding="utf-8") as f:
                    task = json.load(f)
                task["_status"] = status
                task["_dir"] = status
                result[status].append(task)
                counts[status] += 1
            except Exception as e:
                log(f"解析任务文件失败 {fname}: {e}", "WARN")

    return result, counts


def get_recent_activity(git_info):
    """生成活动日志列表"""
    activity = []
    t = now_iso()

    # Git 变更检测
    changes = len(git_info.get("pending_changes", []))
    if changes > 0:
        activity.append({
            "time": t,
            "team": "trae-work",
            "member": "cron-runner",
            "action": "GIT_CHANGES_DETECTED",
            "detail": f"检测到 {changes} 个文件变更",
            "task": "-",
        })

    # 最近提交
    for commit in git_info.get("recent_commits", [])[:5]:
        activity.append({
            "time": commit.get("time", t),
            "team": "git",
            "member": commit.get("author", "unknown"),
            "action": "COMMIT",
            "detail": f"{commit.get('hash','')}: {commit.get('message','')}",
            "task": "-",
        })

    # 读取已有的日志文件
    try:
        logfile = os.path.join(LOG_DIR, "trae-work-cron-runner.log")
        if os.path.exists(logfile):
            with open(logfile, "r", encoding="utf-8", errors="ignore") as f:
                lines = f.readlines()[-30:]
            for line in reversed(lines):
                if "[trae-work:cron-runner]" in line and "DASHBOARD_UPDATE" in line:
                    activity.append({
                        "time": line.split("]")[0][1:],
                        "team": "trae-work",
                        "member": "cron-runner",
                        "action": "DASHBOARD_REFRESH",
                        "detail": line.strip(),
                        "task": "-",
                    })
                    break
    except:
        pass

    return activity


def load_previous_state():
    """加载上次监测状态,用于检测变化"""
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return {}
    return {}


def save_state(state):
    """保存当前监测状态"""
    try:
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)
    except Exception as e:
        log(f"保存状态文件失败: {e}", "ERROR")


def detect_changes(prev, curr):
    """检测与上次的差异"""
    changes = []
    # 检测分支变化
    if prev.get("branch") != curr.get("branch"):
        changes.append(f"分支切换: {prev.get('branch')} -> {curr.get('branch')}")

    # 检测新提交
    prev_hash = prev.get("last_commit_hash", "")
    curr_hash = curr.get("last_commit_hash", "")
    if curr_hash and prev_hash != curr_hash:
        changes.append(f"新提交: {curr_hash} - {curr.get('last_commit_msg', '')}")

    # 检测变更文件数量变化
    prev_changes = len(prev.get("pending_changes", []))
    curr_changes = len(curr.get("pending_changes", []))
    if prev_changes != curr_changes:
        changes.append(f"工作区文件变化: {prev_changes} -> {curr_changes}")

    return changes


def build_dashboard_data():
    """构建完整的 Dashboard 数据"""
    git_info = get_git_info()
    file_stats = scan_project_files()
    tasks_by_status, task_counts = scan_tasks()
    activity = get_recent_activity(git_info)

    # 检测变化
    prev_state = load_previous_state()
    changes = detect_changes(prev_state, {
        "branch": git_info["branch"],
        "last_commit_hash": git_info["last_commit_hash"],
        "pending_changes": git_info["pending_changes"],
    })

    # 汇总所有任务
    all_tasks = []
    for status, tasks in tasks_by_status.items():
        for t in tasks:
            all_tasks.append({
                "id": t.get("id", os.path.basename(t.get("_dir", ""))),
                "title": t.get("title", ""),
                "status": status,
                "priority": t.get("priority", 3),
                "assignee": t.get("assignee"),
                "deadline": t.get("deadline", ""),
                "description": t.get("description", "")[:100],
                "tags": t.get("tags", []),
                "created": t.get("created", ""),
            })

    # 成员负载统计
    member_loads = {}
    for t in all_tasks:
        if t.get("assignee"):
            key = f"{t['assignee'].get('team','')}:{t['assignee'].get('member','')}"
            member_loads[key] = member_loads.get(key, 0) + 1

    members = [
        {"team": "trae-work", "member": "cron-runner", "role": "定时任务执行", "load": 1},
        {"team": "trae-work", "member": "dashboard-updater", "role": "Dashboard 增量刷新", "load": 1},
        {"team": "trae", "member": "git-mgr", "role": "Git 分支/提交管理", "load": 0},
    ]
    for key, load in member_loads.items():
        if ":" in key:
            team, member = key.split(":", 1)
            members.append({"team": team, "member": member, "role": "任务执行者", "load": load})

    data = {
        "generated": now_iso(),
        "generated_by": "trae-work:dashboard-updater",
        "project": {
            "name": os.path.basename(BASE_DIR),
            "description": "多Agent协作项目",
            "path": BASE_DIR,
        },
        "git": git_info,
        "summary": {
            "pending": task_counts["pending"],
            "preassigned": task_counts["preassigned"],
            "assigned": task_counts["assigned"],
            "in_progress": task_counts["in_progress"],
            "done": task_counts["done"],
            "rejected": task_counts["rejected"],
            "total_files_tracked": file_stats["total_files"],
            "total_commits": git_info["total_commits"],
            "total_lines": file_stats["total_lines"],
        },
        "tasks": all_tasks,
        "members": members,
        "recent_activity": activity,
        "project_stats": file_stats,
        "changes_since_last": changes,
        "plantuml_sm": generate_plantuml(git_info, task_counts),
    }

    return data, changes, git_info


def generate_plantuml(git_info, task_counts):
    """生成 PlantUML 状态图"""
    sm_lines = ["@startuml"]
    sm_lines.append("title 项目状态")
    sm_lines.append("")

    if git_info["total_commits"] > 0:
        sm_lines.append(f'file "Git 仓库" as Git {{')
        sm_lines.append(f'  [*] --> 分支_{git_info.get("branch","unknown")}')
        sm_lines.append(f'  分支_{git_info.get("branch","unknown")} : 总提交数={git_info["total_commits"]}')
        sm_lines.append(f'  分支_{git_info.get("branch","unknown")} : 待提交文件={len(git_info.get("pending_changes",[]))}')
        if git_info.get("has_remote"):
            sm_lines.append(f'  分支_{git_info.get("branch","unknown")} --> 远程同步')
            sm_lines.append(f'  远程同步 : 领先={git_info.get("ahead",0)}, 落后={git_info.get("behind",0)}')
        sm_lines.append("}")
    else:
        sm_lines.append('[*] --> 未初始化')
        sm_lines.append('未初始化 : Git 仓库尚未有提交')

    # 任务状态
    total_tasks = sum(task_counts.values())
    if total_tasks > 0:
        sm_lines.append("")
        sm_lines.append('file "任务看板" as Tasks {')
        for status, count in task_counts.items():
            if count > 0:
                sm_lines.append(f'  state {status} : {count} 个任务')
        sm_lines.append("}")

    sm_lines.append("@enduml")
    return "\\n".join(sm_lines)


def write_dashboard_data(data):
    """写入 dashboard-data.js"""
    # 先写入临时文件, 再改名 (原子操作)
    tmp_file = DATA_FILE + ".tmp"
    try:
        json_str = json.dumps(data, ensure_ascii=False, indent=2)
        content = (
            "// dashboard-data.js — Dashboard 数据源\n"
            f"// 生成时间: {data['generated']}\n"
            f"// 生成者: {data['generated_by']}\n"
            "// 请勿手动编辑 — 由 trae-work:cron-runner 自动更新\n\n"
            f"const DASHBOARD_DATA = {json_str};\n"
        )

        with open(tmp_file, "w", encoding="utf-8") as f:
            f.write(content)

        # 原子替换
        if os.path.exists(DATA_FILE):
            os.remove(DATA_FILE)
        os.rename(tmp_file, DATA_FILE)
        return True
    except Exception as e:
        log(f"写入 dashboard-data.js 失败: {e}", "ERROR")
        if os.path.exists(tmp_file):
            try:
                os.remove(tmp_file)
            except:
                pass
        return False


def run_once():
    """执行一次完整的监测+更新流程"""
    log("=" * 50)
    log("开始监测任务 [GIT_SCAN + DASHBOARD_UPDATE]")

    try:
        data, changes, git_info = build_dashboard_data()

        # 写入日志
        if changes:
            for c in changes:
                log(f"CHANGE: {c}", "INFO")
        log(f"Git 状态: 分支={git_info['branch']}, 提交数={git_info['total_commits']}, "
            f"变更文件={len(git_info['pending_changes'])}, 未跟踪={len(git_info['untracked_files'])}")
        log(f"项目文件: {data['project_stats']['total_files']} 个文件, "
            f"{data['project_stats']['total_lines']} 行代码")
        log(f"任务: pending={data['summary']['pending']}, "
            f"assigned={data['summary']['assigned']}, "
            f"in_progress={data['summary']['in_progress']}, "
            f"done={data['summary']['done']}")

        ok = write_dashboard_data(data)
        if ok:
            log(f"DASHBOARD_UPDATE 成功, 文件: {os.path.relpath(DATA_FILE, BASE_DIR)}")
        else:
            log("DASHBOARD_UPDATE 失败", "ERROR")

        # 保存当前状态
        save_state({
            "branch": git_info["branch"],
            "last_commit_hash": git_info["last_commit_hash"],
            "last_commit_time": git_info["last_commit_time"],
            "pending_changes": git_info["pending_changes"],
            "total_files": data["project_stats"]["total_files"],
            "scan_time": now_iso(),
        })

    except Exception as e:
        log(f"监测流程异常: {e}", "ERROR")
        import traceback
        log(traceback.format_exc(), "ERROR")

    log("监测任务结束")


def run_daemon(interval_minutes=5):
    """守护模式运行"""
    log(f"进入守护模式, 每 {interval_minutes} 分钟执行一次")
    while True:
        try:
            run_once()
        except Exception as e:
            log(f"守护模式异常: {e}", "ERROR")
        time.sleep(interval_minutes * 60)


def main():
    print(f"=== 多Agent协作系统监测工具 ===")
    print(f"项目目录: {BASE_DIR}")
    print(f"协作目录: {COLLAB_DIR}")
    print()

    # 检查协作目录是否存在
    if not os.path.exists(COLLAB_DIR):
        print(f"[WARN] 未检测到 .collab 目录, 请先运行 setup_collab.py")
        return

    # 参数解析
    if "--daemon" in sys.argv:
        interval = 5
        for i, arg in enumerate(sys.argv):
            if arg == "--interval" and i + 1 < len(sys.argv):
                try:
                    interval = int(sys.argv[i + 1])
                except:
                    pass
        run_daemon(interval_minutes=interval)
    else:
        run_once()
        print(f"\n[完成] 监测数据已写入: {os.path.relpath(DATA_FILE, BASE_DIR)}")
        print(f"[完成] 日志: {os.path.relpath(LOG_FILE, BASE_DIR)}")


if __name__ == "__main__":
    main()
