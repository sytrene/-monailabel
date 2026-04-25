from __future__ import annotations

from typing import List, Optional, Type, TypeVar

E = TypeVar("E")


def prompt_field(label: str, current: str = "", required: bool = False) -> str:
    display = f" [{current}]" if current else ""
    while True:
        try:
            value = input(f"  {label}{display}: ").strip()
        except EOFError:
            return current
        if not value and current:
            return current
        if not value and required:
            print(f"  '{label}' 为必填项。")
            continue
        return value or current


def prompt_int(label: str, current: int = 0) -> int:
    while True:
        try:
            raw = input(f"  {label} [{current}]: ").strip()
        except EOFError:
            return current
        if not raw:
            return current
        try:
            return int(raw)
        except ValueError:
            print("  请输入整数。")


def prompt_list(label: str, current: Optional[List[str]] = None) -> List[str]:
    existing = "、".join(current or [])
    display = f" [{existing}]" if existing else ""
    try:
        raw = input(f"  {label}（逗号分隔）{display}: ").strip()
    except EOFError:
        return current or []
    if not raw and current:
        return current
    if not raw:
        return []
    return [x.strip() for x in raw.replace("，", ",").split(",") if x.strip()]


def prompt_enum(label: str, enum_class: Type[E], current: Optional[E] = None) -> Optional[E]:
    choices = [e.value for e in enum_class]  # type: ignore[attr-defined]
    cur_val = current.value if current is not None else ""  # type: ignore[union-attr]
    display = f" [{cur_val}]" if cur_val else ""
    print(f"  {label}（{'/'.join(choices)}）{display}: ", end="", flush=True)
    while True:
        try:
            raw = input().strip()
        except EOFError:
            return current
        if not raw and current is not None:
            return current
        if not raw:
            return None
        try:
            return enum_class(raw)  # type: ignore[call-arg]
        except ValueError:
            print(f"  无效选项，请从以下选择：{', '.join(choices)}")
            print(f"  {label}: ", end="", flush=True)


def prompt_bool(label: str) -> bool:
    while True:
        try:
            raw = input(f"  {label}（y/n）: ").strip().lower()
        except EOFError:
            return False
        if raw in ("y", "yes", "是"):
            return True
        if raw in ("n", "no", "否"):
            return False
        print("  请输入 y 或 n。")


def prompt_multiline(label: str, current: str = "") -> str:
    print(f"  {label}（输入完成后单独一行输入 END 结束）")
    if current:
        print(f"  当前内容：{current[:80]}{'...' if len(current) > 80 else ''}")
    lines = []
    try:
        while True:
            line = input()
            if line.strip() == "END":
                break
            lines.append(line)
    except EOFError:
        pass
    result = "\n".join(lines).strip()
    return result if result else current
