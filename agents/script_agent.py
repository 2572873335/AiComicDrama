import json
import os
from typing import Dict, Any, List
from core.state_manager import StateManager


class ScriptAgent:
    """剧本生成智能体 - 负责生成漫剧剧本"""

    def __init__(self, project_path: str):
        self.project_path = project_path
        self.state_manager = StateManager(project_path)
        self.scripts_dir = os.path.join(project_path, "scripts")

    def run(self) -> bool:
        """
        执行剧本生成阶段

        Returns:
            bool: 是否成功完成
        """
        print("\n" + "=" * 60)
        print("[VIDEO] 阶段 1/6: 剧本生成")
        print("=" * 60)

        # 获取项目信息
        features = self.state_manager.load_features()
        theme = features["project_info"]["theme"]

        print(f"[BOOK] 主题: {theme}")
        print("[NOTE] 正在生成剧本...")

        try:
            # 生成剧本结构
            script = self._generate_script(theme)

            # 保存剧本
            script_path = os.path.join(self.scripts_dir, "script.json")
            with open(script_path, "w", encoding="utf-8") as f:
                json.dump(script, f, ensure_ascii=False, indent=2)

            # 保存角色设定
            characters_path = os.path.join(self.scripts_dir, "characters.json")
            with open(characters_path, "w", encoding="utf-8") as f:
                json.dump(script["characters"], f, ensure_ascii=False, indent=2)

            # 生成人类可读的剧本文本
            self._generate_script_text(script)

            # 更新状态
            self.state_manager.update_stage_status(
                "script",
                "completed",
                {
                    "scenes_count": len(script["scenes"]),
                    "characters_count": len(script["characters"]),
                    "output_files": ["script.json", "characters.json", "script.txt"],
                },
            )

            print(f"[OK] 剧本生成完成!")
            print(f"   - 场景数量: {len(script['scenes'])}")
            print(f"   - 角色数量: {len(script['characters'])}")
            print(
                f"   - 输出文件: scripts/script.json, scripts/characters.json, scripts/script.txt"
            )

            return True

        except Exception as e:
            print(f"[ERROR] 剧本生成失败: {str(e)}")
            self.state_manager.update_stage_status(
                "script", "failed", {"error": str(e)}
            )
            return False

    def _generate_script(self, theme: str) -> Dict[str, Any]:
        """
        生成漫剧剧本

        这里使用模板方式演示，实际应用中可以接入LLM API
        """
        # 示例剧本结构
        script = {
            "title": f"《{theme}》",
            "theme": theme,
            "synopsis": f"这是一个关于{theme}的故事...",
            "characters": [
                {
                    "id": "char_1",
                    "name": "主角A",
                    "age": "18岁",
                    "gender": "女",
                    "personality": "开朗活泼，充满好奇心",
                    "appearance": "黑色长发，校服",
                    "voice_type": "清脆少女音",
                },
                {
                    "id": "char_2",
                    "name": "主角B",
                    "age": "19岁",
                    "gender": "男",
                    "personality": "冷静沉稳，有点内向",
                    "appearance": "短发，眼镜，休闲装",
                    "voice_type": "温和少年音",
                },
            ],
            "scenes": [
                {
                    "id": "scene_1",
                    "title": "开场",
                    "location": "学校走廊",
                    "time": "早晨",
                    "atmosphere": "阳光明媚，充满希望",
                    "narration": "新学期开始了，樱花飘落的校园里充满了青春的气息。",
                    "dialogues": [
                        {
                            "character_id": "char_1",
                            "text": "早上好！今天也要加油哦！",
                            "emotion": "开心",
                        },
                        {
                            "character_id": "char_2",
                            "text": "嗯，早上好。",
                            "emotion": "平静",
                        },
                    ],
                    "actions": "主角A挥手打招呼，主角B轻轻点头回应",
                },
                {
                    "id": "scene_2",
                    "title": "相遇",
                    "location": "图书馆",
                    "time": "午后",
                    "atmosphere": "安静祥和",
                    "narration": "午后的图书馆里，阳光透过窗户洒在书架上。",
                    "dialogues": [
                        {
                            "character_id": "char_2",
                            "text": "这本书...你也喜欢吗？",
                            "emotion": "惊讶",
                        },
                        {
                            "character_id": "char_1",
                            "text": "是啊！没想到你也看过！",
                            "emotion": "惊喜",
                        },
                    ],
                    "actions": "两人同时伸手去拿同一本书，尴尬又惊喜地对视",
                },
                {
                    "id": "scene_3",
                    "title": "冲突",
                    "location": "天台",
                    "time": "黄昏",
                    "atmosphere": "紧张，夕阳余晖",
                    "narration": "误会产生了，两人站在天台上，气氛有些凝重。",
                    "dialogues": [
                        {
                            "character_id": "char_1",
                            "text": "你为什么不相信我？",
                            "emotion": "伤心",
                        },
                        {
                            "character_id": "char_2",
                            "text": "我只是...不知道该怎么表达。",
                            "emotion": "内疚",
                        },
                    ],
                    "actions": "主角A转过身去，主角B犹豫着想要伸手",
                },
                {
                    "id": "scene_4",
                    "title": "和解",
                    "location": "公园",
                    "time": "傍晚",
                    "atmosphere": "温馨，微风习习",
                    "narration": "误会终于解开了，两人坐在长椅上，夕阳染红了天空。",
                    "dialogues": [
                        {
                            "character_id": "char_2",
                            "text": "对不起，我不该怀疑你。",
                            "emotion": "真诚",
                        },
                        {
                            "character_id": "char_1",
                            "text": "没关系，我们以后要更加信任彼此哦！",
                            "emotion": "微笑",
                        },
                    ],
                    "actions": "主角B深深鞠躬道歉，主角A笑着拉起他的手",
                },
                {
                    "id": "scene_5",
                    "title": "结局",
                    "location": "樱花树下",
                    "time": "春天",
                    "atmosphere": "浪漫，樱花飞舞",
                    "narration": "又是一年樱花季，两人的友谊已经升华成了更深的羁绊。",
                    "dialogues": [
                        {
                            "character_id": "char_1",
                            "text": "谢谢你一直陪在我身边。",
                            "emotion": "感动",
                        },
                        {
                            "character_id": "char_2",
                            "text": "我也是。以后也请多多关照。",
                            "emotion": "温柔",
                        },
                    ],
                    "actions": "樱花飘落，两人相视而笑，画面定格",
                },
            ],
        }

        return script

    def _generate_script_text(self, script: Dict[str, Any]):
        """生成人类可读的剧本文本"""
        text_lines = []
        text_lines.append(f"# {script['title']}\n")
        text_lines.append(f"**主题**: {script['theme']}\n")
        text_lines.append(f"**简介**: {script['synopsis']}\n")

        text_lines.append("\n## 角色介绍\n")
        for char in script["characters"]:
            text_lines.append(f"\n### {char['name']}")
            text_lines.append(f"- **年龄**: {char['age']}")
            text_lines.append(f"- **性别**: {char['gender']}")
            text_lines.append(f"- **性格**: {char['personality']}")
            text_lines.append(f"- **外貌**: {char['appearance']}")
            text_lines.append(f"- **声线**: {char['voice_type']}")

        text_lines.append("\n\n## 场景\n")
        for scene in script["scenes"]:
            text_lines.append(f"\n### {scene['title']} (场景 {scene['id']})")
            text_lines.append(f"**地点**: {scene['location']}")
            text_lines.append(f"**时间**: {scene['time']}")
            text_lines.append(f"**氛围**: {scene['atmosphere']}")
            text_lines.append(f"\n**旁白**: {scene['narration']}")

            if scene["dialogues"]:
                text_lines.append(f"\n**对话**:")
                for dialogue in scene["dialogues"]:
                    char_name = next(
                        (
                            c["name"]
                            for c in script["characters"]
                            if c["id"] == dialogue["character_id"]
                        ),
                        "未知",
                    )
                    text_lines.append(
                        f"- {char_name} ({dialogue['emotion']}): {dialogue['text']}"
                    )

            text_lines.append(f"\n**动作**: {scene['actions']}\n")

        script_text_path = os.path.join(self.scripts_dir, "script.txt")
        with open(script_text_path, "w", encoding="utf-8") as f:
            f.write("\n".join(text_lines))
