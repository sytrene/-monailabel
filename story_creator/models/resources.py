from __future__ import annotations

from typing import List

from pydantic import BaseModel, Field


class CharacterEntry(BaseModel):
    character_id: str
    name: str
    role: str = ""
    pronouns: str = ""
    faction: str = ""
    personality: str = ""
    background: str = ""
    appearance: str = ""
    dialogue_style: str = ""
    notes: str = ""


class WorldEntry(BaseModel):
    world_id: str
    name: str
    entry_type: str = ""
    other_names: List[str] = Field(default_factory=list)
    description: str = ""
    notes: str = ""


class PlotOutlineEntry(BaseModel):
    entry_id: str
    chapter_id: str = ""
    scene_summary: str = ""
