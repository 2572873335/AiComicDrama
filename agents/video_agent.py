import json
import os
from typing import Dict, Any, List, Optional
from core.state_manager import StateManager


class VideoAgent:
    """视频合成智能体 - 负责生成最终视频"""

    def __init__(self, project_path: str):
        self.project_path = project_path
        self.state_manager = StateManager(project_path)
        self.video_dir = os.path.join(project_path, "video")
        self.output_dir = os.path.join(project_path, "output")

    def run(self) -> bool:
        """
        执行视频合成阶段

        Returns:
            bool: 是否成功完成
        """
        print("\n" + "=" * 60)
        print("[VIDEO] 阶段 5/6: 视频合成")
        print("=" * 60)

        # 检查必要文件
        image_manifest_path = os.path.join(self.project_path, "images", "manifest.json")
        audio_manifest_path = os.path.join(self.project_path, "audio", "manifest.json")

        if not os.path.exists(image_manifest_path):
            print("[ERROR] 错误：找不到图像清单，请先完成图像生成阶段")
            return False

        if not os.path.exists(audio_manifest_path):
            print("[ERROR] 错误：找不到音频清单，请先完成配音合成阶段")
            return False

        # 加载清单
        with open(image_manifest_path, "r", encoding="utf-8") as f:
            image_manifest = json.load(f)

        with open(audio_manifest_path, "r", encoding="utf-8") as f:
            audio_manifest = json.load(f)

        print(f"[IMAGE] 图像素材: {image_manifest['total_images']} 张")
        print(f"[AUDIO] 音频素材: {audio_manifest['total_files']} 个")
        print("[VIDEO] 正在合成视频...")
        print("   (注：这是演示版本，实际使用时需要接入视频合成工具如FFmpeg/MoviePy)")

        try:
            # 创建视频编辑脚本
            self._create_video_script(image_manifest, audio_manifest)

            # 创建时间线配置
            timeline = self._create_timeline(image_manifest, audio_manifest)

            # 生成占位视频文件
            self._generate_placeholder_video(image_manifest["title"])

            # 更新状态
            self.state_manager.update_stage_status(
                "video",
                "completed",
                {
                    "total_images": image_manifest["total_images"],
                    "total_audio": audio_manifest["total_files"],
                    "duration_estimate": self._estimate_duration(timeline),
                    "output_files": [
                        "video/draft.mp4",
                        "video/timeline.json",
                        "video/edit_script.py",
                    ],
                },
            )

            print(f"\n[OK] 视频合成完成!")
            print(
                f"   - 素材: {image_manifest['total_images']} 张图像 + {audio_manifest['total_files']} 个音频"
            )
            print(f"   - 预计时长: {self._estimate_duration(timeline)} 秒")
            print(f"   - 输出文件: video/draft.mp4 (占位)")

            return True

        except Exception as e:
            print(f"\n[ERROR] 视频合成失败: {str(e)}")
            self.state_manager.update_stage_status("video", "failed", {"error": str(e)})
            return False

    def _create_timeline(
        self, image_manifest: Dict[str, Any], audio_manifest: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        创建视频时间线
        """
        timeline = []
        current_time = 0

        # 按场景组织素材
        for image in image_manifest["images"]:
            # 查找对应的旁白和对话
            scene_id = image["scene_id"]
            narration = next(
                (
                    a
                    for a in audio_manifest["audio_files"]
                    if a.get("scene_id") == scene_id and a["type"] == "narration"
                ),
                None,
            )

            # 创建时间线条目
            entry = {
                "time": current_time,
                "image": image["file"],
                "duration": image["duration"],
                "narration": narration["filename"] if narration else None,
                "scene_id": scene_id,
                "scene_title": image["scene_title"],
            }

            timeline.append(entry)
            current_time += image["duration"]

        # 保存时间线
        timeline_path = os.path.join(self.video_dir, "timeline.json")
        with open(timeline_path, "w", encoding="utf-8") as f:
            json.dump(timeline, f, ensure_ascii=False, indent=2)

        return timeline

    def _create_video_script(
        self, image_manifest: Dict[str, Any], audio_manifest: Dict[str, Any]
    ):
        """
        创建视频编辑脚本（Python + MoviePy）
        """
        script = (
            '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI漫剧视频合成脚本
使用MoviePy库合成最终视频

安装依赖:
pip install moviepy
"""

from moviepy.editor import *
from moviepy.video.fx.all import fadein, fadeout
import json
import os

# 项目路径
PROJECT_PATH = "'''
            + self.project_path
            + '''"

def create_video():
    """合成漫剧视频"""
    
    # 加载时间线
    with open(os.path.join(PROJECT_PATH, "video", "timeline.json"), "r", encoding="utf-8") as f:
        timeline = json.load(f)
    
    # 加载音频清单
    with open(os.path.join(PROJECT_PATH, "audio", "manifest.json"), "r", encoding="utf-8") as f:
        audio_manifest = json.load(f)
    
    clips = []
    
    for entry in timeline:
        # 加载图像
        image_path = os.path.join(PROJECT_PATH, "images", entry["image"] + ".png")
        if os.path.exists(image_path):
            # 创建图像片段
            clip = ImageClip(image_path, duration=entry["duration"])
            clip = clip.fadein(0.5).fadeout(0.5)
            
            # 添加旁白
            if entry["narration"]:
                narration_path = os.path.join(PROJECT_PATH, "audio", entry["narration"])
                if os.path.exists(narration_path):
                    narration = AudioFileClip(narration_path)
                    clip = clip.set_audio(narration)
            
            clips.append(clip)
    
    # 合成视频
    if clips:
        final_video = concatenate_videoclips(clips, method="compose")
        
        # 添加背景音乐（可选）
        # bgm = AudioFileClip("path/to/background/music.mp3").volumex(0.3)
        # final_video = final_video.set_audio(CompositeAudioClip([final_video.audio, bgm]))
        
        # 导出视频
        output_path = os.path.join(PROJECT_PATH, "output", "final.mp4")
        final_video.write_videofile(
            output_path,
            fps=30,
            codec="libx264",
            audio_codec="aac",
            bitrate="8000k"
        )
        
        print(f"[OK] 视频导出完成: {output_path}")
    else:
        print("[ERROR] 没有可合成的片段")

if __name__ == "__main__":
    create_video()
'''
        )

        script_path = os.path.join(self.video_dir, "edit_script.py")
        with open(script_path, "w", encoding="utf-8") as f:
            f.write(script)

    def _generate_placeholder_video(self, title: str):
        """
        生成占位视频文件
        """
        video_path = os.path.join(self.video_dir, "draft.mp4")
        with open(video_path, "w", encoding="utf-8") as f:
            f.write(f"# 占位视频文件: {title}\n")
            f.write("# 这是草稿视频占位文件\n")
            f.write("# \n")
            f.write("# 注意：这是一个占位文件。\n")
            f.write("# 在实际部署中，需要运行 video/edit_script.py 生成真实视频。\n")
            f.write("# 或手动使用视频编辑软件根据 timeline.json 合成。\n")

    def _estimate_duration(self, timeline: List[Dict[str, Any]]) -> int:
        """
        估算视频时长
        """
        return sum(entry["duration"] for entry in timeline)
