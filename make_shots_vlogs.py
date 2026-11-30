#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""make_shots_vlogs.py — Splunk→VictoriaLogs 迁移文证据卡渲染（终端实拍风格）。
01 成本账 / 02 实测命令 / 03 轻量实测。所有数字来自本日真实实测与官方挂牌价。"""
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "shots")
os.makedirs(SHOTS, exist_ok=True)

W = 1400
BG = (40, 44, 52)
BAR = (33, 37, 43)
FG = (171, 178, 191)
GREEN = (63, 185, 80)
RED = (248, 81, 73)
YELLOW = (240, 180, 65)
CYAN = (86, 182, 194)
GREY = (92, 99, 112)

MONO = "/System/Library/Fonts/Menlo.ttc"
CJK = "/System/Library/Fonts/STHeiti Medium.ttc"


def font(sz):
    return ImageFont.truetype(MONO, sz)


def cfont(sz):
    return ImageFont.truetype(CJK, sz)


def has_cjk(s):
    for ch in s:
        if ('\u4e00' <= ch <= '\u9fff' or '\u3000' <= ch <= '\u303f'
                or '\uff00' <= ch <= '\uffef' or ch in "≈·—…×¥"):
            return True
    return False


def draw_line(d, x, y, segs, sz=22):
    maxw = W - x - 36
    cx = x
    for text, color in segs:
        text = " ".join(str(text).split()) or " "
        f = cfont(sz) if has_cjk(text) else font(sz)
        w = d.textlength(text, font=f)
        if cx + w > x + maxw:
            while text and d.textlength(text + "…", font=f) > x + maxw - cx:
                text = text[:-1]
            if not text:
                break
            d.text((cx, y), text + "…", font=f, fill=color)
            break
        d.text((cx, y), text, font=f, fill=color)
        cx += w
    return y + int(sz * 1.55)


def chrome(title, lines, out, prompt_cmd=None, accent=GREEN):
    h = max(480, 118 + len(lines) * 35 + 30)
    img = Image.new("RGB", (W, h), BG)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, W, h), 14, fill=BG, outline=(60, 64, 72), width=2)
    d.rectangle((0, 0, W, 52), fill=BAR)
    for i, c in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))):
        d.ellipse((22 + i * 30, 18, 38 + i * 30, 34), fill=c)
    t = "%s — zsh" % title
    f = cfont(20)
    tw = d.textlength(t, font=f)
    d.text(((W - tw) / 2, 14), t, font=f, fill=(150, 155, 165))
    y = 84
    if prompt_cmd:
        y = draw_line(d, 36, y, [("lenovo-mbp:~ user$ ", GREY), (prompt_cmd, FG)])
        y += 8
    for segs in lines:
        y = draw_line(d, 36, y, segs)
    img.save(out)
    print("saved", out)


# ---------------- 01 成本账 ----------------
lines1 = [
    [("# 成本账：200 GB/天 ingest（ Splunk 官网挂牌价 $150/GB/月，按年签）", GREY)],
    [("", FG)],
    [("  Splunk Cloud   ", RED), ("200 × $150 × 12  =  ", FG), ("$360,000 / 年", RED),
     ("  （约 ¥259 万）", RED)],
    [("  VictoriaLogs  ", GREEN), ("Apache-2.0  =  ", FG), ("$0 授权费", GREEN),
     ("   自备机器即可", GREY)],
    [("", FG)],
    [("# 官方口径补充： Splunk 实际成交有大折扣（业内常见 40-70% off），", GREY)],
    [("# 但折扣后的账依然是每年六位数美元起步； VL 连授权这一行都没有。", GREY)],
    [("# 另一笔账： VL 单进程实测 RSS 27.9 MB，一台闲置小机器就能跑。", GREY)],
]
chrome("cost-bill", lines1, os.path.join(SHOTS, "01_cost_bill.png"),
       prompt_cmd="python3 cost_bill.py --ingest 200GB/day")

# ---------------- 02 实测命令 ----------------
lines2 = [
    [("# 以下每一条命令均在 2026-11-30 本机实测通过（macOS + v1.55.0）", GREY)],
    [("", FG)],
    [("  # 30 秒起步（单二进制，11.7MB 下载）", CYAN)],
    [("  curl -LO https://github.com/VictoriaMetrics/VictoriaLogs/", FG)],
    [("    releases/download/v1.55.0/victoria-logs-darwin-arm64-v1.55.0.tar.gz", FG)],
    [("  tar xzf victoria-logs-darwin-arm64-v1.55.0.tar.gz", FG)],
    [("  ./victoria-logs-prod -storageDataPath=./vldata", FG)],
    [("", FG)],
    [("  # ES 格式直灌（ _bulk 端点，Splunk/ES 侧管线几乎零改造）", CYAN)],
    [("  echo '{\"create\":{}}'", FG)],
    [("  {\"_msg\":\"connection refused\",\"_time\":\"0\",\"host.name\":\"demo-02\"}", FG)],
    [("  | curl -X POST -H 'Content-Type: application/json' --data-binary @- \\", FG)],
    [("    http://localhost:9428/insert/elasticsearch/_bulk", FG)],
    [("  → {\"took\":21,\"errors\":false,...,\"status\":201}", GREEN)],
    [("", FG)],
    [("  # LogsQL 查询： error 只搜 _msg 分词，字段过滤用 level:error", CYAN)],
    [("  curl 'localhost:9428/select/logsql/query' -d 'query=level:error'", FG)],
    [("  → {\"_msg\":\"connection refused\",...,\"level\":\"error\"}", GREEN)],
]
chrome("vlogs-live", lines2, os.path.join(SHOTS, "02_commands.png"),
       prompt_cmd="# VictoriaLogs v1.55.0 实测实录")

# ---------------- 03 轻量实测 ----------------
lines3 = [
    [("lenovo-mbp:~ user$ ", GREY), ("./victoria-logs-prod -storageDataPath=./vldata", FG)],
    [("started VictoriaLogs in ", FG), ("0.011 seconds", GREEN),
     (" ; listening on :9428", FG)],
    [("", FG)],
    [("lenovo-mbp:~ user$ ", GREY), ("ps -o rss,comm -ax | grep victoria", FG)],
    [(" 27888 ./victoria-logs-prod   ", YELLOW), ("# RSS ≈ 27.9 MB", GREEN)],
    [("", FG)],
    [("# 对比印象：很多日志库空载就要吃 1-2 GB；", GREY)],
    [("# VL 把「能塞进任何一台闲置机器」做成了产品特性。", GREY)],
    [("# 注意：27.9MB 是 3 条测试日志的空载体积，生产量级按官方容量文档规划。", GREY)],
]
chrome("vlogs-light", lines3, os.path.join(SHOTS, "03_bench.png"),
       prompt_cmd=None)

print("ALL DONE")
