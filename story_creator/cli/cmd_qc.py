from __future__ import annotations

import argparse

from story_creator.models.enums import UnitStatus
from story_creator.storage.project_store import ProjectStore
from story_creator.utils.display import print_field, print_header, print_unit_table
from story_creator.utils.prompt_helpers import prompt_int


def register(subparsers: argparse._SubParsersAction) -> None:
    p = subparsers.add_parser("qc", help="质量把关")
    sub = p.add_subparsers(dest="qc_cmd", required=True)

    ps = sub.add_parser("score", help="为 Unit 设置质量评分（0-100）")
    ps.add_argument("--project", required=True)
    ps.add_argument("--unit", required=True)
    ps.add_argument("--score", type=int, required=True, help="质量分数（0-100）")
    ps.set_defaults(func=cmd_qc_score)

    pr = sub.add_parser("review", help="章节叙事通读（列出章内所有 Unit 状态）")
    pr.add_argument("--project", required=True)
    pr.add_argument("--chapter", default="", help="指定章节 ID（留空则列出全部）")
    pr.set_defaults(func=cmd_qc_review)

    pp = sub.add_parser("report", help="全项目质量报告")
    pp.add_argument("--project", required=True)
    pp.set_defaults(func=cmd_qc_report)


def cmd_qc_score(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    u = project.units.get(args.unit)
    if not u:
        print(f"未找到 Unit：{args.unit}")
        return
    score = max(0, min(100, args.score))
    u.quality_score = score
    threshold = project.execution_params.quality_threshold
    store.save(project)
    mark = "✓" if score >= threshold else "✗"
    print(f"{mark} Unit {u.unit_number}（{u.unit_id}）评分：{score}（门槛：{threshold}）")


def cmd_qc_review(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)

    if args.chapter:
        chap = project.chapters.get(args.chapter)
        if not chap:
            print(f"未找到章：{args.chapter}")
            return
        print_header(f"章节通读：{chap.title}")
        print_field("本章任务", chap.chapter_task)
        print_field("本章转折", chap.chapter_turning_point)
        print_field("结尾状态", chap.ending_state)
        print()
        units = []
        for act_id in chap.act_ids:
            act = project.acts.get(act_id)
            if act:
                print(f"  ── 幕：{act.title}（{act_id}）  情绪：{act.emotional_arc}")
                for uid in act.unit_ids:
                    u = project.units.get(uid)
                    if u:
                        units.append(u)
        if units:
            print()
            print_unit_table(units)
    else:
        print_header(f"全项目通读 — {project.meta.name}")
        units = sorted(project.units.values(), key=lambda u: u.unit_number)
        print_unit_table(units)


def cmd_qc_report(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    print_header(f"质量报告 — {project.meta.name}")

    units = list(project.units.values())
    total = len(units)
    if total == 0:
        print("  暂无 Unit。")
        return

    accepted = [u for u in units if u.status == UnitStatus.accepted]
    written = [u for u in units if u.status == UnitStatus.written]
    pending = [u for u in units if u.status == UnitStatus.pending]
    rejected = [u for u in units if u.status == UnitStatus.rejected]

    scored = [u for u in units if u.quality_score is not None]
    avg_score = sum(u.quality_score for u in scored) / len(scored) if scored else None  # type: ignore[arg-type]
    threshold = project.execution_params.quality_threshold

    pre_passed = sum(1 for u in units if u.pre_checklist_passed is True)
    post_passed = sum(1 for u in units if u.post_checklist_passed is True)

    total_words = sum(len(u.written_content) for u in units if u.written_content)

    print_field("总 Unit 数", str(total))
    print_field("已接受", f"{len(accepted)} ({100*len(accepted)//total}%)")
    print_field("已写待审", str(len(written)))
    print_field("待写", str(len(pending)))
    print_field("已拒绝", str(len(rejected)))
    print()
    print_field("累计字数（词）", str(total_words))
    print_field("已评分 Unit", str(len(scored)))
    if avg_score is not None:
        mark = "✓" if avg_score >= threshold else "✗"
        print_field("平均评分", f"{avg_score:.1f} {mark}（门槛：{threshold}）")
    print_field("撰写前检查通过", str(pre_passed))
    print_field("撰写后检查通过", str(post_passed))

    below_threshold = [u for u in scored if u.quality_score is not None and u.quality_score < threshold]
    if below_threshold:
        print()
        print(f"  ✗ 低于质量门槛的 Unit（{len(below_threshold)} 个）：")
        for u in below_threshold:
            print(f"    {u.unit_id}  Unit {u.unit_number}  评分：{u.quality_score}")

    units_no_pre = [u for u in units if u.status != UnitStatus.pending and u.pre_checklist_passed is None]
    if units_no_pre:
        print()
        print(f"  ⚠ 未执行撰写前检查的 Unit（{len(units_no_pre)} 个）：")
        for u in units_no_pre:
            print(f"    {u.unit_id}  Unit {u.unit_number}")
