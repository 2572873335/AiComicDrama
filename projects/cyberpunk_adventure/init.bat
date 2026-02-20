@echo off
chcp 65001 >nul
echo ========================================
echo AI漫剧生成系统 - 项目初始化
echo ========================================
echo.

python -c "from core.state_manager import StateManager; sm = StateManager('.'); s = sm.get_project_summary(); print(f'项目名称: {s["project_name"]}'); print(f'进度: {s["completed_stages"]}/{s["total_stages"]} ({s["progress_percentage"]:.1f}%%)')"

echo.
echo ========================================
echo 初始化完成！
echo ========================================
pause
