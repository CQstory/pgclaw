# -*- coding: utf-8 -*-
"""
定时任务调度器 - 更灵活的守护进程
================================================
使用 Python 标准库实现，无需安装额外依赖

用法:
    python scheduler.py                # 默认每 5 分钟运行一次
    python scheduler.py --interval 10  # 每 10 分钟运行一次
    python scheduler.py --once         # 仅运行一次后退出
    python scheduler.py --hours 2      # 每 2 小时运行一次
    python scheduler.py --at 09:00     # 每天 09:00 运行一次
"""
import subprocess
import sys
import time
import os
from datetime import datetime, timedelta, timezone

BASE_DIR = r"d:\桌面\虾"
SCRIPT = os.path.join(BASE_DIR, "monitor_and_update.py")
LOG_FILE = os.path.join(BASE_DIR, ".collab", "logs", "scheduler.log")


def log(msg, level="INFO"):
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    line = f"[{datetime.now(timezone.utc).astimezone().isoformat(timespec='seconds')}] [{level}] [scheduler] {msg}\n"
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line)
    print(line.strip())


def run_once():
    """执行一次监测任务"""
    try:
        result = subprocess.run(
            ["python", SCRIPT],
            cwd=BASE_DIR,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=300
        )
        if result.returncode != 0:
            log(f"脚本执行异常 (exit={result.returncode}): {result.stderr[:200]}", "ERROR")
            return False
        log("脚本执行完成")
        return True
    except Exception as e:
        log(f"执行异常: {e}", "ERROR")
        return False


def get_next_run_time(interval_minutes=5, at_time=None):
    """计算下一次运行时间"""
    now = datetime.now()
    if at_time:
        # 每天的指定时间运行
        h, m = map(int, at_time.split(":"))
        target = now.replace(hour=h, minute=m, second=0, microsecond=0)
        if target <= now:
            target += timedelta(days=1)
        return target
    else:
        # 间隔 N 分钟
        return now + timedelta(minutes=interval_minutes)


def format_td(td):
    """格式化时间差"""
    total = int(td.total_seconds())
    hours = total // 3600
    minutes = (total % 3600) // 60
    seconds = total % 60
    if hours > 0:
        return f"{hours} 小时 {minutes} 分 {seconds} 秒"
    if minutes > 0:
        return f"{minutes} 分 {seconds} 秒"
    return f"{seconds} 秒"


def main():
    print("=" * 60)
    print("定时任务调度器")
    print("=" * 60)
    print(f"项目目录: {BASE_DIR}")
    print(f"脚本路径: {SCRIPT}")
    print(f"日志位置: {LOG_FILE}")
    print()

    # 解析参数
    interval_minutes = 5
    run_once_flag = False
    at_time = None

    for i, arg in enumerate(sys.argv):
        if arg == "--interval" and i + 1 < len(sys.argv):
            try:
                interval_minutes = int(sys.argv[i + 1])
            except:
                pass
        elif arg == "--hours" and i + 1 < len(sys.argv):
            try:
                interval_minutes = int(sys.argv[i + 1]) * 60
            except:
                pass
        elif arg == "--once":
            run_once_flag = True
        elif arg == "--at" and i + 1 < len(sys.argv):
            at_time = sys.argv[i + 1]

    # 参数冲突处理
    if run_once_flag:
        print("模式: 单次运行")
        log("=== 启动 (单次运行模式) ===")
        success = run_once()
        log(f"运行结束, 结果: {'成功' if success else '失败'}")
        sys.exit(0 if success else 1)

    if at_time:
        print(f"模式: 每日定时运行 (每天 {at_time})")
    else:
        print(f"模式: 循环运行 (每 {interval_minutes} 分钟)")

    log(f"=== 启动调度器, 间隔={interval_minutes}分钟 ===")

    # 立即执行一次
    print("\n[第一步] 立即执行首次监测...")
    run_once()

    # 进入循环
    try:
        while True:
            next_run = get_next_run_time(interval_minutes, at_time)
            sleep_seconds = (next_run - datetime.now()).total_seconds()

            if sleep_seconds < 1:
                sleep_seconds = 60  # 防止负数值

            print(f"\n下次运行: {next_run.strftime('%Y-%m-%d %H:%M:%S')} "
                  f"(等待 {format_td(timedelta(seconds=int(sleep_seconds)))})")
            print(f"按 Ctrl+C 退出...")

            # 分段睡眠, 便于被中断
            while sleep_seconds > 0:
                chunk = min(sleep_seconds, 30)
                time.sleep(chunk)
                sleep_seconds -= chunk

            print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 开始执行监测任务...")
            run_once()

    except KeyboardInterrupt:
        print("\n\n收到中断信号, 正在退出...")
        log("调度器被用户中断 (Ctrl+C)", "INFO")
    except Exception as e:
        log(f"调度器异常: {e}", "ERROR")
        raise

    print("已退出, 感谢使用!")


if __name__ == "__main__":
    main()
