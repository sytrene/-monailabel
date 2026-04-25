from __future__ import annotations

import argparse
import uuid

from story_creator.models.resources import CharacterEntry, PlotOutlineEntry, WorldEntry
from story_creator.storage.project_store import ProjectStore
from story_creator.utils.display import print_field, print_header, print_list_field
from story_creator.utils.prompt_helpers import prompt_bool, prompt_field, prompt_list


def register(subparsers: argparse._SubParsersAction) -> None:
    p = subparsers.add_parser("resource", help="资源库管理（人物、世界观、情节）")
    sub = p.add_subparsers(dest="resource_type", required=True)
    _register_character(sub)
    _register_world(sub)
    _register_plot(sub)


# ── Character ──────────────────────────────────────────────────

def _register_character(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("character", help="人物表")
    csub = p.add_subparsers(dest="char_cmd", required=True)

    for cmd, help_text in [("add", "添加人物"), ("list", "列出人物"), ("show", "查看人物"), ("edit", "编辑人物"), ("delete", "删除人物")]:
        cp = csub.add_parser(cmd, help=help_text)
        cp.add_argument("--project", required=True)
        if cmd in ("show", "edit", "delete"):
            cp.add_argument("--character", required=True, help="人物 ID")
        cp.set_defaults(func=globals()[f"cmd_char_{cmd}"])


def cmd_char_add(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    char_id = f"char_{uuid.uuid4().hex[:6]}"
    print_header("添加人物")
    name = prompt_field("姓名", required=True)
    entry = CharacterEntry(character_id=char_id, name=name)
    entry.role = prompt_field("角色定位（如：主角/反派/配角）")
    entry.pronouns = prompt_field("代词（如：他/她/它）")
    entry.faction = prompt_field("所属势力/派系")
    entry.personality = prompt_field("性格特征")
    entry.background = prompt_field("背景来历")
    entry.appearance = prompt_field("外观描述")
    entry.dialogue_style = prompt_field("对话风格")
    entry.notes = prompt_field("备注（核心伤口等）")
    project.characters[char_id] = entry
    store.save(project)
    print(f"✓ 人物已添加：{name}（ID: {char_id}）")


def cmd_char_list(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    if not project.characters:
        print("暂无人物。")
        return
    print_header(f"人物表 — {project.meta.name}")
    for c in project.characters.values():
        print(f"  {c.character_id}  {c.name:<20}  {c.role:<12}  {c.faction}")


def cmd_char_show(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    c = project.characters.get(args.character)
    if not c:
        print(f"未找到人物：{args.character}")
        return
    print_header(f"人物：{c.name}")
    for attr, label in [
        ("character_id", "ID"), ("role", "角色"), ("pronouns", "代词"),
        ("faction", "所属"), ("personality", "性格"), ("background", "背景"),
        ("appearance", "外观"), ("dialogue_style", "对话风格"), ("notes", "备注"),
    ]:
        print_field(label, getattr(c, attr))


def cmd_char_edit(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    c = project.characters.get(args.character)
    if not c:
        print(f"未找到人物：{args.character}")
        return
    print_header(f"编辑人物：{c.name}")
    c.name = prompt_field("姓名", c.name, required=True)
    c.role = prompt_field("角色定位", c.role)
    c.pronouns = prompt_field("代词", c.pronouns)
    c.faction = prompt_field("所属势力/派系", c.faction)
    c.personality = prompt_field("性格特征", c.personality)
    c.background = prompt_field("背景来历", c.background)
    c.appearance = prompt_field("外观描述", c.appearance)
    c.dialogue_style = prompt_field("对话风格", c.dialogue_style)
    c.notes = prompt_field("备注", c.notes)
    store.save(project)
    print(f"✓ 人物已更新：{c.name}")


def cmd_char_delete(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    c = project.characters.get(args.character)
    if not c:
        print(f"未找到人物：{args.character}")
        return
    if prompt_bool(f"确认删除人物「{c.name}」？"):
        del project.characters[args.character]
        store.save(project)
        print(f"✓ 已删除：{c.name}")
    else:
        print("已取消。")


# ── World ──────────────────────────────────────────────────────

def _register_world(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("world", help="世界观表")
    wsub = p.add_subparsers(dest="world_cmd", required=True)

    for cmd, help_text in [("add", "添加条目"), ("list", "列出条目"), ("show", "查看条目"), ("edit", "编辑条目"), ("delete", "删除条目")]:
        wp = wsub.add_parser(cmd, help=help_text)
        wp.add_argument("--project", required=True)
        if cmd in ("show", "edit", "delete"):
            wp.add_argument("--world", required=True, help="世界观 ID")
        wp.set_defaults(func=globals()[f"cmd_world_{cmd}"])


def cmd_world_add(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    world_id = f"world_{uuid.uuid4().hex[:6]}"
    print_header("添加世界观条目")
    name = prompt_field("名称", required=True)
    entry = WorldEntry(world_id=world_id, name=name)
    entry.entry_type = prompt_field("类型（地点/概念/物品/势力等）")
    entry.other_names = prompt_list("其他名称")
    entry.description = prompt_field("描写")
    entry.notes = prompt_field("备注")
    project.world_entries[world_id] = entry
    store.save(project)
    print(f"✓ 条目已添加：{name}（ID: {world_id}）")


def cmd_world_list(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    if not project.world_entries:
        print("暂无世界观条目。")
        return
    print_header(f"世界观表 — {project.meta.name}")
    for w in project.world_entries.values():
        print(f"  {w.world_id}  {w.name:<25}  {w.entry_type}")


def cmd_world_show(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    w = project.world_entries.get(args.world)
    if not w:
        print(f"未找到条目：{args.world}")
        return
    print_header(f"世界观：{w.name}")
    print_field("ID", w.world_id)
    print_field("类型", w.entry_type)
    print_list_field("其他名称", w.other_names)
    print_field("描写", w.description)
    print_field("备注", w.notes)


def cmd_world_edit(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    w = project.world_entries.get(args.world)
    if not w:
        print(f"未找到条目：{args.world}")
        return
    print_header(f"编辑世界观：{w.name}")
    w.name = prompt_field("名称", w.name, required=True)
    w.entry_type = prompt_field("类型", w.entry_type)
    w.other_names = prompt_list("其他名称", w.other_names)
    w.description = prompt_field("描写", w.description)
    w.notes = prompt_field("备注", w.notes)
    store.save(project)
    print(f"✓ 条目已更新：{w.name}")


def cmd_world_delete(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    w = project.world_entries.get(args.world)
    if not w:
        print(f"未找到条目：{args.world}")
        return
    if prompt_bool(f"确认删除「{w.name}」？"):
        del project.world_entries[args.world]
        store.save(project)
        print(f"✓ 已删除：{w.name}")
    else:
        print("已取消。")


# ── Plot Outline ───────────────────────────────────────────────

def _register_plot(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("plot", help="情节大纲表")
    psub = p.add_subparsers(dest="plot_cmd", required=True)

    for cmd, help_text in [("add", "添加条目"), ("list", "列出条目"), ("edit", "编辑条目"), ("delete", "删除条目")]:
        pp = psub.add_parser(cmd, help=help_text)
        pp.add_argument("--project", required=True)
        if cmd in ("edit", "delete"):
            pp.add_argument("--plot", required=True, help="情节 ID")
        pp.set_defaults(func=globals()[f"cmd_plot_{cmd}"])


def cmd_plot_add(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    plot_id = f"plot_{uuid.uuid4().hex[:6]}"
    print_header("添加情节大纲")
    chapter_id = prompt_field("关联章节 ID（可留空）")
    scene_summary = prompt_field("场景摘要", required=True)
    entry = PlotOutlineEntry(entry_id=plot_id, chapter_id=chapter_id, scene_summary=scene_summary)
    project.plot_outlines[plot_id] = entry
    store.save(project)
    print(f"✓ 情节已添加（ID: {plot_id}）")


def cmd_plot_list(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    if not project.plot_outlines:
        print("暂无情节大纲。")
        return
    print_header(f"情节大纲 — {project.meta.name}")
    for po in project.plot_outlines.values():
        chap = f"[{po.chapter_id}]" if po.chapter_id else ""
        print(f"  {po.entry_id}  {chap:<12}  {po.scene_summary[:50]}")


def cmd_plot_edit(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    po = project.plot_outlines.get(args.plot)
    if not po:
        print(f"未找到条目：{args.plot}")
        return
    po.chapter_id = prompt_field("关联章节 ID", po.chapter_id)
    po.scene_summary = prompt_field("场景摘要", po.scene_summary, required=True)
    store.save(project)
    print(f"✓ 情节已更新：{args.plot}")


def cmd_plot_delete(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    if args.plot not in project.plot_outlines:
        print(f"未找到条目：{args.plot}")
        return
    if prompt_bool(f"确认删除情节条目 {args.plot}？"):
        del project.plot_outlines[args.plot]
        store.save(project)
        print(f"✓ 已删除：{args.plot}")
    else:
        print("已取消。")
