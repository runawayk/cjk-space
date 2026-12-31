"""cjk-space 命令行界面。"""

from __future__ import annotations

import argparse
import difflib
import sys
from pathlib import Path
from typing import Iterator, Sequence

from .core import format_text

__version__ = "0.1.0"

# 递归目录时，只处理这些后缀的文本文件。
DEFAULT_SUFFIXES = {".md", ".markdown", ".txt"}


def iter_files(paths: Sequence[str]) -> Iterator[Path]:
    for raw in paths:
        path = Path(raw)
        if path.is_dir():
            for item in sorted(path.rglob("*")):
                if not item.is_file():
                    continue
                relative = item.relative_to(path)
                if any(part.startswith(".") for part in relative.parts):
                    continue
                if item.suffix.lower() not in DEFAULT_SUFFIXES:
                    continue
                yield item
        elif path.is_file():
            yield path
        else:
            print(f"找不到路径: {raw}", file=sys.stderr)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cjk-space",
        description="给中文与英文/数字之间补上空格。",
    )
    parser.add_argument("paths", nargs="*", help="文件或目录；缺省时从标准输入读取")
    parser.add_argument(
        "-i", "--in-place", action="store_true", help="原地修改文件"
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="只检查不修改；有文件需要处理时返回退出码 1",
    )
    parser.add_argument(
        "--diff", action="store_true", help="显示统一的 diff"
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.in_place and args.check:
        parser.error("--in-place 与 --check 不能同时使用")

    # 标准输入模式
    if not args.paths:
        original = sys.stdin.read()
        formatted = format_text(original)
        if args.check:
            return 0 if original == formatted else 1
        sys.stdout.write(formatted)
        return 0

    files = list(iter_files(args.paths))
    if (
        len(files) > 1
        and not args.in_place
        and not args.check
        and not args.diff
    ):
        parser.error("多个文件时请指定 -i、--check 或 --diff")

    changed = 0
    for path in files:
        try:
            with path.open("r", encoding="utf-8", newline="") as handle:
                original = handle.read()
        except (UnicodeDecodeError, OSError):
            print(f"跳过无法读取的文件: {path}", file=sys.stderr)
            continue

        formatted = format_text(original)
        if formatted == original:
            continue

        changed += 1
        if args.diff:
            diff = difflib.unified_diff(
                original.splitlines(keepends=True),
                formatted.splitlines(keepends=True),
                fromfile=str(path),
                tofile=str(path),
            )
            sys.stdout.writelines(diff)
        if args.in_place:
            with path.open("w", encoding="utf-8", newline="") as handle:
                handle.write(formatted)
        elif args.check:
            print(f"需要处理: {path}")
        elif not args.diff:
            sys.stdout.write(formatted)

    return 1 if (args.check and changed) else 0


if __name__ == "__main__":
    raise SystemExit(main())
