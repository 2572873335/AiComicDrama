# AI漫剧生成系统配置文件


class Config:
    """系统配置"""

    # 项目基础配置
    PROJECT_NAME = "AI Comic Drama Generator"
    VERSION = "1.0.0"

    # 漫剧生成阶段定义
    STAGES = [
        {
            "id": "script",
            "name": "剧本生成",
            "description": "根据主题生成完整的漫剧剧本",
            "status": "pending",
            "order": 1,
        },
        {
            "id": "storyboard",
            "name": "分镜设计",
            "description": "将剧本转换为分镜脚本和画面描述",
            "status": "pending",
            "order": 2,
        },
        {
            "id": "images",
            "name": "图像生成",
            "description": "根据分镜生成所有场景图像",
            "status": "pending",
            "order": 3,
        },
        {
            "id": "voice",
            "name": "配音合成",
            "description": "生成旁白和角色配音",
            "status": "pending",
            "order": 4,
        },
        {
            "id": "video",
            "name": "视频合成",
            "description": "将图像、配音合成为最终视频",
            "status": "pending",
            "order": 5,
        },
        {
            "id": "post_process",
            "name": "后期处理",
            "description": "添加字幕、特效、转场等",
            "status": "pending",
            "order": 6,
        },
    ]

    # 功能清单模板
    FEATURES_TEMPLATE = {
        "project_info": {
            "name": "",
            "theme": "",
            "target_duration": "3-5分钟",
            "style": "日系漫画风格",
            "created_at": "",
            "updated_at": "",
        },
        "stages": [],
    }

    # 剧本配置
    SCRIPT_CONFIG = {
        "min_scenes": 5,
        "max_scenes": 15,
        "min_characters": 2,
        "max_characters": 6,
        "target_words_per_scene": 100,
    }

    # 分镜配置
    STORYBOARD_CONFIG = {
        "shots_per_scene": 3,
        "aspect_ratio": "16:9",
        "style_keywords": ["anime style", "manga", "clean lines", "vibrant colors"],
    }

    # 图像生成配置
    IMAGE_CONFIG = {"width": 1920, "height": 1080, "format": "png", "quality": "high"}

    # 配音配置
    VOICE_CONFIG = {
        "narrator_voice": "zh-CN-XiaoxiaoNeural",
        "speed": 1.0,
        "format": "mp3",
        "sample_rate": 44100,
    }

    # 视频配置
    VIDEO_CONFIG = {"fps": 30, "codec": "h264", "bitrate": "8000k", "format": "mp4"}
