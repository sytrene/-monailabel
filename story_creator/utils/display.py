from __future__ import annotations

from typing import List

from story_creator.models.cards import UnitCard
from story_creator.models.project import StoryProject

_WIDTH = 62


def _sep(char: str = "=") -> str:
    return char * _WIDTH


def print_header(title: str) -> None:
    print(_sep())
    print(f"  {title}")
    print(_sep())


def print_field(label: str, value: str, indent: int = 2) -> None:
    prefix = " " * indent
    label_part = f"{label}：".ljust(18)
    if not value:
        value = "（未填写）"
    for i, line in enumerate(value.splitlines()):
        if i == 0:
            print(f"{prefix}{label_part}{line}")
        else:
            print(f"{prefix}{'':18}{line}")


def print_list_field(label: str, items: List[str], indent: int = 2) -> None:
    prefix = " " * indent
    label_part = f"{label}：".ljust(18)
    if not items:
        print(f"{prefix}{label_part}（未填写）")
        return
    for i, item in enumerate(items):
        if i == 0:
            print(f"{prefix}{label_part}{item}")
        else:
            print(f"{prefix}{'':18}{item}")


def print_unit_table(units: List[UnitCard]) -> None:
    header = f"{'Unit ID':<14} {'#':>4}  {'状态':<10} {'字数':>6}  {'评分':>5}  {'前检':>4}  {'后检':>5}"
    print(header)
    print("-" * len(header))
    for u in units:
        words = len(u.written_content) if u.written_content else 0
        score = str(u.quality_score) if u.quality_score is not None else "-"
        pre = "OK" if u.pre_checklist_passed is True else ("--" if u.pre_checklist_passed is None else "NO")
        post = "OK" if u.post_checklist_passed is True else ("--" if u.post_checklist_passed is None else "NO")
        print(f"{u.unit_id:<14} {u.unit_number:>4}  {u.status.value:<10} {words:>6}  {score:>5}  {pre:>4}  {post:>5}")


def print_project_summary(project: StoryProject) -> None:
    print_header(f"项目：{project.meta.name}")
    print_field("项目 ID", project.meta.project_id)
    print_field("描述", project.meta.description)
    print_field("创建时间", project.meta.created_at[:19].replace("T", " "))
    print_field("更新时间", project.meta.updated_at[:19].replace("T", " "))
    print()
    print_field("卷数量", str(len(project.volumes)))
    print_field("节数量", str(len(project.sections)))
    print_field("章数量", str(len(project.chapters)))
    print_field("幕数量", str(len(project.acts)))
    print_field("Unit 数量", str(len(project.units)))
    print_field("人物数量", str(len(project.characters)))
    print_field("世界观条目", str(len(project.world_entries)))
    accepted = sum(1 for u in project.units.values() if u.status.value == "accepted")
    total_words = sum(len(u.written_content) for u in project.units.values() if u.written_content)
    print_field("已接受 Unit", str(accepted))
    print_field("累计字数", str(total_words)+"字")
    print(_sep("-"))
