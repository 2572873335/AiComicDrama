import os
import json
from datetime import datetime
from typing import Dict, Any, Optional
from config.settings import Config


class InitializerAgent:
    """初始化智能体 - 负责项目初始化和环境设置"""

    def __init__(self, base_path: str = "projects"):
        self.base_path = base_path

    def initialize_project(
        self, theme: str, project_name: Optional[str] = None, **kwargs
    ) -> str:
        """
        初始化新项目

        Args:
            theme: 漫剧主题
            project_name: 项目名称（可选）
            **kwargs: 其他配置参数

        Returns:
            project_path: 项目路径
        """
        # 创建项目目录
        if not project_name:
            project_name = f"comic_drama_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        project_path = os.path.join(self.base_path, project_name)
        os.makedirs(project_path, exist_ok=True)

        # 创建子目录
        dirs = ["scripts", "storyboards", "images", "audio", "video", "output"]
        for d in dirs:
            os.makedirs(os.path.join(project_path, d), exist_ok=True)

        # 创建功能清单
        self._create_features_file(project_path, theme, project_name, **kwargs)

        # 创建初始化脚本
        self._create_init_script(project_path)

        # 创建初始进度记录
        self._create_initial_progress(project_path)

        # 创建项目说明文件
        self._create_readme(project_path, theme, project_name)

        print(f"[OK] 项目初始化完成: {project_path}")
        print(f"[OK] 主题: {theme}")
        print(f"[OK] 功能清单已创建")
        print(f"[OK] 初始化脚本已生成")

        return project_path

    def _create_features_file(
        self, project_path: str, theme: str, project_name: str, **kwargs
    ):
        """创建功能清单文件"""
        features = {
            "project_info": {
                "name": project_name,
                "theme": theme,
                "description": kwargs.get("description", ""),
                "target_duration": kwargs.get("duration", "3-5分钟"),
                "style": kwargs.get("style", "日系漫画风格"),
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat(),
            },
            "stages": [
                {
                    "id": "script",
                    "name": "剧本生成",
                    "description": "根据主题生成完整的漫剧剧本，包括场景、对话、角色设定",
                    "status": "pending",
                    "order": 1,
                    "artifacts": ["scripts/script.json", "scripts/characters.json"],
                    "acceptance_criteria": [
                        "剧本包含至少5个场景",
                        "每个场景有详细的场景描述",
                        "所有角色都有完整的设定",
                        "对话自然流畅，符合角色性格",
                    ],
                },
                {
                    "id": "storyboard",
                    "name": "分镜设计",
                    "description": "将剧本转换为分镜脚本，定义每个镜头的画面构图和动作",
                    "status": "pending",
                    "order": 2,
                    "artifacts": ["storyboards/storyboard.json"],
                    "acceptance_criteria": [
                        "每个场景至少包含3个分镜",
                        "每个分镜有详细的画面描述",
                        "标注镜头运动和转场效果",
                        "图像生成提示词已准备",
                    ],
                },
                {
                    "id": "images",
                    "name": "图像生成",
                    "description": "根据分镜描述生成所有场景的高质量图像",
                    "status": "pending",
                    "order": 3,
                    "artifacts": ["images/scene_*.png"],
                    "acceptance_criteria": [
                        "所有分镜都有对应的图像",
                        "图像风格统一，符合设定",
                        "图像分辨率符合要求(1920x1080)",
                        "图像质量达到发布标准",
                    ],
                },
                {
                    "id": "voice",
                    "name": "配音合成",
                    "description": "生成旁白和角色对话的配音音频",
                    "status": "pending",
                    "order": 4,
                    "artifacts": ["audio/narration_*.mp3", "audio/dialogue_*.mp3"],
                    "acceptance_criteria": [
                        "所有旁白都有配音",
                        "所有对话都有对应的角色配音",
                        "音频质量清晰，无杂音",
                        "语速和语调符合场景情绪",
                    ],
                },
                {
                    "id": "video",
                    "name": "视频合成",
                    "description": "将图像和配音合成为完整的视频",
                    "status": "pending",
                    "order": 5,
                    "artifacts": ["video/draft.mp4"],
                    "acceptance_criteria": [
                        "视频流畅播放，无卡顿",
                        "音画同步准确",
                        "转场效果自然",
                        "时长符合预期",
                    ],
                },
                {
                    "id": "post_process",
                    "name": "后期处理",
                    "description": "添加字幕、特效、背景音乐、调色等",
                    "status": "pending",
                    "order": 6,
                    "artifacts": ["output/final.mp4", "output/subtitles.srt"],
                    "acceptance_criteria": [
                        "字幕准确对应配音",
                        "背景音乐不盖过人声",
                        "色彩调整统一",
                        "特效自然不突兀",
                    ],
                },
            ],
        }

        features_path = os.path.join(project_path, "features.json")
        with open(features_path, "w", encoding="utf-8") as f:
            json.dump(features, f, ensure_ascii=False, indent=2)

    def _create_init_script(self, project_path: str):
        """创建初始化脚本"""
        init_content = """#!/bin/bash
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
    print(f\"  名称: {info['name']}\")
    print(f\"  主题: {info['theme']}\")
    print(f\"  创建时间: {info['created_at']}\")
"

echo ""
echo "[STATUS] 项目进度:"
python3 -c "
import json
with open('features.json', 'r', encoding='utf-8') as f:
    data = json.load(f)
    for stage in data['stages']:
        status_icon = '[OK]' if stage['status'] == 'completed' else '○'
        print(f\"  {status_icon} {stage['name']} - {stage['status']}\")
"

echo ""
echo "[FOLDER] 项目结构:"
ls -la

echo ""
echo "================================"
echo "初始化完成！准备开始生成漫剧..."
echo "================================"
"""

        init_path = os.path.join(project_path, "init.sh")
        with open(init_path, "w", encoding="utf-8") as f:
            f.write(init_content)

        # 在Windows上也创建bat版本
        init_bat = """@echo off
chcp 65001 >nul
echo ========================================
echo AI漫剧生成系统 - 项目初始化
echo ========================================
echo.

python -c "from core.state_manager import StateManager; sm = StateManager('.'); s = sm.get_project_summary(); print(f'项目名称: {s[\"project_name\"]}'); print(f'进度: {s[\"completed_stages\"]}/{s[\"total_stages\"]} ({s[\"progress_percentage\"]:.1f}%%)')"

echo.
echo ========================================
echo 初始化完成！
echo ========================================
pause
"""

        init_bat_path = os.path.join(project_path, "init.bat")
        with open(init_bat_path, "w", encoding="utf-8") as f:
            f.write(init_bat)

    def _create_initial_progress(self, project_path: str):
        """创建初始进度记录"""
        progress = [
            {
                "timestamp": datetime.now().isoformat(),
                "action": "project_initialized",
                "message": "项目初始化完成",
                "details": {},
            }
        ]

        progress_path = os.path.join(project_path, "progress.json")
        with open(progress_path, "w", encoding="utf-8") as f:
            json.dump(progress, f, ensure_ascii=False, indent=2)

    def _create_readme(self, project_path: str, theme: str, project_name: str):
        """创建项目说明文件"""
        readme = f"""# {project_name}

## 项目信息
- **主题**: {theme}
- **创建时间**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

## 生成流程

本项目使用AI全自动生成漫剧，包含以下阶段：

1. **剧本生成** - 创建完整的漫剧剧本
2. **分镜设计** - 设计每个镜头的画面构图
3. **图像生成** - 生成所有场景图像
4. **配音合成** - 生成旁白和对话音频
5. **视频合成** - 合成为完整视频
6. **后期处理** - 添加字幕、特效、音乐

## 目录结构

```
.
├── features.json      # 功能清单和进度跟踪
├── progress.json      # 进度历史记录
├── init.sh           # 初始化脚本(Linux/Mac)
├── init.bat          # 初始化脚本(Windows)
├── scripts/          # 剧本文件
├── storyboards/      # 分镜文件
├── images/           # 生成的图像
├── audio/            # 配音音频
├── video/            # 视频文件
└── output/           # 最终输出
```

## 使用方法

1. 查看项目状态: 运行 `init.sh` (Linux/Mac) 或 `init.bat` (Windows)
2. 开始生成: 运行 `python run.py`
3. 查看进度: 查看 `features.json` 文件

## 注意事项

- 每个阶段完成后会自动更新状态
- 如果某个阶段失败，可以重新运行
- 所有中间产物都保存在对应目录中
"""

        readme_path = os.path.join(project_path, "README.md")
        with open(readme_path, "w", encoding="utf-8") as f:
            f.write(readme)
