import json
import os
from typing import Dict, Any, List, Optional
from core.state_manager import StateManager


class VoiceAgent:
    """配音合成智能体 - 负责生成音频"""

    def __init__(self, project_path: str):
        self.project_path = project_path
        self.state_manager = StateManager(project_path)
        self.audio_dir = os.path.join(project_path, "audio")

    def run(self) -> bool:
        """
        执行配音合成阶段

        Returns:
            bool: 是否成功完成
        """
        print("\n" + "=" * 60)
        print("[AUDIO] 阶段 4/6: 配音合成")
        print("=" * 60)

        # 加载剧本
        script_path = os.path.join(self.project_path, "scripts", "script.json")
        if not os.path.exists(script_path):
            print("[ERROR] 错误：找不到剧本文件")
            return False

        with open(script_path, "r", encoding="utf-8") as f:
            script = json.load(f)

        print(f"[BOOK] 剧本: {script['title']}")
        print(f"[DRAMA] 角色数: {len(script['characters'])}")
        print(f"[VIDEO] 场景数: {len(script['scenes'])}")
        print("[AUDIO] 正在生成配音...")
        print(
            "   (注：这是演示版本，实际使用时需要接入语音合成API如Azure TTS/ElevenLabs)"
        )

        try:
            audio_files = []

            # 生成旁白
            print("\n[VOICE] 生成旁白...")
            for scene in script["scenes"]:
                narration_file = self._generate_narration(scene)
                if narration_file:
                    audio_files.append(narration_file)

            # 生成对话
            print("\n[DRAMA] 生成角色对话...")
            for scene in script["scenes"]:
                for dialogue in scene.get("dialogues", []):
                    dialogue_file = self._generate_dialogue(
                        dialogue, script["characters"]
                    )
                    if dialogue_file:
                        audio_files.append(dialogue_file)

            # 创建音频清单
            self._create_audio_manifest(script, audio_files)

            # 更新状态
            self.state_manager.update_stage_status(
                "voice",
                "completed",
                {
                    "total_audio_files": len(audio_files),
                    "narrations": len([f for f in audio_files if "narration" in f]),
                    "dialogues": len([f for f in audio_files if "dialogue" in f]),
                    "output_files": [f"audio/{f}" for f in audio_files]
                    + ["audio/manifest.json"],
                },
            )

            print(f"\n[OK] 配音合成完成!")
            print(f"   - 总音频文件: {len(audio_files)}")
            print(f"   - 旁白: {len([f for f in audio_files if 'narration' in f])}")
            print(f"   - 对话: {len([f for f in audio_files if 'dialogue' in f])}")
            print(f"   - 音频保存在: audio/")

            return True

        except Exception as e:
            print(f"\n[ERROR] 配音合成失败: {str(e)}")
            self.state_manager.update_stage_status("voice", "failed", {"error": str(e)})
            return False

    def _generate_narration(self, scene: Dict[str, Any]) -> Optional[str]:
        """
        生成旁白音频
        """
        try:
            scene_id = scene["id"]
            narration_text = scene["narration"]

            # 创建音频信息文件（占位）
            audio_info = {
                "type": "narration",
                "scene_id": scene_id,
                "text": narration_text,
                "voice": "zh-CN-XiaoxiaoNeural (旁白)",
                "status": "placeholder",
                "note": "这是一个占位文件。实际使用时，这里应该调用语音合成API生成真实音频。",
            }

            filename = f"narration_{scene_id}.mp3"
            info_path = os.path.join(self.audio_dir, f"{filename}.json")
            with open(info_path, "w", encoding="utf-8") as f:
                json.dump(audio_info, f, ensure_ascii=False, indent=2)

            # 创建占位音频文件
            audio_path = os.path.join(self.audio_dir, filename)
            with open(audio_path, "w", encoding="utf-8") as f:
                f.write(f"# 占位音频: {filename}\n")
                f.write(f"# 类型: 旁白\n")
                f.write(f"# 内容: {narration_text}\n")
                f.write("# \n")
                f.write("# 注意：这是一个占位文件。\n")
                f.write(
                    "# 在实际部署中，这里应该调用语音合成API（如Azure TTS、ElevenLabs等）\n"
                )

            return filename

        except Exception as e:
            print(f"Error generating narration: {e}")
            return None

    def _generate_dialogue(
        self, dialogue: Dict[str, Any], characters: List[Dict[str, Any]]
    ) -> Optional[str]:
        """
        生成对话音频
        """
        try:
            character = next(
                (c for c in characters if c["id"] == dialogue["character_id"]), None
            )
            if not character:
                return None

            dialogue_id = f"{character['id']}_{hash(dialogue['text']) % 10000:04d}"

            audio_info = {
                "type": "dialogue",
                "character": character["name"],
                "voice_type": character["voice_type"],
                "emotion": dialogue["emotion"],
                "text": dialogue["text"],
                "status": "placeholder",
                "note": "这是一个占位文件。实际使用时，这里应该调用语音合成API生成真实音频。",
            }

            filename = f"dialogue_{dialogue_id}.mp3"
            info_path = os.path.join(self.audio_dir, f"{filename}.json")
            with open(info_path, "w", encoding="utf-8") as f:
                json.dump(audio_info, f, ensure_ascii=False, indent=2)

            # 创建占位音频文件
            audio_path = os.path.join(self.audio_dir, filename)
            with open(audio_path, "w", encoding="utf-8") as f:
                f.write(f"# 占位音频: {filename}\n")
                f.write(f"# 角色: {character['name']}\n")
                f.write(f"# 情绪: {dialogue['emotion']}\n")
                f.write(f"# 内容: {dialogue['text']}\n")
                f.write("# \n")
                f.write("# 注意：这是一个占位文件。\n")

            return filename

        except Exception as e:
            print(f"Error generating dialogue: {e}")
            return None

    def _create_audio_manifest(self, script: Dict[str, Any], audio_files: List[str]):
        """
        创建音频清单文件
        """
        manifest = {
            "title": script["title"],
            "total_files": len(audio_files),
            "audio_files": [],
        }

        for filename in audio_files:
            info_path = os.path.join(self.audio_dir, f"{filename}.json")
            if os.path.exists(info_path):
                with open(info_path, "r", encoding="utf-8") as f:
                    info = json.load(f)
                    manifest["audio_files"].append({"filename": filename, **info})

        manifest_path = os.path.join(self.audio_dir, "manifest.json")
        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump(manifest, f, ensure_ascii=False, indent=2)
