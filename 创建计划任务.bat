@echo off
chcp 65001 >nul
REM ========================================
REM   创建 Windows 计划任务 - Git监测
REM   运行方式: 右键 -> 以管理员身份运行
REM   作用: 开机自动启动定时监测任务
REM ========================================

cd /d "d:\桌面\虾"

echo.
echo ========================================
echo    创建 Windows 计划任务
echo ========================================
echo.

REM 检查 Python
where python >nul 2>nul
if errorlevel 1 (
    echo [错误] 未检测到 Python! 请先安装 Python。
    pause
    exit /b 1
)

REM 先删除已存在的同名任务
schtasks /Delete /F /TN "MultiAgentGitMonitor" >nul 2>&1

REM 创建新的计划任务 - 用户登录时启动
schtasks /Create /F /TN "MultiAgentGitMonitor" /TR "\"d:\桌面\虾\启动定时监测.bat\"" /SC ONLOGON /RL HIGHEST

if errorlevel 1 (
    echo.
    echo [错误] 创建计划任务失败!
    echo 请以管理员身份运行此脚本。
    echo.
    pause
    exit /b 1
)

echo.
echo [成功] 计划任务已创建!
echo 任务名称: MultiAgentGitMonitor
echo 触发时机: 用户登录时自动启动
echo.
echo 您可以通过以下命令管理任务:
echo   查看任务状态: schtasks /Query /TN "MultiAgentGitMonitor"
echo   立即运行任务: schtasks /Run /TN "MultiAgentGitMonitor"
echo   删除任务:     schtasks /Delete /F /TN "MultiAgentGitMonitor"
echo.
echo 也可以通过 "任务计划程序" (Task Scheduler) 图形界面管理。
echo.

REM 立即运行一次进行测试
set /p input=是否立即运行一次进行测试? (y/n):
if /i "%input%"=="y" (
    echo.
    echo 正在运行...
    schtasks /Run /TN "MultiAgentGitMonitor"
    echo [完成] 任务已启动!
)

echo.
pause
