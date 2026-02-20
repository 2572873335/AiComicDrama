import json
import os
from typing import Dict, Any, List
from core.state_manager import StateManager


class StoryboardAgent:
    """分镜设计智能体 - 负责将剧本转换为分镜"""

    def __init__(self, project_path: str):
        self.project_path = project_path
        self.state_manager = StateManager(project_path)
        self.storyboards_dir = os.path.join(project_path, "storyboards")

    def run(self) -> bool:
        """
        执行分镜设计阶段

        Returns:
            bool: 是否成功完成
        """
        print("\n" + "=" * 60)
        print("[ART] 阶段 2/6: 分镜设计")
        print("=" * 60)

        # 加载剧本
        script_path = os.path.join(self.project_path, "scripts", "script.json")
        if not os.path.exists(script_path):
            print("[ERROR] 错误：找不到剧本文件，请先完成剧本生成阶段")
            return False

        with open(script_path, "r", encoding="utf-8") as f:
            script = json.load(f)

        print(f"[BOOK] 正在分析剧本: {script['title']}")
        print(f"[VIDEO] 场景数量: {len(script['scenes'])}")
        print("[NOTE] 正在生成分镜...")

        try:
            # 为每个场景生成分镜
            storyboard = self._generate_storyboard(script)

            # 保存分镜文件
            storyboard_path = os.path.join(self.storyboards_dir, "storyboard.json")
            with open(storyboard_path, "w", encoding="utf-8") as f:
                json.dump(storyboard, f, ensure_ascii=False, indent=2)

            # 生成视觉预览文档
            self._generate_visual_preview(storyboard, script)

            # 计算统计数据
            total_shots = sum(len(scene["shots"]) for scene in storyboard["scenes"])

            # 更新状态
            self.state_manager.update_stage_status(
                "storyboard",
                "completed",
                {
                    "scenes_count": len(storyboard["scenes"]),
                    "total_shots": total_shots,
                    "average_shots_per_scene": round(
                        total_shots / len(storyboard["scenes"]), 1
                    ),
                    "output_files": ["storyboard.json", "visual_preview.md"],
                },
            )

            print(f"[OK] 分镜设计完成!")
            print(f"   - 场景数: {len(storyboard['scenes'])}")
            print(f"   - 总分镜数: {total_shots}")
            print(
                f"   - 平均每场景分镜: {round(total_shots / len(storyboard['scenes']), 1)}"
            )
            print(
                f"   - 输出文件: storyboards/storyboard.json, storyboards/visual_preview.md"
            )

            return True

        except Exception as e:
            print(f"[ERROR] 分镜设计失败: {str(e)}")
            self.state_manager.update_stage_status(
                "storyboard", "failed", {"error": str(e)}
            )
            return False

    def _generate_storyboard(self, script: Dict[str, Any]) -> Dict[str, Any]:
        """
        为剧本生成分镜
        """
        storyboard = {
            "title": script["title"],
            "theme": script["theme"],
            "total_scenes": len(script["scenes"]),
            "style_guide": {
                "art_style": "anime manga style, clean lines, vibrant colors",
                "aspect_ratio": "16:9",
                "color_palette": "warm pastel tones with high contrast",
                "character_consistency": "maintain character designs across all scenes",
            },
            "scenes": [],
        }

        for scene in script["scenes"]:
            scene_storyboard = self._generate_scene_storyboard(
                scene, script["characters"]
            )
            storyboard["scenes"].append(scene_storyboard)

        return storyboard

    def _generate_scene_storyboard(
        self, scene: Dict[str, Any], characters: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        为单个场景生成分镜
        """
        shots = []

        # 镜头1: 场景建立镜头
        shots.append(
            {
                "shot_id": f"{scene['id']}_shot_1",
                "type": "establishing",
                "description": f"场景建立镜头 - {scene['location']}",
                "composition": "广角镜头，展示整个场景环境",
                "camera_movement": "缓慢推进或固定",
                "lighting": scene["atmosphere"],
                "duration_seconds": 3,
                "image_prompt": self._generate_image_prompt(
                    scene,
                    "establishing",
                    characters,
                    f"wide establishing shot of {scene['location']}, {scene['time']}, {scene['atmosphere']}, anime style",
                ),
            }
        )

        # 如果有对话，为每个对话生成镜头
        if scene["dialogues"]:
            for i, dialogue in enumerate(scene["dialogues"]):
                character = next(
                    (c for c in characters if c["id"] == dialogue["character_id"]), None
                )
                if character:
                    shots.append(
                        {
                            "shot_id": f"{scene['id']}_shot_{i + 2}",
                            "type": "dialogue",
                            "description": f"对话镜头 - {character['name']}: {dialogue['text'][:20]}...",
                            "composition": "中景或特写，聚焦说话角色",
                            "camera_movement": "固定或轻微跟随",
                            "lighting": scene["atmosphere"],
                            "duration_seconds": 4,
                            "character": character["name"],
                            "emotion": dialogue["emotion"],
                            "dialogue_text": dialogue["text"],
                            "image_prompt": self._generate_image_prompt(
                                scene,
                                "dialogue",
                                characters,
                                f"{character['appearance']}, {dialogue['emotion']} expression, speaking, "
                                f"{scene['location']}, {scene['time']}, anime style, portrait shot",
                            ),
                        }
                    )

        # 添加动作镜头
        if scene["actions"]:
            shots.append(
                {
                    "shot_id": f"{scene['id']}_shot_action",
                    "type": "action",
                    "description": f"动作镜头 - {scene['actions'][:30]}...",
                    "composition": "中景，展示角色动作",
                    "camera_movement": "跟随动作",
                    "lighting": scene["atmosphere"],
                    "duration_seconds": 3,
                    "action_description": scene["actions"],
                    "image_prompt": self._generate_image_prompt(
                        scene,
                        "action",
                        characters,
                        f"{scene['actions']}, {scene['location']}, {scene['time']}, dynamic pose, anime style",
                    ),
                }
            )

        return {
            "scene_id": scene["id"],
            "scene_title": scene["title"],
            "narration": scene["narration"],
            "shot_count": len(shots),
            "shots": shots,
        }

    def _generate_image_prompt(
        self,
        scene: Dict[str, Any],
        shot_type: str,
        characters: List[Dict[str, Any]],
        base_prompt: str,
    ) -> str:
        """
        生成图像生成提示词
        """
        style_elements = [
            "high quality anime illustration",
            "detailed background",
            "professional manga art style",
            "clean linework",
            "vibrant colors",
            "cinematic composition",
            "16:9 aspect ratio",
            "4k resolution",
        ]

        full_prompt = f"{base_prompt}, {', '.join(style_elements)}"
        return full_prompt

    def _generate_visual_preview(
        self, storyboard: Dict[str, Any], script: Dict[str, Any]
    ):
        """
        生成可视化的分镜预览文档
        """
        lines = []
        lines.append(f"# 分镜预览: {storyboard['title']}\n")
        lines.append(f"**主题**: {storyboard['theme']}\n")
        lines.append(f"**总场景数**: {storyboard['total_scenes']}\n")

        lines.append("\n## 画风指南\n")
        lines.append(f"- **艺术风格**: {storyboard['style_guide']['art_style']}")
        lines.append(f"- **宽高比**: {storyboard['style_guide']['aspect_ratio']}")
        lines.append(f"- **色彩**: {storyboard['style_guide']['color_palette']}")

        lines.append("\n---\n")

        for scene in storyboard["scenes"]:
            lines.append(f"\n## {scene['scene_title']}\n")
            lines.append(f"**旁白**: {scene['narration']}\n")
            lines.append(f"**分镜数**: {scene['shot_count']}\n")

            for shot in scene["shots"]:
                lines.append(f"\n### 分镜 {shot['shot_id']}")
                lines.append(f"- **类型**: {shot['type']}")
                lines.append(f"- **描述**: {shot['description']}")
                lines.append(f"- **构图**: {shot['composition']}")
                lines.append(f"- **时长**: {shot['duration_seconds']}秒")
                if "character" in shot:
                    lines.append(f"- **角色**: {shot['character']} ({shot['emotion']})")
                lines.append(f"\n**图像提示词**:")
                lines.append(f"```\n{shot['image_prompt']}\n```")

            lines.append("\n---\n")

        preview_path = os.path.join(self.storyboards_dir, "visual_preview.md")
        with open(preview_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
