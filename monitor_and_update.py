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
IGNORE_EXTS = {".pyc", ".class", ".o", ".obj", ".exe", ".dll", ".so", ".dylib",