#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""make_cover_vlogs.py — Splunk→VictoriaLogs 迁移文封面 900x383（定版深色系）。"""
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 900, 383
BG = (11, 14, 26)
GOLD = (240, 180, 65)
WHITE = (240, 244, 248)
RED = (248, 81, 73)
GREEN = (63, 185, 80)
GREY = (139, 148, 158)

CJK = "/System/Library/Fonts/STHeiti Medium.ttc"


def cf(sz):
    return ImageFont.truetype(CJK, sz)


img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

for x in range(0, W, 60):
    d.line((x, 0, x, H), fill=(20, 24, 38))
for y in range(0, H, 60):
    d.line((0, y, W, y), fill=(20, 24, 38))

d.rectangle((0, 0, 10, H), fill=GOLD)

d.text((36, 34), "平替迁移 · 日志篇", font=cf(17), fill=GOLD)

d.text((36, 76), "一年 259 万的日志费，", font=cf(42), fill=WHITE)
d.text((36, 136), "Splunk 用户正在搬家", font=cf(42), fill=WHITE)

d.text((36, 210), "成本账 + 搬家三板斧 + 回滚预案 · 命令全部实测", font=cf(19), fill=GREY)

# 右侧数据区
d.rectangle((620, 240, 864, 348), fill=(17, 21, 34), outline=(42, 48, 66))
d.text((636, 250), "200GB/天 ingest 牌价", font=cf(14), fill=GOLD)
d.text((636, 276), "Splunk $36万/年", font=cf(26), fill=RED)
d.text((636, 318), "VictoriaLogs $0 授权费", font=cf(15), fill=GREEN)

d.rectangle((36, 330, 470, 360), fill=(5, 6, 12))
d.text((46, 335), "ES 格式直灌 · Apache-2.0 · v1.55.0 实测", font=cf(17), fill=WHITE)

out = os.path.join(HERE, "vlogs_cover.png")
img.save(out)
print("saved", out)
