from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field

from .enums import NarrativeStyle


class WordCountTargets(BaseModel):
    per_chapter: int = 3000
    per_unit: int = 800


class ExecutionParams(BaseModel):
    default_pov: str = ""
    default_tense: str = ""
    word_count_targets: WordCountTargets = Field(default_factory=WordCountTargets)
    narrative_style: Optional[NarrativeStyle] = None
    quality_threshold: int = 70
