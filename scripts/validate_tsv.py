#!/usr/bin/env python3
"""Validate one 34/35-column talent TSV row and protected fields."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


FIELDS_34 = [
    "姓名-中文", "姓名-英文", "性别", "电子邮箱", "出生日期", "国籍/籍贯",
    "本科时间", "本科院校", "本科专业", "硕士院校（含时间）", "硕士专业",
    "博士院校（含时间）", "博士专业", "现工作单位开始时间", "现工作单位",
    "所在院系", "所在国家", "现任职务", "过往工作单位与职务", "所获奖项",
    "研究领域/突出贡献", "年龄层次", "职称", "人才来源分类", "人才来源",
    "年份", "子奖项", "学科领域/QS学科分类", "人才主页链接", "优先级",
    "优先领域名称", "采集人", "采集完成时间", "备注",
]
PROTECTED = ["姓名-英文", "现工作单位", "人才来源分类", "人才来源", "年份", "子奖项", "学科领域/QS学科分类"]
BAD_PLACEHOLDERS = {"未知", "暂无", "未查到", "N/A", "NA", "null", "None", "0000-00-00", "1905"}


def read(path: str | None) -> str:
    return Path(path).read_text(encoding="utf-8-sig") if path else sys.stdin.read()


def parse(text: str, columns: int, label: str) -> list[str]:
    rows = [line.rstrip("\r") for line in text.splitlines() if "\t" in line]
    if len(rows) != 1:
        raise ValueError(f"{label}: expected exactly one TSV row, got {len(rows)}")
    fields = rows[0].split("\t")
    if len(fields) != columns:
        raise ValueError(f"{label}: expected {columns} columns, got {len(fields)}")
    return fields


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file", nargs="?")
    p.add_argument("--baseline")
    p.add_argument("--columns", type=int, choices=(34, 35), default=34)
    p.add_argument("--allow-institution-change", action="store_true")
    args = p.parse_args()

    try:
        values = parse(read(args.file), args.columns, "output")
        baseline = parse(read(args.baseline), args.columns, "baseline") if args.baseline else None
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    names = FIELDS_34.copy()
    if args.columns == 35:
        names.insert(6, "高中学校")
    errors: list[str] = []
    warnings: list[str] = []

    for name, value in zip(names, values):
        if value.strip() in BAD_PLACEHOLDERS:
            errors.append(f"{name}: use an empty cell instead of placeholder {value!r}")
    homepage = values[names.index("人才主页链接")].strip()
    if homepage and not re.match(r"^https?://", homepage, re.I):
        errors.append("人才主页链接: must start with http:// or https://")

    if baseline is not None:
        protected = [x for x in PROTECTED if not (args.allow_institution_change and x == "现工作单位")]
        for name in protected:
            i = names.index(name)
            if values[i] != baseline[i]:
                errors.append(f"protected field changed: {name}: {baseline[i]!r} -> {values[i]!r}")
        if args.allow_institution_change:
            old = baseline[names.index("现工作单位")]
            new = values[names.index("现工作单位")]
            if old != new:
                note = values[names.index("备注")]
                start = values[names.index("现工作单位开始时间")]
                if old and old not in note:
                    errors.append("institution changed but 备注 does not mention the original institution")
                if not start:
                    warnings.append("institution changed but current-institution start time is empty")
    else:
        warnings.append("no baseline supplied; protected fields were not compared")

    if errors:
        print("ERROR:", file=sys.stderr)
        for item in errors:
            print(f"- {item}", file=sys.stderr)
        return 3
    print(f"OK: {len(values)} columns")
    for item in warnings:
        print(f"WARNING: {item}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
