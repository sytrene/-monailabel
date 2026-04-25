from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field

from .enums import Genre


class Braindump(BaseModel):
    worldview: str = ""
    magic_system: str = ""
    history: str = ""
    factions: str = ""
    characters_overview: str = ""
    plot_points: str = ""
    unresolved_questions: str = ""


class GenreDefinition(BaseModel):
    main_genre: Optional[Genre] = None
    sub_genre: str = ""
    tone: str = ""
    reference_works: List[str] = Field(default_factory=list)


class StyleGuide(BaseModel):
    language_tone: str = ""
    rhythm: str = ""
    narrative_technique: str = ""
    dialogue_style: str = ""
    prohibitions: List[str] = Field(default_factory=list)


class StoryBible(BaseModel):
    braindump: Braindump = Field(default_factory=Braindump)
    genre_definition: GenreDefinition = Field(default_factory=GenreDefinition)
    style_guide: StyleGuide = Field(default_factory=StyleGuide)
    synopsis: str = ""
