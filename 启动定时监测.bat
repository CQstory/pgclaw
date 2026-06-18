@echo off
chcp 65001 >nul
REM ========================================
REM   多Agent协作系统 - 定时任务启动器
REM   双击运行此文件即可启动定时监测
REM ========================================

cd /d "d:\桌面\虾"

echo.
echo ======================================================
echo    多Agent协作系统 - Git监测 + Dashboard更新
echo ======================================================
echo.
echo 项目目录: d:\桌面\虾
echo 执行周期: 每 5 分钟检测一次 Git状态
echo 退出方式: 关闭此窗口 或 按 Ctrl+C
echo.
echo 正在启动...
echo.

REM 方式一: 直接使用 monitor_and_update.py 的 --daemon 模式
REM python monitor_and_update.py --daemon --interval 5

REM 方式二: 使用 scheduler.py (更灵活)
python scheduler.py --interval 5

if errorlevel 1 (
    echo.
    echo [错误] 脚本执行失败! 请检查 Python 是否安装以及路径是否正确。
    echo.
    pause
)
