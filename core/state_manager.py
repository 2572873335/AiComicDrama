import json
import os
from datetime import datetime
from typing import Dict, List, Any, Optional


class StateManager:
    """状态管理器 - 管理features.json和progress.json"""

    def __init__(self, project_path: str):
        self.project_path = project_path
        self.features_file = os.path.join(project_path, "features.json")
        self.progress_file = os.path.join(project_path, "progress.json")

    def load_features(self) -> Dict[str, Any]:
        """加载功能清单"""
        if os.path.exists(self.features_file):
            with open(self.features_file, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    def save_features(self, features: Dict[str, Any]):
        """保存功能清单"""
        features["project_info"]["updated_at"] = datetime.now().isoformat()
        with open(self.features_file, "w", encoding="utf-8") as f:
            json.dump(features, f, ensure_ascii=False, indent=2)

    def load_progress(self) -> List[Dict[str, Any]]:
        """加载进度历史"""
        if os.path.exists(self.progress_file):
            with open(self.progress_file, "r", encoding="utf-8") as f:
                return json.load(f)
        return []

    def save_progress(self, progress_entry: Dict[str, Any]):
        """保存进度记录"""
        progress = self.load_progress()
        progress_entry["timestamp"] = datetime.now().isoformat()
        progress.append(progress_entry)
        with open(self.progress_file, "w", encoding="utf-8") as f:
            json.dump(progress, f, ensure_ascii=False, indent=2)

    def get_current_stage(self) -> Optional[Dict[str, Any]]:
        """获取当前应该执行的阶段"""
        features = self.load_features()
        stages = features.get("stages", [])

        for stage in stages:
            if stage.get("status") != "completed":
                return stage
        return None

    def update_stage_status(
        self, stage_id: str, status: str, details: Optional[Dict[str, Any]] = None
    ):
        """更新阶段状态"""
        features = self.load_features()
        stages = features.get("stages", [])

        for stage in stages:
            if stage["id"] == stage_id:
                stage["status"] = status
                if details:
                    stage["details"] = details
                break

        self.save_features(features)

        # 同时记录到进度历史
        self.save_progress(
            {
                "action": f"update_stage_{stage_id}",
                "status": status,
                "details": details or {},
            }
        )

    def is_project_complete(self) -> bool:
        """检查项目是否全部完成"""
        features = self.load_features()
        stages = features.get("stages", [])
        return all(stage.get("status") == "completed" for stage in stages)

    def get_project_summary(self) -> Dict[str, Any]:
        """获取项目摘要"""
        features = self.load_features()
        progress = self.load_progress()
        stages = features.get("stages", [])

        completed = sum(1 for s in stages if s.get("status") == "completed")
        total = len(stages)

        return {
            "project_name": features.get("project_info", {}).get("name", "Unknown"),
            "total_stages": total,
            "completed_stages": completed,
            "progress_percentage": (completed / total * 100) if total > 0 else 0,
            "current_stage": self.get_current_stage(),
            "last_updated": features.get("project_info", {}).get("updated_at"),
            "total_sessions": len(progress),
        }
