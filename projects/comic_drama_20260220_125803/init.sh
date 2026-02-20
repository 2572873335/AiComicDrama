#!/bin/bash
# AI漫剧生成系统 - 初始化脚本
# 用于重启项目环境或检查项目状态

echo "================================"
echo "AI漫剧生成系统 - 项目初始化"
echo "================================"
echo ""

# 显示项目信息
echo "[NOTE] 项目信息:"
python3 -c "
import json
with open('features.json', 'r', encoding='utf-8') as f:
    data = json.load(f)
    info = data['project_info']
    print(f"  名称: {info['name']}")
    print(f"  主题: {info['theme']}")
    print(f"  创建时间: {info['created_at']}")
"

echo ""
echo "[STATUS] 项目进度:"
python3 -c "
import json
with open('features.json', 'r', encoding='utf-8') as f:
    data = json.load(f)
    for stage in data['stages']:
        status_icon = '[OK]' if stage['status'] == 'completed' else '○'
        print(f"  {status_icon} {stage['name']} - {stage['status']}")
"

echo ""
echo "[FOLDER] 项目结构:"
ls -la

echo ""
echo "================================"
echo "初始化完成！准备开始生成漫剧..."
echo "================================"
