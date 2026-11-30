#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""scan_vlogs.py — vlogs-migration-article 目录敏感信息扫描（含 shots 引用清单）。"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATTERNS = [
    (r"172\.16\.", "公司网段"),
    (r"172\.18\.", "公司网段"),
    (r"10\.92[\.\s]", "门牌号"),
    (r"[0-9a-f]{32}", "32hex token"),
    (r"ghp_[A-Za-z0-9]{20,}", "GitHub token"),
]
SKIP_EXT = {".png", ".jpg", ".gif", ".pyc"}
SKIP_NAMES = {"scan_vlogs.py", "qa_vlogs.py"}
hits = 0
for root, dirs, files in os.walk(HERE):
    dirs[:] = [d for d in dirs if d not in (".git", "__pycache__")]
    for fn in sorted(files):
        ext = os.path.splitext(fn)[1].lower()
        if ext in SKIP_EXT or fn in SKIP_NAMES:
            continue
        path = os.path.join(root, fn)
        rel = os.path.relpath(path, HERE)
        try:
            text = open(path, encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        for i, line in enumerate(text.splitlines(), 1):
            for pat, label in PATTERNS:
                if re.search(pat, line):
                    print("HIT %-14s %s:%d [%s]" % (label, rel, i, line.strip()[:80]))
                    hits += 1
print("TOTAL HITS:", hits)
sys.exit(1 if hits else 0)
