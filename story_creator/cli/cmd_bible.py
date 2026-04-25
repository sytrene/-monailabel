from __future__ import annotations

import argparse

from story_creator.models.enums import Genre
from story_creator.storage.project_store import ProjectStore
from story_creator.utils.display import print_field, print_header, print_list_field
from story_creator.utils.prompt_helpers import prompt_enum, prompt_field, prompt_list, prompt_multiline

_SECTIONS = ["braindump", "genre", "style", "synopsis"]


def register(subparsers: argparse._SubParsersAction) -> None:
    p = subparsers.add_parser("bible", help="故事圣经管理")
    sub = p.add_subparsers(dest="bible_cmd", required=True)

    ps = sub.add_parser("show", help="查看故事圣经")
    ps.add_argument("--project", required=True)
    ps.set_defaults(func=cmd_show)

    pe = sub.add_parser("edit", help="编辑故事圣经")
    pe.add_argument("--project", required=True)
    pe.add_argument("--section", required=True, choices=_SECTIONS, help="braindump/genre/style/synopsis")
    pe.set_defaults(func=cmd_edit)


def cmd_show(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    b = project.story_bible
    print_header(f"故事圣经 — {project.meta.name}")

    print("\n── A. 设定库（Braindump）")
    for attr, label in [
        ("worldview", "宇宙与世界观"),
        ("magic_system", "魔法/力量系统"),
        ("history", "历史与事件"),
        ("factions", "组织与派系"),
        ("characters_overview", "人物背景"),
        ("plot_points", "情节要点"),
        ("unresolved_questions", "未解决的问题"),
    ]:
        print_field(label, getattr(b.braindump, attr))

    print("\n── B. 类型定义")
    g = b.genre_definition
    print_field("主要类型", g.main_genre.value if g.main_genre else "")
    print_field("次要类型", g.sub_genre)
    print_field("基调", g.tone)
    print_list_field("参考作品", g.reference_works)

    print("\n── C. 风格指南")
    s = b.style_guide
    print_field("语言与基调", s.language_tone)
    print_field("节奏", s.rhythm)
    print_field("叙事手法", s.narrative_technique)
    print_field("对话风格", s.dialogue_style)
    print_list_field("禁止/避免", s.prohibitions)

    print("\n── D. 故事简介")
    print(b.synopsis or "  （未填写）")
    print()


def cmd_edit(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    b = project.story_bible

    if args.section == "braindump":
        print_header("编辑设定库（Braindump）")
        bd = b.braindump
        bd.worldview = prompt_multiline("宇宙与世界观", bd.worldview)
        bd.magic_system = prompt_multiline("魔法/力量系统", bd.magic_system)
        bd.history = prompt_multiline("历史与事件", bd.history)
        bd.factions = prompt_multiline("组织与派系", bd.factions)
        bd.characters_overview = prompt_multiline("人物背景", bd.characters_overview)
        bd.plot_points = prompt_multiline("情节要点", bd.plot_points)
        bd.unresolved_questions = prompt_multiline("未解决的问题", bd.unresolved_questions)

    elif args.section == "genre":
        print_header("编辑类型定义")
        g = b.genre_definition
        g.main_genre = prompt_enum("主要类型", Genre, g.main_genre)
        g.sub_genre = prompt_field("次要类型（如奇幻/科幻）", g.sub_genre)
        g.tone = prompt_field("基调（整体情感氛围）", g.tone)
        g.reference_works = prompt_list("参考作品", g.reference_works)

    elif args.section == "style":
        print_header("编辑风格指南")
        s = b.style_guide
        s.language_tone = prompt_field("语言与基调", s.language_tone)
        s.rhythm = prompt_field("节奏", s.rhythm)
        s.narrative_technique = prompt_field("叙事手法", s.narrative_technique)
        s.dialogue_style = prompt_field("对话风格", s.dialogue_style)
        s.prohibitions = prompt_list("禁止/避免事项", s.prohibitions)

    elif args.section == "synopsis":
        print_header("编辑故事简介")
        b.synopsis = prompt_multiline("故事简介（2-3段，200-300字）", b.synopsis)

    store.save(project)
    print(f"✓ 故事圣经已更新（{args.section}）")
