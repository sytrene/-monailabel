from __future__ import annotations

import argparse
import uuid
from pathlib import Path

from story_creator.models.project import ProjectMeta, StoryProject
from story_creator.storage.project_store import ProjectStore
from story_creator.utils.display import print_field, print_header, print_project_summary
from story_creator.utils.prompt_helpers import prompt_bool, prompt_field


def register(subparsers: argparse._SubParsersAction) -> None:
    p = subparsers.add_parser("project", help="项目管理")
    sub = p.add_subparsers(dest="project_cmd", required=True)

    # new
    pn = sub.add_parser("new", help="新建项目")
    pn.add_argument("--name", required=True, help="项目名称")
    pn.add_argument("--description", default="", help="项目描述")
    pn.set_defaults(func=cmd_new)

    # list
    pl = sub.add_parser("list", help="列出所有项目")
    pl.set_defaults(func=cmd_list)

    # info
    pi = sub.add_parser("info", help="项目详情")
    pi.add_argument("--project", required=True, help="项目 ID")
    pi.set_defaults(func=cmd_info)

    # export
    pe = sub.add_parser("export", help="导出项目")
    pe.add_argument("--project", required=True, help="项目 ID")
    pe.add_argument("--output", default="", help="导出目录（默认：~/.story_creator/exports/<id>）")
    pe.set_defaults(func=cmd_export)

    # delete
    pd = sub.add_parser("delete", help="删除项目")
    pd.add_argument("--project", required=True, help="项目 ID")
    pd.set_defaults(func=cmd_delete)


def cmd_new(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project_id = uuid.uuid4().hex[:8]
    meta = ProjectMeta(project_id=project_id, name=args.name, description=args.description)
    project = StoryProject(meta=meta)
    store.save(project)
    print(f"✓ 项目已创建：{args.name}（ID: {project_id}）")


def cmd_list(args: argparse.Namespace) -> None:
    store = ProjectStore()
    projects = store.list_projects()
    if not projects:
        print("尚无项目。使用 'story_creator project new --name <名称>' 创建。")
        return
    print_header("所有项目")
    for m in projects:
        updated = m.updated_at[:10]
        print(f"  {m.project_id}  {m.name:<30}  更新：{updated}  {m.description[:30]}")


def cmd_info(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    print_project_summary(project)


def cmd_export(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    pid = project.meta.project_id

    if args.output:
        export_dir = Path(args.output)
    else:
        export_dir = Path.home() / ".story_creator" / "exports" / pid
    export_dir.mkdir(parents=True, exist_ok=True)

    # raw JSON
    (export_dir / "project.json").write_text(project.model_dump_json(indent=2), encoding="utf-8")

    # story_bible.md
    _export_bible(project, export_dir)

    # characters.md
    _export_characters(project, export_dir)

    # world.md
    _export_world(project, export_dir)

    # cards/
    cards_dir = export_dir / "cards"
    cards_dir.mkdir(exist_ok=True)
    _export_volumes(project, cards_dir)
    _export_sections(project, cards_dir)
    _export_chapters(project, cards_dir)
    _export_acts(project, cards_dir)
    _export_units(project, cards_dir)

    # content/
    content_dir = export_dir / "content"
    content_dir.mkdir(exist_ok=True)
    for uid, unit in project.units.items():
        if unit.written_content and unit.status.value == "accepted":
            (content_dir / f"{uid}.txt").write_text(unit.written_content, encoding="utf-8")

    print(f"✓ 已导出到：{export_dir}")


def _export_bible(project: StoryProject, export_dir: Path) -> None:
    b = project.story_bible
    lines = [f"# 故事圣经 — {project.meta.name}\n"]
    lines.append("## A. 设定库（Braindump）\n")
    for field, label in [
        ("worldview", "宇宙与世界观"),
        ("magic_system", "魔法/力量系统"),
        ("history", "历史与事件"),
        ("factions", "组织与派系"),
        ("characters_overview", "人物背景"),
        ("plot_points", "情节要点"),
        ("unresolved_questions", "未解决的问题"),
    ]:
        lines.append(f"### {label}\n{getattr(b.braindump, field) or '（未填写）'}\n")
    lines.append("## B. 类型定义\n")
    g = b.genre_definition
    lines.append(f"- 主要类型：{g.main_genre.value if g.main_genre else '未设置'}\n")
    lines.append(f"- 次要类型：{g.sub_genre or '未设置'}\n")
    lines.append(f"- 基调：{g.tone or '未设置'}\n")
    lines.append(f"- 参考作品：{', '.join(g.reference_works) or '未设置'}\n")
    lines.append("## C. 风格指南\n")
    s = b.style_guide
    lines.append(f"- 语言与基调：{s.language_tone or '未设置'}\n")
    lines.append(f"- 节奏：{s.rhythm or '未设置'}\n")
    lines.append(f"- 叙事手法：{s.narrative_technique or '未设置'}\n")
    lines.append(f"- 对话：{s.dialogue_style or '未设置'}\n")
    lines.append(f"- 禁止事项：{'; '.join(s.prohibitions) or '未设置'}\n")
    lines.append("## D. 故事简介\n")
    lines.append(b.synopsis or "（未填写）")
    lines.append("\n")
    (export_dir / "story_bible.md").write_text("\n".join(lines), encoding="utf-8")


def _export_characters(project: StoryProject, export_dir: Path) -> None:
    lines = [f"# 人物表 — {project.meta.name}\n"]
    for c in project.characters.values():
        lines.append(f"## {c.name}（{c.character_id}）\n")
        for attr, label in [
            ("role", "角色"), ("pronouns", "代词"), ("faction", "所属"),
            ("personality", "性格"), ("background", "背景"), ("appearance", "外观"),
            ("dialogue_style", "对话风格"), ("notes", "备注"),
        ]:
            lines.append(f"- {label}：{getattr(c, attr) or '未填写'}\n")
    (export_dir / "characters.md").write_text("\n".join(lines), encoding="utf-8")


def _export_world(project: StoryProject, export_dir: Path) -> None:
    lines = [f"# 世界观表 — {project.meta.name}\n"]
    for w in project.world_entries.values():
        lines.append(f"## {w.name}（{w.world_id}）\n")
        lines.append(f"- 类型：{w.entry_type or '未填写'}\n")
        lines.append(f"- 其他名字：{', '.join(w.other_names) or '未填写'}\n")
        lines.append(f"- 描写：{w.description or '未填写'}\n")
        lines.append(f"- 备注：{w.notes or '未填写'}\n")
    (export_dir / "world.md").write_text("\n".join(lines), encoding="utf-8")


def _export_volumes(project: StoryProject, cards_dir: Path) -> None:
    lines = [f"# 卷级卡（Volume）\n"]
    for v in project.volumes.values():
        lines.append(f"## {v.title}（{v.volume_id}）\n")
        for attr, label in [
            ("goal", "卷目标"), ("theme", "主题"), ("tone", "基调"),
            ("pov", "视角"), ("start_state", "起始状态"), ("end_state", "结束状态"),
        ]:
            lines.append(f"- {label}：{getattr(v, attr) or '未填写'}\n")
        lines.append(f"- 预计章数：{v.estimated_chapters}\n")
    (cards_dir / "volumes.md").write_text("\n".join(lines), encoding="utf-8")


def _export_sections(project: StoryProject, cards_dir: Path) -> None:
    lines = [f"# 节级卡（Section）\n"]
    for s in project.sections.values():
        lines.append(f"## {s.title}（{s.section_id}）\n")
        for attr, label in [
            ("parent_volume_id", "所属卷"), ("section_type", "节类型"),
            ("core_question", "核心问题"), ("pov", "视角"),
            ("start_state", "起始状态"), ("end_state", "结束状态"),
            ("emotional_arc", "情绪曲线"),
        ]:
            lines.append(f"- {label}：{getattr(s, attr) or '未填写'}\n")
    (cards_dir / "sections.md").write_text("\n".join(lines), encoding="utf-8")


def _export_chapters(project: StoryProject, cards_dir: Path) -> None:
    lines = [f"# 章级卡（Chapter）\n"]
    for c in project.chapters.values():
        lines.append(f"## {c.title}（{c.chapter_id}）\n")
        for attr, label in [
            ("parent_section_id", "所属节"), ("pov", "视角"),
            ("chapter_task", "本章任务"), ("chapter_turning_point", "本章转折"),
            ("ending_state", "结尾状态"),
        ]:
            lines.append(f"- {label}：{getattr(c, attr) or '未填写'}\n")
        lines.append(f"- 目标字数：{c.target_word_count}\n")
    (cards_dir / "chapters.md").write_text("\n".join(lines), encoding="utf-8")


def _export_acts(project: StoryProject, cards_dir: Path) -> None:
    lines = [f"# 幕级卡（Act）\n"]
    for a in project.acts.values():
        lines.append(f"## {a.title}（{a.act_id}）\n")
        for attr, label in [
            ("parent_chapter_id", "所属章"), ("act_goal", "幕目标"),
            ("emotional_arc", "幕情绪"), ("ending_state", "幕结束状态"),
        ]:
            lines.append(f"- {label}：{getattr(a, attr) or '未填写'}\n")
        lines.append(f"- 包含 Unit 数：{a.unit_count}\n")
    (cards_dir / "acts.md").write_text("\n".join(lines), encoding="utf-8")


def _export_units(project: StoryProject, cards_dir: Path) -> None:
    lines = [f"# Unit 级卡\n"]
    for u in project.units.values():
        lines.append(f"## Unit {u.unit_number}（{u.unit_id}）\n")
        lines.append(f"- 所属幕：{u.parent_act_id}\n")
        lines.append(f"- 地点：{u.location or '未填写'}\n")
        lines.append(f"- 状态：{u.status.value}\n")
        lines.append(f"- 目的：{', '.join(p.value for p in u.purpose) or '未填写'}\n")
        lines.append(f"- 开场状态：{u.opening_state or '未填写'}\n")
        lines.append(f"- 结束状态：{u.ending_state or '未填写'}\n")
        lines.append(f"- 禁止：{'; '.join(u.prohibitions) or '未填写'}\n")
        lines.append(f"- 目标字数：{u.target_word_count}\n")
        if u.quality_score is not None:
            lines.append(f"- 质量评分：{u.quality_score}\n")
    (cards_dir / "units.md").write_text("\n".join(lines), encoding="utf-8")


def cmd_delete(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    confirmed = prompt_bool(f"确认删除项目「{project.meta.name}」（{args.project}）？此操作不可恢复")
    if confirmed:
        store.delete(args.project)
        print(f"✓ 项目已删除：{args.project}")
    else:
        print("已取消。")
