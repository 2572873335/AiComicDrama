#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI漫剧生成系统 - 主控制程序
基于Anthropic的长运行智能体方法论构建

使用方法:
    python run.py init <主题> [项目名称]  - 初始化新项目
    python run.py run [项目路径]          - 运行生成流程
    python run.py status [项目路径]       - 查看项目状态
"""

import sys
import os
from typing import Optional

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agents.initializer import InitializerAgent
from agents.script_agent import ScriptAgent
from agents.storyboard_agent import StoryboardAgent
from agents.image_agent import ImageAgent
from agents.voice_agent import VoiceAgent
from agents.video_agent import VideoAgent
from agents.post_process_agent import PostProcessAgent
from core.state_manager import StateManager


class ComicDramaGenerator:
    """漫剧生成器主控制器"""

    def __init__(self):
        self.initializer = InitializerAgent()

    def initialize(self, theme: str, project_name: Optional[str] = None) -> str:
        """初始化新项目"""
        print("\n" + "=" * 60)
        print("[VIDEO] AI漫剧生成系统 - 项目初始化")
        print("=" * 60)
        print(f"[NOTE] 主题: {theme}")

        project_path = self.initializer.initialize_project(theme, project_name)

        print("\n[OK] 项目初始化成功!")
        print(f"[FOLDER] 项目路径: {project_path}")
        print("\n下一步:")
        print(f"   运行: python run.py run {project_path}")

        return project_path

    def run(self, project_path: Optional[str] = None):
        """
        运行漫剧生成流程

        每次只执行一个未完成阶段，遵循增量工作原则
        """
        # 确定项目路径
        if not project_path:
            # 查找最新的项目
            projects_dir = "projects"
            if os.path.exists(projects_dir):
                projects = [
                    d
                    for d in os.listdir(projects_dir)
                    if os.path.isdir(os.path.join(projects_dir, d))
                ]
                if projects:
                    projects.sort(reverse=True)
                    project_path = os.path.join(projects_dir, projects[0])

        if not project_path or not os.path.exists(project_path):
            print("[ERROR] 错误：找不到项目。请先初始化项目或指定正确的项目路径。")
            return

        # 初始化状态管理器
        state_manager = StateManager(project_path)

        # 显示项目状态
        print("\n" + "=" * 60)
        print("[VIDEO] AI漫剧生成系统")
        print("=" * 60)

        summary = state_manager.get_project_summary()
        print(f"\n[STATUS] 项目: {summary['project_name']}")
        print(
            f"进度: {summary['completed_stages']}/{summary['total_stages']} "
            f"({summary['progress_percentage']:.1f}%)"
        )
        print(f"会话数: {summary['total_sessions']}")

        # 检查是否已完成
        if state_manager.is_project_complete():
            print("\n[OK] 项目已全部完成!")
            print(f"输出目录: {os.path.join(project_path, 'output')}")
            return

        # 获取当前阶段
        current_stage = state_manager.get_current_stage()
        if not current_stage:
            print("\n[WARN] 无法确定当前阶段")
            return

        print(f"\n[TARGET] 当前阶段: {current_stage['name']} ({current_stage['id']})")
        print(f"描述: {current_stage['description']}")
        print("\n" + "-" * 60)

        # 执行对应阶段的Agent
        stage_id = current_stage["id"]
        success = False

        try:
            if stage_id == "script":
                agent = ScriptAgent(project_path)
                success = agent.run()

            elif stage_id == "storyboard":
                agent = StoryboardAgent(project_path)
                success = agent.run()

            elif stage_id == "images":
                agent = ImageAgent(project_path)
                success = agent.run()

            elif stage_id == "voice":
                agent = VoiceAgent(project_path)
                success = agent.run()

            elif stage_id == "video":
                agent = VideoAgent(project_path)
                success = agent.run()

            elif stage_id == "post_process":
                agent = PostProcessAgent(project_path)
                success = agent.run()

            else:
                print(f"[ERROR] 未知的阶段: {stage_id}")
                return

        except Exception as e:
            print(f"\n[ERROR] 执行出错: {str(e)}")
            import traceback

            traceback.print_exc()
            return

        # 显示下一步
        print("\n" + "=" * 60)
        if success:
            print("[OK] 阶段完成!")

            # 检查是否还有下一个阶段
            next_stage = state_manager.get_current_stage()
            if next_stage:
                print(f"\n下一步: {next_stage['name']}")
                print(f"运行: python run.py run {project_path}")
            else:
                print("\n[DRAMA] 所有阶段已完成!")
                print(f"输出目录: {os.path.join(project_path, 'output')}")
        else:
            print("[ERROR] 阶段失败")
            print("请检查错误信息后重试")
            print(f"运行: python run.py run {project_path}")

    def status(self, project_path: Optional[str] = None):
        """查看项目状态"""
        if not project_path:
            projects_dir = "projects"
            if os.path.exists(projects_dir):
                projects = [
                    d
                    for d in os.listdir(projects_dir)
                    if os.path.isdir(os.path.join(projects_dir, d))
                ]
                if projects:
                    projects.sort(reverse=True)
                    project_path = os.path.join(projects_dir, projects[0])

        if not project_path or not os.path.exists(project_path):
            print("[ERROR] 错误：找不到项目")
            return

        state_manager = StateManager(project_path)
        summary = state_manager.get_project_summary()
        features = state_manager.load_features()

        print("\n" + "=" * 60)
        print("[STATUS] 项目状态")
        print("=" * 60)
        print(f"\n项目名称: {summary['project_name']}")
        print(f"主题: {features.get('project_info', {}).get('theme', 'N/A')}")
        print(
            f"进度: {summary['completed_stages']}/{summary['total_stages']} "
            f"({summary['progress_percentage']:.1f}%)"
        )
        print(f"最后更新: {summary['last_updated']}")
        print(f"项目路径: {project_path}")

        print("\n阶段状态:")
        print("-" * 60)
        for stage in features.get("stages", []):
            status_icon = "[OK]" if stage.get("status") == "completed" else "[PENDING]"
            print(
                f"{status_icon} {stage['order']}. {stage['name']:<12} [{stage.get('status', 'pending')}]"
            )

        print("\n" + "=" * 60)


def main():
    """主函数"""
    generator = ComicDramaGenerator()

    if len(sys.argv) < 2:
        print(__doc__)
        print("\n请指定命令: init, run, 或 status")
        return

    command = sys.argv[1]

    if command == "init":
        if len(sys.argv) < 3:
            print("[ERROR] 错误：请提供漫剧主题")
            print("用法: python run.py init <主题> [项目名称]")
            return

        theme = sys.argv[2]
        project_name = sys.argv[3] if len(sys.argv) > 3 else None
        generator.initialize(theme, project_name)

    elif command == "run":
        project_path = sys.argv[2] if len(sys.argv) > 2 else None
        generator.run(project_path)

    elif command == "status":
        project_path = sys.argv[2] if len(sys.argv) > 2 else None
        generator.status(project_path)

    else:
        print(f"[ERROR] 未知命令: {command}")
        print(__doc__)


if __name__ == "__main__":
    main()
