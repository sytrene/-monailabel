from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional

from story_creator.models.project import ProjectMeta, StoryProject


class ProjectStore:
    DEFAULT_BASE = Path.home() / ".story_creator" / "projects"

    def __init__(self, base_path: Optional[Path] = None) -> None:
        self.base_path: Path = base_path or ProjectStore.DEFAULT_BASE
        self.base_path.mkdir(parents=True, exist_ok=True)

    def _project_path(self, project_id: str) -> Path:
        return self.base_path / f"{project_id}.json"

    def save(self, project: StoryProject) -> None:
        project.meta.updated_at = datetime.now(timezone.utc).isoformat()
        path = self._project_path(project.meta.project_id)
        with open(path, "w", encoding="utf-8") as f:
            f.write(project.model_dump_json(indent=2))

    def load(self, project_id: str) -> StoryProject:
        path = self._project_path(project_id)
        if not path.exists():
            raise FileNotFoundError(f"项目 '{project_id}' 未找到，路径：{path}")
        with open(path, encoding="utf-8") as f:
            return StoryProject.model_validate_json(f.read())

    def list_projects(self) -> List[ProjectMeta]:
        result = []
        for p in sorted(self.base_path.glob("*.json")):
            try:
                project = self.load(p.stem)
                result.append(project.meta)
            except Exception:
                continue
        return result

    def delete(self, project_id: str) -> None:
        path = self._project_path(project_id)
        if path.exists():
            path.unlink()

    def exists(self, project_id: str) -> bool:
        return self._project_path(project_id).exists()
