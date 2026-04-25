from __future__ import annotations

import argparse

from story_creator.cli import cmd_bible, cmd_cards, cmd_project, cmd_qc, cmd_resources, cmd_write


def main_cli() -> None:
    parser = argparse.ArgumentParser(
        prog="story_creator",
        description="结构化故事创作卡管理系统 v1.0",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
命令组：
  project    新建/列出/查看/导出/删除项目
  bible      编辑故事圣经（设定库、类型、风格、简介）
  resource   管理人物表、世界观表、情节大纲
  card       管理五层结构卡（卷/节/章/幕/Unit）
  write      写作工作流（前检查/提交/后检查/接受/拒绝）
  qc         质量把关（评分/通读/报告）

快速开始：
  story_creator project new --name "我的故事"
  story_creator bible edit --project <id> --section braindump
  story_creator card volume add --project <id>
  story_creator card unit add --project <id> --act <act_id>
  story_creator write pre-check --project <id> --unit <unit_id>
  story_creator write submit --project <id> --unit <unit_id> --file draft.txt
  story_creator write accept --project <id> --unit <unit_id>
        """,
    )

    subparsers = parser.add_subparsers(dest="command", required=True)
    cmd_project.register(subparsers)
    cmd_bible.register(subparsers)
    cmd_resources.register(subparsers)
    cmd_cards.register(subparsers)
    cmd_write.register(subparsers)
    cmd_qc.register(subparsers)

    args = parser.parse_args()
    args.func(args)
