#!/usr/bin/env python3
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
PROJECT_PATH = "projects\comic_drama_20260220_125803"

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
