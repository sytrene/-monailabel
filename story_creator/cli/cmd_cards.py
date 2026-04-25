from __future__ import annotations

import argparse
import uuid

from story_creator.models.cards import ActCard, ChapterCard, SectionCard, UnitCard, VolumeCard
from story_creator.models.enums import Tense, UnitPurpose
from story_creator.storage.project_store import ProjectStore
from story_creator.utils.display import print_field, print_header, print_list_field
from story_creator.utils.prompt_helpers import prompt_enum, prompt_field, prompt_int, prompt_list


def register(subparsers: argparse._SubParsersAction) -> None:
    p = subparsers.add_parser("card", help="五层结构卡管理")
    sub = p.add_subparsers(dest="card_type", required=True)
    _register_volume(sub)
    _register_section(sub)
    _register_chapter(sub)
    _register_act(sub)
    _register_unit(sub)


# ── Volume ─────────────────────────────────────────────────────

def _register_volume(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("volume", help="卷级卡（Layer 1）")
    vsub = p.add_subparsers(dest="volume_cmd", required=True)
    for cmd, help_text in [("add", "添加卷"), ("list", "列出所有卷"), ("show", "查看卷"), ("edit", "编辑卷")]:
        vp = vsub.add_parser(cmd, help=help_text)
        vp.add_argument("--project", required=True)
        if cmd in ("show", "edit"):
            vp.add_argument("--volume", required=True)
        vp.set_defaults(func=globals()[f"cmd_volume_{cmd}"])


def cmd_volume_add(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    vol_id = f"vol_{uuid.uuid4().hex[:6]}"
    print_header("添加卷级卡（Volume）")
    title = prompt_field("卷标题", required=True)
    card = VolumeCard(volume_id=vol_id, title=title)
    card.goal = prompt_field("卷目标（这卷要回答的核心问题）")
    card.theme = prompt_field("主题（一句话概括）")
    card.tone = prompt_field("基调（整体情感氛围）")
    card.pov = prompt_field("视角（如：第三人称单一/第一人称）")
    card.tense = prompt_enum("时态", Tense, card.tense)
    card.estimated_chapters = prompt_int("预计章数", card.estimated_chapters)
    card.start_state = prompt_field("起始状态（卷开始时的世界/人物状态）")
    card.end_state = prompt_field("结束状态（卷结束时应达到的状态）")
    project.volumes[vol_id] = card
    project.volume_order.append(vol_id)
    store.save(project)
    print(f"✓ 卷已添加：{title}（ID: {vol_id}）")


def cmd_volume_list(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    if not project.volumes:
        print("暂无卷级卡。")
        return
    print_header(f"卷列表 — {project.meta.name}")
    for vid in project.volume_order:
        v = project.volumes.get(vid)
        if v:
            secs = len(v.section_ids)
            print(f"  {v.volume_id}  {v.title:<30}  节数：{secs}  预计章数：{v.estimated_chapters}")


def cmd_volume_show(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    v = project.volumes.get(args.volume)
    if not v:
        print(f"未找到卷：{args.volume}")
        return
    print_header(f"卷级卡：{v.title}")
    for attr, label in [
        ("volume_id", "ID"), ("goal", "卷目标"), ("theme", "主题"), ("tone", "基调"),
        ("pov", "视角"), ("estimated_chapters", "预计章数"),
        ("start_state", "起始状态"), ("end_state", "结束状态"),
    ]:
        print_field(label, str(getattr(v, attr)))
    print_list_field("包含节", v.section_ids)


def cmd_volume_edit(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    v = project.volumes.get(args.volume)
    if not v:
        print(f"未找到卷：{args.volume}")
        return
    print_header(f"编辑卷级卡：{v.title}")
    v.title = prompt_field("卷标题", v.title, required=True)
    v.goal = prompt_field("卷目标", v.goal)
    v.theme = prompt_field("主题", v.theme)
    v.tone = prompt_field("基调", v.tone)
    v.pov = prompt_field("视角", v.pov)
    v.tense = prompt_enum("时态", Tense, v.tense)
    v.estimated_chapters = prompt_int("预计章数", v.estimated_chapters)
    v.start_state = prompt_field("起始状态", v.start_state)
    v.end_state = prompt_field("结束状态", v.end_state)
    store.save(project)
    print(f"✓ 卷已更新：{v.title}")


# ── Section ────────────────────────────────────────────────────

def _register_section(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("section", help="节级卡（Layer 2）")
    ssub = p.add_subparsers(dest="section_cmd", required=True)
    for cmd, help_text in [("add", "添加节"), ("list", "列出节"), ("show", "查看节"), ("edit", "编辑节")]:
        sp = ssub.add_parser(cmd, help=help_text)
        sp.add_argument("--project", required=True)
        if cmd == "add":
            sp.add_argument("--volume", required=True, help="所属卷 ID")
        if cmd in ("show", "edit"):
            sp.add_argument("--section", required=True)
        sp.set_defaults(func=globals()[f"cmd_section_{cmd}"])


def cmd_section_add(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    if args.volume not in project.volumes:
        print(f"未找到卷：{args.volume}")
        return
    sec_id = f"sec_{uuid.uuid4().hex[:6]}"
    print_header("添加节级卡（Section）")
    title = prompt_field("节标题", required=True)
    card = SectionCard(section_id=sec_id, title=title, parent_volume_id=args.volume)
    card.section_type = prompt_field("节类型（主线/反派线/关系线/双线交叉）")
    card.core_question = prompt_field("核心问题（这条线要回答什么）")
    card.pov = prompt_field("视角")
    card.pov_character_id = prompt_field("视角角色 ID（可留空）") or None
    card.tense = prompt_enum("时态", Tense, card.tense)
    card.start_state = prompt_field("起始状态")
    card.end_state = prompt_field("结束状态")
    card.emotional_arc = prompt_field("情绪曲线（如：兴奋→挫败→决心）")
    project.sections[sec_id] = card
    project.volumes[args.volume].section_ids.append(sec_id)
    store.save(project)
    print(f"✓ 节已添加：{title}（ID: {sec_id}）")


def cmd_section_list(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    if not project.sections:
        print("暂无节级卡。")
        return
    print_header(f"节列表 — {project.meta.name}")
    for s in project.sections.values():
        vol_title = project.volumes.get(s.parent_volume_id, {})
        vol_name = getattr(vol_title, "title", s.parent_volume_id) if vol_title else s.parent_volume_id
        print(f"  {s.section_id}  {s.title:<28}  所属卷：{vol_name[:20]}")


def cmd_section_show(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    s = project.sections.get(args.section)
    if not s:
        print(f"未找到节：{args.section}")
        return
    print_header(f"节级卡：{s.title}")
    for attr, label in [
        ("section_id", "ID"), ("parent_volume_id", "所属卷"), ("section_type", "节类型"),
        ("core_question", "核心问题"), ("pov", "视角"), ("pov_character_id", "视角角色 ID"),
        ("start_state", "起始状态"), ("end_state", "结束状态"), ("emotional_arc", "情绪曲线"),
    ]:
        print_field(label, str(getattr(s, attr) or ""))
    print_list_field("包含章节", s.chapter_ids)


def cmd_section_edit(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    s = project.sections.get(args.section)
    if not s:
        print(f"未找到节：{args.section}")
        return
    print_header(f"编辑节级卡：{s.title}")
    s.title = prompt_field("节标题", s.title, required=True)
    s.section_type = prompt_field("节类型", s.section_type)
    s.core_question = prompt_field("核心问题", s.core_question)
    s.pov = prompt_field("视角", s.pov)
    s.pov_character_id = prompt_field("视角角色 ID", s.pov_character_id or "") or None
    s.tense = prompt_enum("时态", Tense, s.tense)
    s.start_state = prompt_field("起始状态", s.start_state)
    s.end_state = prompt_field("结束状态", s.end_state)
    s.emotional_arc = prompt_field("情绪曲线", s.emotional_arc)
    store.save(project)
    print(f"✓ 节已更新：{s.title}")


# ── Chapter ────────────────────────────────────────────────────

def _register_chapter(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("chapter", help="章级卡（Layer 3）")
    csub = p.add_subparsers(dest="chapter_cmd", required=True)
    for cmd, help_text in [("add", "添加章"), ("list", "列出章"), ("show", "查看章"), ("edit", "编辑章")]:
        cp = csub.add_parser(cmd, help=help_text)
        cp.add_argument("--project", required=True)
        if cmd == "add":
            cp.add_argument("--section", required=True, help="所属节 ID")
        if cmd in ("show", "edit"):
            cp.add_argument("--chapter", required=True)
        cp.set_defaults(func=globals()[f"cmd_chapter_{cmd}"])


def cmd_chapter_add(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    if args.section not in project.sections:
        print(f"未找到节：{args.section}")
        return
    chap_id = f"chap_{uuid.uuid4().hex[:6]}"
    print_header("添加章级卡（Chapter）")
    title = prompt_field("章标题", required=True)
    card = ChapterCard(chapter_id=chap_id, title=title, parent_section_id=args.section)
    card.pov = prompt_field("视角")
    card.pov_character_id = prompt_field("视角角色 ID（可留空）") or None
    card.tense = prompt_enum("时态", Tense, card.tense)
    card.chapter_task = prompt_field("本章任务（必须完成的叙事功能）")
    card.chapter_turning_point = prompt_field("本章转折（章末的关键变化点）")
    card.ending_state = prompt_field("结尾状态")
    card.target_word_count = prompt_int("目标字数", card.target_word_count)
    card.act_count = prompt_int("包含幕数（Act 数量）", card.act_count)
    project.chapters[chap_id] = card
    project.sections[args.section].chapter_ids.append(chap_id)
    store.save(project)
    print(f"✓ 章已添加：{title}（ID: {chap_id}）")


def cmd_chapter_list(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    if not project.chapters:
        print("暂无章级卡。")
        return
    print_header(f"章列表 — {project.meta.name}")
    for c in project.chapters.values():
        acts = len(c.act_ids)
        print(f"  {c.chapter_id}  {c.title:<28}  幕数：{acts}  目标字数：{c.target_word_count}")


def cmd_chapter_show(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    c = project.chapters.get(args.chapter)
    if not c:
        print(f"未找到章：{args.chapter}")
        return
    print_header(f"章级卡：{c.title}")
    for attr, label in [
        ("chapter_id", "ID"), ("parent_section_id", "所属节"),
        ("pov", "视角"), ("pov_character_id", "视角角色 ID"),
        ("chapter_task", "本章任务"), ("chapter_turning_point", "本章转折"),
        ("ending_state", "结尾状态"), ("target_word_count", "目标字数"), ("act_count", "包含幕数"),
    ]:
        print_field(label, str(getattr(c, attr) or ""))
    print_list_field("包含幕", c.act_ids)


def cmd_chapter_edit(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    c = project.chapters.get(args.chapter)
    if not c:
        print(f"未找到章：{args.chapter}")
        return
    print_header(f"编辑章级卡：{c.title}")
    c.title = prompt_field("章标题", c.title, required=True)
    c.pov = prompt_field("视角", c.pov)
    c.pov_character_id = prompt_field("视角角色 ID", c.pov_character_id or "") or None
    c.tense = prompt_enum("时态", Tense, c.tense)
    c.chapter_task = prompt_field("本章任务", c.chapter_task)
    c.chapter_turning_point = prompt_field("本章转折", c.chapter_turning_point)
    c.ending_state = prompt_field("结尾状态", c.ending_state)
    c.target_word_count = prompt_int("目标字数", c.target_word_count)
    c.act_count = prompt_int("包含幕数", c.act_count)
    store.save(project)
    print(f"✓ 章已更新：{c.title}")


# ── Act ────────────────────────────────────────────────────────

def _register_act(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("act", help="幕级卡（Layer 4）")
    asub = p.add_subparsers(dest="act_cmd", required=True)
    for cmd, help_text in [("add", "添加幕"), ("list", "列出幕"), ("show", "查看幕"), ("edit", "编辑幕")]:
        ap = asub.add_parser(cmd, help=help_text)
        ap.add_argument("--project", required=True)
        if cmd == "add":
            ap.add_argument("--chapter", required=True, help="所属章 ID")
        if cmd in ("show", "edit"):
            ap.add_argument("--act", required=True)
        ap.set_defaults(func=globals()[f"cmd_act_{cmd}"])


def cmd_act_add(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    if args.chapter not in project.chapters:
        print(f"未找到章：{args.chapter}")
        return
    act_id = f"act_{uuid.uuid4().hex[:6]}"
    print_header("添加幕级卡（Act）")
    title = prompt_field("幕标题（如：落地幕/断裂幕）", required=True)
    card = ActCard(act_id=act_id, title=title, parent_chapter_id=args.chapter)
    card.act_goal = prompt_field("幕目标（这幕要完成的功能）")
    card.emotional_arc = prompt_field("幕情绪（如：兴奋→尴尬→挫败）")
    card.ending_state = prompt_field("幕结束状态")
    card.unit_count = prompt_int("包含 Unit 数（通常 2-3 个）", card.unit_count)
    project.acts[act_id] = card
    project.chapters[args.chapter].act_ids.append(act_id)
    project.chapters[args.chapter].act_count = len(project.chapters[args.chapter].act_ids)
    store.save(project)
    print(f"✓ 幕已添加：{title}（ID: {act_id}）")


def cmd_act_list(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    if not project.acts:
        print("暂无幕级卡。")
        return
    print_header(f"幕列表 — {project.meta.name}")
    for a in project.acts.values():
        units = len(a.unit_ids)
        print(f"  {a.act_id}  {a.title:<28}  Unit 数：{units}  {a.emotional_arc[:30]}")


def cmd_act_show(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    a = project.acts.get(args.act)
    if not a:
        print(f"未找到幕：{args.act}")
        return
    print_header(f"幕级卡：{a.title}")
    for attr, label in [
        ("act_id", "ID"), ("parent_chapter_id", "所属章"),
        ("act_goal", "幕目标"), ("emotional_arc", "幕情绪"),
        ("ending_state", "幕结束状态"), ("unit_count", "包含 Unit 数"),
    ]:
        print_field(label, str(getattr(a, attr) or ""))
    print_list_field("包含 Unit", a.unit_ids)


def cmd_act_edit(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    a = project.acts.get(args.act)
    if not a:
        print(f"未找到幕：{args.act}")
        return
    print_header(f"编辑幕级卡：{a.title}")
    a.title = prompt_field("幕标题", a.title, required=True)
    a.act_goal = prompt_field("幕目标", a.act_goal)
    a.emotional_arc = prompt_field("幕情绪", a.emotional_arc)
    a.ending_state = prompt_field("幕结束状态", a.ending_state)
    a.unit_count = prompt_int("包含 Unit 数", a.unit_count)
    store.save(project)
    print(f"✓ 幕已更新：{a.title}")


# ── Unit ───────────────────────────────────────────────────────

def _register_unit(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("unit", help="Unit 级卡（Layer 5）")
    usub = p.add_subparsers(dest="unit_cmd", required=True)
    for cmd, help_text in [("add", "添加 Unit"), ("list", "列出 Unit"), ("show", "查看 Unit"), ("edit", "编辑 Unit")]:
        up = usub.add_parser(cmd, help=help_text)
        up.add_argument("--project", required=True)
        if cmd == "add":
            up.add_argument("--act", required=True, help="所属幕 ID")
        if cmd in ("show", "edit"):
            up.add_argument("--unit", required=True)
        up.set_defaults(func=globals()[f"cmd_unit_{cmd}"])


def cmd_unit_add(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    if args.act not in project.acts:
        print(f"未找到幕：{args.act}")
        return
    act = project.acts[args.act]
    unit_id = f"unit_{uuid.uuid4().hex[:6]}"
    unit_number = len(act.unit_ids) + 1
    print_header(f"添加 Unit 卡（Unit {unit_number}）")
    card = UnitCard(unit_id=unit_id, unit_number=unit_number, parent_act_id=args.act)
    card.location = prompt_field("地点（场景发生地点）")
    card.pov_character_id = prompt_field("视角角色 ID（可留空，默认继承章级）") or None

    purpose_choices = [p.value for p in UnitPurpose]
    print(f"  目的类型（可多选，逗号分隔）可选：{', '.join(purpose_choices)}")
    raw_purposes = prompt_list("选择目的", [])
    valid_purposes = []
    for rp in raw_purposes:
        try:
            valid_purposes.append(UnitPurpose(rp))
        except ValueError:
            pass
    card.purpose = valid_purposes

    card.opening_state = prompt_field("开场状态（Unit 开始时的具体状态）")
    card.ending_state = prompt_field("结束状态（Unit 结束时必须达到的具体状态）")
    card.prohibitions = prompt_list("禁止事项（这个 Unit 里绝对不能写什么）")
    card.target_word_count = prompt_int("目标字数（建议 800-1500）", 1000)

    project.units[unit_id] = card
    act.unit_ids.append(unit_id)
    act.unit_count = len(act.unit_ids)
    store.save(project)
    print(f"✓ Unit 已添加：Unit {unit_number}（ID: {unit_id}）")


def cmd_unit_list(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    if not project.units:
        print("暂无 Unit 卡。")
        return
    from story_creator.utils.display import print_unit_table
    print_header(f"Unit 列表 — {project.meta.name}")
    units = list(project.units.values())
    units.sort(key=lambda u: u.unit_number)
    print_unit_table(units)


def cmd_unit_show(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    u = project.units.get(args.unit)
    if not u:
        print(f"未找到 Unit：{args.unit}")
        return
    print_header(f"Unit 卡：Unit {u.unit_number}（{u.unit_id}）")
    print_field("所属幕", u.parent_act_id)
    print_field("地点", u.location)
    print_field("视角角色", u.pov_character_id or "（继承章级）")
    print_field("目的", "、".join(p.value for p in u.purpose))
    print_field("开场状态", u.opening_state)
    print_field("结束状态", u.ending_state)
    from story_creator.utils.display import print_list_field
    print_list_field("禁止事项", u.prohibitions)
    print_field("目标字数", str(u.target_word_count))
    print_field("状态", u.status.value)
    if u.quality_score is not None:
        print_field("质量评分", str(u.quality_score))
    pre = "通过" if u.pre_checklist_passed else ("未执行" if u.pre_checklist_passed is None else "未通过")
    post = "通过" if u.post_checklist_passed else ("未执行" if u.post_checklist_passed is None else "未通过")
    print_field("撰写前检查", pre)
    print_field("撰写后检查", post)
    if u.written_content:
        words = len(u.written_content.split())
        print_field("已写字数（词）", str(words))


def cmd_unit_edit(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    u = project.units.get(args.unit)
    if not u:
        print(f"未找到 Unit：{args.unit}")
        return
    print_header(f"编辑 Unit 卡：Unit {u.unit_number}")
    u.location = prompt_field("地点", u.location)
    u.pov_character_id = prompt_field("视角角色 ID", u.pov_character_id or "") or None
    u.opening_state = prompt_field("开场状态", u.opening_state)
    u.ending_state = prompt_field("结束状态", u.ending_state)
    u.prohibitions = prompt_list("禁止事项", u.prohibitions)
    u.target_word_count = prompt_int("目标字数", u.target_word_count)
    store.save(project)
    print(f"✓ Unit 已更新：{u.unit_id}")
