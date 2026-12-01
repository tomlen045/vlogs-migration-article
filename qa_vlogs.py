#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""qa_vlogs.py — 文章自检四件套：标签配对/微信存活规则/敏感信息/事实核对。"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TARGET = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "vlogs_migration.html")

html = open(TARGET, encoding="utf-8").read()
issues = []

# 1) 标签配对
stack = []
VOID = {"img", "br", "hr", "meta", "link", "input"}
for m in re.finditer(r"<(/?)([a-zA-Z0-9]+)[^>]*?(/?)>", html):
    close, tag, selfclose = m.group(1), m.group(2).lower(), m.group(3)
    if tag in VOID or selfclose:
        continue
    if not close:
        stack.append((tag, m.start()))
    else:
        if not stack:
            issues.append("L%d 多余闭合 </%s>" % (html[:m.start()].count("\n") + 1, tag))
        elif stack[-1][0] != tag:
            issues.append("L%d 标签交叉: 期待 </%s> 实得 </%s>"
                          % (html[:m.start()].count("\n") + 1, stack[-1][0], tag))
            while stack and stack[-1][0] != tag:
                stack.pop()
            if stack:
                stack.pop()
        else:
            stack.pop()
for tag, pos in stack:
    issues.append("未闭合 <%s> @%d" % (tag, pos))

# 2) 双分号
for m in re.finditer(r";;", html):
    issues.append("双分号 @%d" % m.start())

# 3) section/img 宽度 87%
for m in re.finditer(r"<(section|img)[^>]*style=\"([^\"]*)\"", html):
    style = m.group(2)
    if "width:" in style and "87%" not in style:
        issues.append("宽度非87%%: %s @%d" % (style[:60], m.start()))
n_sec = len(re.findall(r"<section", html))

# 4) 显式对齐
for m in re.finditer(r"<section[^>]*>", html):
    if "text-align" not in m.group(0):
        issues.append("section 缺显式 text-align @%d" % m.start())
n_p = 0
for m in re.finditer(r"<p[^>]*>", html):
    if "text-align" not in m.group(0):
        n_p += 1
        issues.append("p 缺显式 text-align @%d" % m.start())

# 5) 敏感信息（公司网段/门牌/token）
SENS = [r"172\.16\.", r"172\.18\.", r"10\.92[\.\s]",
        r"ghp_[A-Za-z0-9]{20,}", r"[0-9a-f]{32}"]
for m in re.finditer("|".join("(%s)" % p for p in SENS), html):
    ctx = html[max(0, m.start() - 140):m.start()]
    if "jsdelivr.net/gh/" in ctx and re.fullmatch(r"[0-9a-f]{32,40}", m.group(0)):
        continue  # CDN SHA 锚定 URL 内的 commit SHA，不是 token
    issues.append("敏感命中: %s @%d" % (m.group(0)[:24], m.start()))

# 6) 图片 src 核对：全部应命中本地文件
imgs = re.findall(r'src="([^"]+)"', html)
missing = []
for src in imgs:
    if src.startswith("http"):
        fn = src.rsplit("/", 1)[-1]
        if not os.path.exists(os.path.join(HERE, "shots", fn)):
            missing.append(fn)
    else:
        if not os.path.exists(os.path.join(HERE, src)):
            missing.append(src)
for fn in missing:
    issues.append("图片文件缺失: %s" % fn)

# 7) CDN 锚定检查（匹配完整域名，避免子串误报）
anchors = re.findall(r"https://[^\"']+jsdelivr\.net/gh/[^\"']+", html)
for a in anchors:
    if "@44a3ad28f1fe12041050cd8575fb8372550a49db" not in a:
        issues.append("CDN 锚非 @44a3ad2: %s" % a)
    if not a.startswith("https://gcore.jsdelivr.net"):
        issues.append("CDN 域非 gcore: %s" % a)

print("sections=%d p=%d imgs=%d cdn_urls=%d" % (n_sec, n_p, len(imgs), len(anchors)))
if issues:
    print("TOTAL ISSUES:", len(issues))
    for i in issues[:40]:
        print(" -", i)
    sys.exit(1)
print("TOTAL ISSUES: 0")
