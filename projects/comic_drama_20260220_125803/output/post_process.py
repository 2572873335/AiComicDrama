#!/usr/bin/env python3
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
PROJECT_PATH = "projects\comic_drama_20260220_125803"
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
