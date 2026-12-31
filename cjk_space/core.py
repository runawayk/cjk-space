"""cjk-space 的核心逻辑：在 CJK 字符与拉丁字母/数字之间补一个空格。

设计原则是「只加不改」：

* 只在中文（含日文假名）与 ASCII 字母、数字相邻时补空格；
* 不动标点，不删已有空格，不改变其它字符；
* 行内代码、围栏代码块、URL、HTML 标签和注释整体跳过。
"""

from __future__ import annotations

import re

CJK = (
    r"\u2e80-\u2eff"  # CJK 部首补充
    r"\u3040-\u30ff"  # 平假名、片假名
    r"\u3400-\u4dbf"  # 扩展 A
    r"\u4e00-\u9fff"  # 基本汉字
    r"\uf900-\ufaff"  # 兼容汉字
)
LATIN = r"A-Za-z0-9"

_CJK_LATIN = re.compile(f"([{CJK}])([{LATIN}])")
_LATIN_CJK = re.compile(f"([{LATIN}])([{CJK}])")

# 需要整体跳过、原样保留的片段，按顺序保护。
_PROTECTED = (
    re.compile(r"<!--.*?-->"),  # HTML 注释
    re.compile(r"(?<!`)(`+)(?!`)([^\n]+?)(?<!`)\1(?!`)"),  # 行内代码
    re.compile(r"</?[A-Za-z!][^>\n]*>"),  # HTML 标签
    re.compile(
        r"(?:https?|ftp)://[^\s<>\"')\]]+|www\.[^\s<>\"')\]]+"
    ),  # URL
)

_FENCE = re.compile(r"(`{3,}|~{3,})")

_PLACEHOLDER_BASE = 0xE000
_MARK_RE = re.compile("\x00([\ue000-\uf8ff])")


def _format_inline(line: str) -> str:
    """处理一行普通文本（不含围栏代码）。"""
    store: list[str] = []

    def protect(match: re.Match) -> str:
        index = len(store)
        if _PLACEHOLDER_BASE + index > 0xF8FF:
            raise ValueError("一行里的受保护片段太多，无法处理")
        store.append(match.group(0))
        return "\x00" + chr(_PLACEHOLDER_BASE + index)

    for pattern in _PROTECTED:
        line = pattern.sub(protect, line)

    line = _CJK_LATIN.sub(r"\1 \2", line)
    line = _LATIN_CJK.sub(r"\1 \2", line)

    def restore(match: re.Match) -> str:
        return store[ord(match.group(1)) - _PLACEHOLDER_BASE]

    return _MARK_RE.sub(restore, line)


def format_text(text: str) -> str:
    """返回排版后的文本；除 CJK 与拉丁字母/数字之间的空格外，内容不变。"""
    lines = text.splitlines(keepends=True)
    out: list[str] = []
    in_fence = False
    fence_char = ""
    fence_len = 0

    for line in lines:
        stripped = line.lstrip()
        match = _FENCE.match(stripped)

        if in_fence:
            out.append(line)
            # 闭合围栏：整行只有围栏符号，且符号数量不少于开头。
            closing = stripped.strip()
            if (
                match
                and closing
                and set(closing) == {fence_char}
                and len(closing) >= fence_len
            ):
                in_fence = False
            continue

        if match:
            in_fence = True
            fence_char = match.group(1)[0]
            fence_len = len(match.group(1))
            out.append(line)
            continue

        out.append(_format_inline(line))

    return "".join(out)
