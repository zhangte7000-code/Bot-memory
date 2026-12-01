#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Engine for the self-contained Obsidian budget patch script (stdlib only)."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import time
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

LINK_RE = re.compile(r"!??\[\[[^\]]+\]\]")
# also catch wikilinks; the regex above is wrong for optional !. Use two.
WIKI_RE = re.compile(r"!\[\[[^\]]+\]\]|\[\[[^\]]+\]\]")

POLICY = (
    "2026-11-17部分对账，非全量。"
    "口径：未确认收货、已发货、在途均按正常预算与已付计入；"
    "仅退款成功冲减；退款中不视为已退。后续退货由用户另行说明。"
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_text(text: str) -> str:
    return sha256_bytes(text.encode("utf-8"))


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write_text_atomic(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".patchtmp")
    try:
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        if tmp.exists():
            try:
                tmp.unlink()
            except OSError:
                pass


def stat_sig(path: Path) -> dict:
    st = path.stat()
    data = path.read_bytes()
    return {
        "path": str(path),
        "size": st.st_size,
        "mtime_ns": getattr(st, "st_mtime_ns", int(st.st_mtime * 1e9)),
        "sha256": sha256_bytes(data),
    }


def extract_links(text: str) -> list:
    return WIKI_RE.findall(text)


def simulate(text: str, replacements: list) -> tuple[str, list]:
    errors = []
    out = text
    for i, rep in enumerate(replacements):
        rid = rep.get("id") or f"r{i}"
        old = rep["old"]
        new = rep["new"]
        if old == "":
            errors.append(f"{rid}: empty old string")
            continue
        n = out.count(old)
        if n != 1:
            errors.append(f"{rid}: expected unique anchor, found {n}")
            continue
        out = out.replace(old, new, 1)
    return out, errors


def already_applied(text: str, replacements: list) -> bool:
    if not replacements:
        return False
    # Consider applied only if every new string is present and every old string is absent
    # (unless old is a substring of new and was fully replaced).
    for rep in replacements:
        if rep["old"] in text and text.count(rep["old"]) >= 1:
            # if old is still there, not fully applied (unless old is contained in new and
            # appears only as part of new — handled below)
            if rep["old"] not in rep["new"] and text.count(rep["old"]) > 0:
                return False
            if rep["old"] in rep["new"]:
                # cannot distinguish by old; require new
                if rep["new"] not in text:
                    return False
            else:
                return False
        if rep["new"] not in text:
            return False
    return True


def parse_top_budget_table(text: str) -> tuple[Decimal, Decimal, Decimal] | None:
    """Parse the first 预算 3-column numeric table after '### 💰预算' or '## 📊 总览' total later."""
    # Find a header row with 预算 and 已付 and 未付, then the first data row of 3 numbers,
    # or the 合计 row. For category notes, the compact table is 3 numbers.
    m = re.search(
        r"### [^\n]*预算[^\n]*\n+\|([^\n]+)\|\n\|[^\n]+\|\n\|[ \t]*([0-9,]+(?:\.[0-9]+)?)[ \t]*\|[ \t]*([0-9,]+(?:\.[0-9]+)?)[ \t]*\|[ \t]*([0-9,]+(?:\.[0-9]+)?)[ \t]*\|",
        text,
    )
    if not m:
        return None

    def num(s: str) -> Decimal:
        return Decimal(s.replace(",", ""))

    return num(m.group(2)), num(m.group(3)), num(m.group(4))


def parse_master_total(text: str) -> tuple[Decimal, Decimal, Decimal] | None:
    m = re.search(
        r"\|[ \t]*—[ \t]*\|[ \t]*\*\*合计\*\*[^\n]*\|[ \t]*\*\*([0-9,]+(?:\.[0-9]+)?)\*\*[ \t]*\|[ \t]*\*\*([0-9,]+(?:\.[0-9]+)?)\*\*[ \t]*\|[ \t]*\*\*([0-9,]+(?:\.[0-9]+)?)\*\*",
        text,
    )
    if not m:
        return None

    def num(s: str) -> Decimal:
        return Decimal(s.replace(",", ""))

    return num(m.group(1)), num(m.group(2)), num(m.group(3))


def money_eq(a: Decimal, b: Decimal) -> bool:
    return a.quantize(Decimal("0.01")) == b.quantize(Decimal("0.01"))
