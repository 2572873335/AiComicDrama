import json
import os
from typing import Dict, Any, List
from core.state_manager import StateManager


class ImageAgent:
    """图像生成智能体 - 负责生成分镜图像"""

    def __init__(self, project_path: str):
        self.project_path = project_path
        self.state_manager = StateManager(project_path)
        self.images_dir = os.path.join(project_path, "images")

    def run(self) -> bool:
        """
        执行图像生成阶段

        Returns:
            bool: 是否成功完成
        """
        print("\n" + "=" * 60)
        print("[IMAGE] 阶段 3/6: 图像生成")
        print("=" * 60)

        # 加载分镜
        storyboard_path = os.path.join(
            self.project_path, "storyboards", "storyboard.json"
        )
        if not os.path.exists(storyboard_path):
            print("[ERROR] 错误：找不到分镜文件，请先完成分镜设计阶段")
            return False

        with open(storyboard_path, "r", encoding="utf-8") as f:
            storyboard = json.load(f)

        total_shots = sum(scene["shot_count"] for scene in storyboard["scenes"])
        print(f"[VIDEO] 总分镜数: {total_shots}")
        print("[ART] 正在生成图像...")
        print(
            "   (注：这是演示版本，实际使用时需要接入图像生成API如Midjourney/Stable Diffusion/DALL-E)"
        )

        try:
            generated_images = []
            failed_images = []

            for scene in storyboard["scenes"]:
                print(f"\n[LOCATION] 场景: {scene['scene_title']}")

                for shot in scene["shots"]:
                    print(f"   [IMAGE] 分镜 {shot['shot_id']}...", end=" ")

                    # 生成图像
                    success = self._generate_image(shot)

                    if success:
                        generated_images.append(shot["shot_id"])
                        print("[OK]")
                    else:
                        failed_images.append(shot["shot_id"])
                        print("[FAIL]")

            # 创建图像清单
            self._create_image_manifest(storyboard, generated_images)

            # 更新状态
            self.state_manager.update_stage_status(
                "images",
                "completed",
                {
                    "total_shots": total_shots,
                    "generated": len(generated_images),
                    "failed": len(failed_images),
                    "output_files": [f"images/{img}.png" for img in generated_images]
                    + ["images/manifest.json"],
                },
            )

            print(f"\n[OK] 图像生成完成!")
            print(f"   - 总分镜: {total_shots}")
            print(f"   - 成功: {len(generated_images)}")
            print(f"   - 失败: {len(failed_images)}")
            print(f"   - 图像保存在: images/")

            return len(failed_images) == 0

        except Exception as e:
            print(f"\n[ERROR] 图像生成失败: {str(e)}")
            self.state_manager.update_stage_status(
                "images", "failed", {"error": str(e)}
            )
            return False

    def _generate_image(self, shot: Dict[str, Any]) -> bool:
        """
        生成单个图像

        这里创建占位文件，实际应用中会调用图像生成API
        """
        try:
            shot_id = shot["shot_id"]
            image_path = os.path.join(self.images_dir, f"{shot_id}.png")

            # 创建占位图像信息文件
            image_info = {
                "shot_id": shot_id,
                "type": shot["type"],
                "description": shot["description"],
                "prompt": shot["image_prompt"],
                "status": "placeholder",
                "note": "这是一个占位文件。实际使用时，这里应该调用图像生成API生成真实图像。",
            }

            info_path = os.path.join(self.images_dir, f"{shot_id}_info.json")
            with open(info_path, "w", encoding="utf-8") as f:
                json.dump(image_info, f, ensure_ascii=False, indent=2)

            # 创建一个占位图像文件（实际项目中应生成真实图像）
            # 这里创建一个简单的文本文件来表示占位
            with open(image_path, "w", encoding="utf-8") as f:
                f.write(f"# 占位图像: {shot_id}\n")
                f.write(f"# 描述: {shot['description']}\n")
                f.write(f"# 提示词: {shot['image_prompt']}\n")
                f.write("# \n")
                f.write("# 注意：这是一个占位文件。\n")
                f.write(
                    "# 在实际部署中，这里应该调用图像生成API（如Midjourney、DALL-E 3、Stable Diffusion等）\n"
                )
                f.write("# 使用上面的提示词生成真实的PNG图像。\n")

            return True

        except Exception as e:
            print(f"Error: {e}")
            return False

    def _create_image_manifest(
        self, storyboard: Dict[str, Any], generated_images: List[str]
    ):
        """
        创建图像清单文件
        """
        manifest = {
            "title": storyboard["title"],
            "total_images": len(generated_images),
            "style_guide": storyboard["style_guide"],
            "images": [],
        }

        for scene in storyboard["scenes"]:
            for shot in scene["shots"]:
                if shot["shot_id"] in generated_images:
                    manifest["images"].append(
                        {
                            "shot_id": shot["shot_id"],
                            "scene_id": scene["scene_id"],
                            "scene_title": scene["scene_title"],
                            "type": shot["type"],
                            "file": f"{shot['shot_id']}.png",
                            "duration": shot["duration_seconds"],
                            "prompt": shot["image_prompt"],
                        }
                    )

        manifest_path = os.path.join(self.images_dir, "manifest.json")
        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump(manifest, f, ensure_ascii=False, indent=2)
