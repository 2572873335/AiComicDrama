import json
import os
from typing import Dict, Any, List, Optional
from core.state_manager import StateManager


class PostProcessAgent:
    """后期处理智能体 - 负责最终润色"""

    def __init__(self, project_path: str):
        self.project_path = project_path
        self.state_manager = StateManager(project_path)
        self.output_dir = os.path.join(project_path, "output")

    def run(self) -> bool:
        """
        执行后期处理阶段

        Returns:
            bool: 是否成功完成
        """
        print("\n" + "=" * 60)
        print("[SPARKLE] 阶段 6/6: 后期处理")
        print("=" * 60)

        # 检查必要文件
        timeline_path = os.path.join(self.project_path, "video", "timeline.json")
        script_path = os.path.join(self.project_path, "scripts", "script.json")

        if not os.path.exists(timeline_path):
            print("[ERROR] 错误：找不到时间线文件")
            return False

        if not os.path.exists(script_path):
            print("[ERROR] 错误：找不到剧本文件")
            return False

        with open(timeline_path, "r", encoding="utf-8") as f:
            timeline = json.load(f)

        with open(script_path, "r", encoding="utf-8") as f:
            script = json.load(f)

        print(f"[VIDEO] 正在处理: {script['title']}")
        print("[SPARKLE] 正在添加字幕和特效...")

        try:
            # 生成字幕文件
            subtitles = self._generate_subtitles(script, timeline)

            # 生成后期处理脚本
            self._create_post_process_script(script, timeline)

            # 创建最终输出清单
            self._create_output_manifest(script)

            # 生成占位最终视频
            self._generate_placeholder_final(script["title"])

            # 更新状态
            self.state_manager.update_stage_status(
                "post_process",
                "completed",
                {
                    "subtitles_generated": True,
                    "effects_added": ["fade_transition", "text_overlay"],
                    "output_files": [
                        "output/final.mp4",
                        "output/subtitles.srt",
                        "output/post_process.py",
                        "output/manifest.json",
                    ],
                },
            )

            print(f"\n[OK] 后期处理完成!")
            print(f"   - 字幕文件: output/subtitles.srt")
            print(f"   - 后期脚本: output/post_process.py")
            print(f"   - 最终输出: output/final.mp4 (占位)")
            print(f"\n[DRAMA] 漫剧生成全部完成!")

            return True

        except Exception as e:
            print(f"\n[ERROR] 后期处理失败: {str(e)}")
            self.state_manager.update_stage_status(
                "post_process", "failed", {"error": str(e)}
            )
            return False

    def _generate_subtitles(
        self, script: Dict[str, Any], timeline: List[Dict[str, Any]]
    ) -> str:
        """
        生成SRT字幕文件
        """
        subtitles = []
        subtitle_index = 1
        current_time = 0

        for entry in timeline:
            # 查找对应的场景
            scene = next(
                (s for s in script["scenes"] if s["id"] == entry["scene_id"]), None
            )
            if not scene:
                continue

            # 旁白字幕
            if scene["narration"]:
                start_time = self._seconds_to_srt_time(current_time)
                end_time = self._seconds_to_srt_time(current_time + entry["duration"])

                subtitles.append(f"{subtitle_index}")
                subtitles.append(f"{start_time} --> {end_time}")
                subtitles.append(f"【旁白】{scene['narration']}")
                subtitles.append("")
                subtitle_index += 1

            # 对话字幕
            for dialogue in scene.get("dialogues", []):
                char_name = next(
                    (
                        c["name"]
                        for c in script["characters"]
                        if c["id"] == dialogue["character_id"]
                    ),
                    "未知",
                )

                start_time = self._seconds_to_srt_time(current_time)
                end_time = self._seconds_to_srt_time(
                    current_time + 3
                )  # 假设每句对话3秒

                subtitles.append(f"{subtitle_index}")
                subtitles.append(f"{start_time} --> {end_time}")
                subtitles.append(f"{char_name}: {dialogue['text']}")
                subtitles.append("")
                subtitle_index += 1

            current_time += entry["duration"]

        # 保存字幕文件
        srt_content = "\n".join(subtitles)
        srt_path = os.path.join(self.output_dir, "subtitles.srt")
        with open(srt_path, "w", encoding="utf-8") as f:
            f.write(srt_content)

        return srt_path

    def _seconds_to_srt_time(self, seconds: float) -> str:
        """
        将秒数转换为SRT时间格式
        """
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

    def _create_post_process_script(
        self, script: Dict[str, Any], timeline: List[Dict[str, Any]]
    ):
        """
        创建后期处理脚本
        """
        post_script = (
            '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI漫剧后期处理脚本
添加字幕、背景音乐、特效等

安装依赖:
pip install moviepy
"""

from moviepy.editor import *
from moviepy.video.tools.subtitles import SubtitlesClip
import os

# 项目路径
PROJECT_PATH = "'''
            + self.project_path
            + '''"
OUTPUT_PATH = os.path.join(PROJECT_PATH, "output")

def add_subtitles(video_clip, subtitles_path):
    """添加字幕"""
    def make_textclip(txt):
        return TextClip(txt, font='Arial', fontsize=24, color='white', 
                       stroke_color='black', stroke_width=1)
    
    subtitles = SubtitlesClip(subtitles_path, make_textclip)
    return CompositeVideoClip([video_clip, subtitles.set_position(('center', 'bottom'))])

def add_background_music(video_clip, music_path, volume=0.3):
    """添加背景音乐"""
    bgm = AudioFileClip(music_path).volumex(volume)
    
    # 循环背景音乐以匹配视频长度
    if bgm.duration < video_clip.duration:
        bgm = afx.audio_loop(bgm, duration=video_clip.duration)
    else:
        bgm = bgm.subclip(0, video_clip.duration)
    
    # 合并音频
    if video_clip.audio:
        final_audio = CompositeAudioClip([video_clip.audio, bgm])
    else:
        final_audio = bgm
    
    return video_clip.set_audio(final_audio)

def post_process():
    """执行后期处理"""
    
    # 加载草稿视频
    draft_path = os.path.join(PROJECT_PATH, "video", "draft.mp4")
    if not os.path.exists(draft_path):
        print("[ERROR] 找不到草稿视频")
        return
    
    video = VideoFileClip(draft_path)
    
    # 添加字幕
    subtitles_path = os.path.join(OUTPUT_PATH, "subtitles.srt")
    if os.path.exists(subtitles_path):
        print("[NOTE] 添加字幕...")
        video = add_subtitles(video, subtitles_path)
    
    # 添加背景音乐（可选）
    # music_path = "path/to/background/music.mp3"
    # if os.path.exists(music_path):
    #     print("🎵 添加背景音乐...")
    #     video = add_background_music(video, music_path)
    
    # 导出最终视频
    final_path = os.path.join(OUTPUT_PATH, "final.mp4")
    print("[VIDEO] 导出最终视频...")
    video.write_videofile(
        final_path,
        fps=30,
        codec="libx264",
        audio_codec="aac",
        bitrate="8000k"
    )
    
    print(f"[OK] 最终视频导出完成: {final_path}")

if __name__ == "__main__":
    post_process()
'''
        )

        script_path = os.path.join(self.output_dir, "post_process.py")
        with open(script_path, "w", encoding="utf-8") as f:
            f.write(post_script)

    def _create_output_manifest(self, script: Dict[str, Any]):
        """
        创建最终输出清单
        """
        manifest = {
            "project_name": script["title"],
            "theme": script["theme"],
            "completion_status": "completed",
            "output_files": {
                "video": "final.mp4",
                "subtitles": "subtitles.srt",
                "post_process_script": "post_process.py",
            },
            "assets": {
                "scripts": "scripts/",
                "storyboards": "storyboards/",
                "images": "images/",
                "audio": "audio/",
                "video": "video/",
            },
            "notes": [
                "所有占位文件需要替换为真实生成的内容",
                "使用 video/edit_script.py 合成视频草稿",
                "使用 output/post_process.py 添加字幕和特效",
            ],
        }

        manifest_path = os.path.join(self.output_dir, "manifest.json")
        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump(manifest, f, ensure_ascii=False, indent=2)

    def _generate_placeholder_final(self, title: str):
        """
        生成占位最终视频文件
        """
        final_path = os.path.join(self.output_dir, "final.mp4")
        with open(final_path, "w", encoding="utf-8") as f:
            f.write(f"# 最终视频占位文件: {title}\n")
            f.write("# \n")
            f.write("# 这是最终视频的占位文件\n")
            f.write("# \n")
            f.write("# 要生成真实视频，请:\n")
            f.write("# 1. 确保所有图像和音频已生成（非占位文件）\n")
            f.write("# 2. 运行 video/edit_script.py 生成草稿视频\n")
            f.write("# 3. 运行 output/post_process.py 添加字幕和特效\n")
            f.write("# \n")
            f.write("# 或使用其他视频编辑软件手动合成。\n")
