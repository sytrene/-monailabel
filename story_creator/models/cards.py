from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field

from .enums import Tense, UnitPurpose, UnitStatus


class VolumeCard(BaseModel):
    volume_id: str
    title: str
    goal: str = ""
    theme: str = ""
    tone: str = ""
    pov: str = ""
    tense: Optional[Tense] = None
    estimated_chapters: int = 0
    start_state: str = ""
    end_state: str = ""
    section_ids: List[str] = Field(default_factory=list)


class SectionCard(BaseModel):
    section_id: str
    title: str
    parent_volume_id: str
    section_type: str = ""
    core_question: str = ""
    pov: str = ""
    pov_character_id: Optional[str] = None
    tense: Optional[Tense] = None
    start_state: str = ""
    end_state: str = ""
    emotional_arc: str = ""
    chapter_ids: List[str] = Field(default_factory=list)


class ChapterCard(BaseModel):
    chapter_id: str
    title: str
    parent_section_id: str
    pov: str = ""
    pov_character_id: Optional[str] = None
    tense: Optional[Tense] = None
    chapter_task: str = ""
    chapter_turning_point: str = ""
    ending_state: str = ""
    target_word_count: int = 3000
    act_count: int = 0
    act_ids: List[str] = Field(default_factory=list)


class ActCard(BaseModel):
    act_id: str
    title: str
    parent_chapter_id: str
    act_goal: str = ""
    emotional_arc: str = ""
    ending_state: str = ""
    unit_count: int = 0
    unit_ids: List[str] = Field(default_factory=list)


class UnitCard(BaseModel):
    unit_id: str
    unit_number: int
    parent_act_id: str
    location: str = ""
    pov_character_id: Optional[str] = None
    purpose: List[UnitPurpose] = Field(default_factory=list)
    opening_state: str = ""
    ending_state: str = ""
    prohibitions: List[str] = Field(default_factory=list)
    target_word_count: int = 800
    status: UnitStatus = UnitStatus.pending
    written_content: str = ""
    quality_score: Optional[int] = None
    pre_checklist_passed: Optional[bool] = None
    post_checklist_passed: Optional[bool] = None
