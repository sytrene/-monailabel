from __future__ import annotations

import argparse
from pathlib import Path

from story_creator.models.enums import UnitStatus
from story_creator.storage.project_store import ProjectStore
from story_creator.utils.display import print_header, print_unit_table
from story_creator.utils.prompt_helpers import prompt_bool

PRE_CHECKLIST = [
    "层级卡（UnitCard）所有字段已填写完整",
    "上层卡（Act/Chapter/Section）已确认，方向无冲突",
    "已查阅相关人物表条目，人设清晰",
    "已查阅相关世界观表条目，设定无矛盾",
    "基调/风格参数已确认",
    "「禁止」字段已阅读，知道这个 Unit 不能写什么",
    "opening_state 与上一个 Unit 的 ending_state 衔接一致（或是故事起点）",
]

POST_CHECKLIST = [
    "Unit 实现了「结束状态」（ending_state）",
    "Unit 完成了至少一个「目的」字段的任务",
    "没有触犯「禁止」字段中的任何事项",
    "角色声音/行为与人物表保持一致",
    "不与世界观表产生矛盾",
    "节奏符合幕情绪曲线（emotional_arc）",
    "对话服务于情节或角色，没有解释型对话",
    "有具体细节，没有模糊占位描写",
]


def register(subparsers: argparse._SubParsersAction) -> None:
    p = subparsers.add_parser("write", help="写作工作流")
    sub = p.add_subparsers(dest="write_cmd", required=True)

    for cmd, help_text in [
        ("pre-check", "执行撰写前检查清单"),
        ("submit", "提交 Unit 正文"),
        ("post-check", "执行撰写后检查清单"),
        ("accept", "接受 Unit（并传播状态）"),
        ("reject", "拒绝 Unit（重置为待写）"),
        ("status", "查看所有 Unit 进度"),
    ]:
        wp = sub.add_parser(cmd.replace("-", "_"), help=help_text)
        wp.add_argument("--project", required=True)
        if cmd != "status":
            wp.add_argument("--unit", required=True, help="Unit ID")
        if cmd == "submit":
            wp.add_argument("--file", required=True, help="正文文件路径（.txt）")
        wp.set_defaults(func=globals()[f"cmd_write_{cmd.replace('-', '_')}"])


def _run_checklist(items: list[str]) -> bool:
    print("请逐项确认（y/n）：")
    for i, item in enumerate(items, 1):
        passed = prompt_bool(f"[{i}/{len(items)}] {item}")
        if not passed:
            print(f"  ✗ 第 {i} 项未通过，请先完成后再继续。")
            return False
    print("  ✓ 全部通过！")
    return True


def cmd_write_pre_check(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    u = project.units.get(args.unit)
    if not u:
        print(f"未找到 Unit：{args.unit}")
        return
    print_header(f"撰写前检查 — Unit {u.unit_number}（{u.unit_id}）")
    print(f"  地点：{u.location or '（未填写）'}")
    print(f"  结束状态：{u.ending_state or '（未填写）'}")
    print(f"  禁止：{'; '.join(u.prohibitions) or '（无）'}")
    print()
    result = _run_checklist(PRE_CHECKLIST)
    u.pre_checklist_passed = result
    store.save(project)
    if result:
        print("✓ 撰写前检查已记录。现在可以开始写作，完成后用 write submit 提交。")
    else:
        print("✗ 检查未全部通过，请完成后重新执行 write pre-check。")


def cmd_write_submit(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    u = project.units.get(args.unit)
    if not u:
        print(f"未找到 Unit：{args.unit}")
        return
    file_path = Path(args.file)
    if not file_path.exists():
        print(f"文件不存在：{args.file}")
        return
    content = file_path.read_text(encoding="utf-8").strip()
    if not content:
        print("文件内容为空。")
        return
    u.written_content = content
    u.status = UnitStatus.written
    char_count = len(content)
    store.save(project)
    print(f"✓ 正文已提交，字数：{char_count}（目标：{u.target_word_count}）")
    print("  接下来请执行 write post-check 进行撰写后检查。")


def cmd_write_post_check(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    u = project.units.get(args.unit)
    if not u:
        print(f"未找到 Unit：{args.unit}")
        return
    if not u.written_content:
        print("该 Unit 尚未提交正文，请先执行 write submit。")
        return
    print_header(f"撰写后检查 — Unit {u.unit_number}（{u.unit_id}）")
    result = _run_checklist(POST_CHECKLIST)
    u.post_checklist_passed = result
    store.save(project)
    if result:
        print("✓ 撰写后检查已记录。可执行 write accept 或 write reject。")
    else:
        print("✗ 部分检查项未通过，请修改正文后重新提交。")


def cmd_write_accept(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    u = project.units.get(args.unit)
    if not u:
        print(f"未找到 Unit：{args.unit}")
        return
    if not u.written_content:
        print("该 Unit 尚未提交正文。")
        return
    u.status = UnitStatus.accepted

    act = project.acts.get(u.parent_act_id)
    if act:
        idx = act.unit_ids.index(u.unit_id) if u.unit_id in act.unit_ids else -1
        if idx >= 0 and idx + 1 < len(act.unit_ids):
            next_uid = act.unit_ids[idx + 1]
            next_unit = project.units.get(next_uid)
            if next_unit and not next_unit.opening_state and u.ending_state:
                next_unit.opening_state = u.ending_state
                print(f"  → 已将结束状态传播至下一个 Unit（{next_uid}）的开场状态。")

    store.save(project)
    print(f"✓ Unit {u.unit_number}（{u.unit_id}）已接受。")


def cmd_write_reject(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    u = project.units.get(args.unit)
    if not u:
        print(f"未找到 Unit：{args.unit}")
        return
    confirmed = prompt_bool(f"确认拒绝 Unit {u.unit_number}（将清除正文并重置为 pending）？")
    if confirmed:
        u.written_content = ""
        u.status = UnitStatus.pending
        u.post_checklist_passed = None
        store.save(project)
        print(f"✓ Unit {u.unit_number} 已重置为待写状态。")
    else:
        print("已取消。")


def cmd_write_status(args: argparse.Namespace) -> None:
    store = ProjectStore()
    project = store.load(args.project)
    if not project.units:
        print("暂无 Unit。")
        return
    print_header(f"Unit 进度 — {project.meta.name}")
    units = sorted(project.units.values(), key=lambda u: u.unit_number)
    print_unit_table(units)
    total = len(units)
    accepted = sum(1 for u in units if u.status == UnitStatus.accepted)
    written = sum(1 for u in units if u.status == UnitStatus.written)
    pending = sum(1 for u in units if u.status == UnitStatus.pending)
    rejected = sum(1 for u in units if u.status == UnitStatus.rejected)
    total_chars = sum(len(u.written_content) for u in units if u.written_content)
    print(f"\n  总计：{total}  已接受：{accepted}  已写待审：{written}  待写：{pending}  已拒绝：{rejected}")
    print(f"  累计正文字数：{total_chars}")
