"""多项目工作区管理"""
import json
import os

import config


class Workspace:
    """管理多个审计项目"""

    def __init__(self):
        self.config_file = os.path.join(config.DATA_DIR, "workspace.json")
        os.makedirs(config.DATA_DIR, exist_ok=True)
        self._config = self._load()

    def _load(self) -> dict:
        if os.path.exists(self.config_file):
            with open(self.config_file, "r", encoding="utf-8") as f:
                return json.load(f)
        return {"projects": []}

    def _save(self):
        with open(self.config_file, "w", encoding="utf-8") as f:
            json.dump(self._config, f, ensure_ascii=False, indent=2)

    def add_project(self, name: str, path: str):
        """添加项目"""
        for p in self._config["projects"]:
            if p["path"] == path:
                return
        self._config["projects"].append({"name": name, "path": path})
        self._save()

    def remove_project(self, path: str):
        """移除项目"""
        self._config["projects"] = [p for p in self._config["projects"] if p["path"] != path]
        self._save()

    def list_projects(self) -> list:
        """列出所有项目"""
        return self._config["projects"]
