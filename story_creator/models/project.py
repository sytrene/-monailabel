from __future__ import annotations

from datetime import datetime, timezone
from typing import Dict, List

from pydantic import BaseModel, Field

from .bible import StoryBible
from .cards import ActCard, ChapterCard, SectionCard, UnitCard, VolumeCard
from .execution import ExecutionParams
from .resources import CharacterEntry, PlotOutlineEntry, WorldEntry


class ProjectMeta(BaseModel):
    project_id: str
    name: str
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    description: str = ""


class StoryProject(BaseModel):
    meta: ProjectMeta

    story_bible: StoryBible = Field(default_factory=StoryBible)

    characters: Dict[str, CharacterEntry] = Field(default_factory=dict)
    world_entries: Dict[str, WorldEntry] = Field(default_factory=dict)
    plot_outlines: Dict[str, PlotOutlineEntry] = Field(default_factory=dict)

    execution_params: ExecutionParams = Field(default_factory=ExecutionParams)

    volumes: Dict[str, VolumeCard] = Field(default_factory=dict)
    sections: Dict[str, SectionCard] = Field(default_factory=dict)
    chapters: Dict[str, ChapterCard] = Field(default_factory=dict)
    acts: Dict[str, ActCard] = Field(default_factory=dict)
    units: Dict[str, UnitCard] = Field(default_factory=dict)

    volume_order: List[str] = Field(default_factory=list)
