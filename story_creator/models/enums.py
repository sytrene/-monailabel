from enum import Enum


class NarrativeStyle(str, Enum):
    ominous = "ominous"
    fantastical = "fantastical"
    fast_paced = "fast_paced"
    upbeat = "upbeat"
    authoritative = "authoritative"
    conflicted = "conflicted"
    romantic = "romantic"
    sensual = "sensual"


class UnitStatus(str, Enum):
    pending = "pending"
    written = "written"
    accepted = "accepted"
    rejected = "rejected"


class UnitPurpose(str, Enum):
    plot = "plot"
    character = "character"
    world = "world"
    relationship = "relationship"
    theme = "theme"


class Tense(str, Enum):
    past = "past"
    present = "present"


class Genre(str, Enum):
    fantasy = "fantasy"
    sci_fi = "sci_fi"
    romance = "romance"
    thriller = "thriller"
    mystery = "mystery"
    literary = "literary"
    historical = "historical"
    horror = "horror"
    other = "other"
