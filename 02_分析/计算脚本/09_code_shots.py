#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成附录用代码节选合图（含姓名/学号标识）。"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

PROJECT = Path(__file__).resolve().parents[2]
OUT = PROJECT / "04_报告" / "图表" / "代码节选_合图.png"
MONO = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"

snippets = [
    ("01_ingest.py  ·  孙慧宇 202471022", [
        "# 重复工单留痕，不直接丢",
        "dup = raw[raw.duplicated('ticket_id', keep='first')]",
        "clean = raw.drop_duplicates('ticket_id', keep='first')",
        "",
        "# 同一客户同一天 >=2 条五星，记强证据簇",
        "five = frame[frame['star'].eq(5)]",
        "hot = five.groupby(['customer_id', 'date']).size()",
        "flag = hot[hot >= 2].index",
    ]),
    ("04_analysis.py  ·  孙慧宇 202471022", [
        "# 六类归因：先质量、再退换、再描述",
        "def classify(text):",
        "    if blank(text): return '证据不足'",
        "    if hit(text, ['划痕','裂','坏了']):",
        "        return '质量与破损'",
        "    if hit(text, ['尺码','换货']):",
        "        return '退换流程'",
        "    ...",
    ]),
    ("engine.js  ·  孙慧宇 202471022", [
        "// 先按发生日期定版，再检索知识条目",
        "function versionFor(d) {",
        "  const n = d.year * 100 + d.month;",
        "  if (n < 202506) return null;",
        "  if (n <= 202603) return 'v1';",
        "  if (n <= 202611) return 'v2';",
        "  return 'v2.1';",
        "}",
    ]),
]

font = ImageFont.truetype(MONO, 22)
small = ImageFont.truetype(MONO, 18)
title_font = ImageFont.truetype(MONO, 20)
W, panel_h = 1500, 390
img = Image.new("RGB", (W, panel_h * 3 + 20), "#f8fafc")
draw = ImageDraw.Draw(img)

for i, (title, lines) in enumerate(snippets):
    y0 = 10 + i * panel_h
    draw.rounded_rectangle((20, y0, W - 20, y0 + panel_h - 16), radius=14, fill="#ffffff", outline="#cbd5e1", width=2)
    draw.rectangle((20, y0, W - 20, y0 + 48), fill="#eef7f4")
    draw.text((42, y0 + 12), title, font=title_font, fill="#0b6b5b")
    yy = y0 + 66
    for line in lines:
        color = "#0b6b5b" if line.strip().startswith("#") or line.strip().startswith("//") else "#1f2937"
        draw.text((42, yy), line, font=font, fill=color)
        yy += 32

img.save(OUT)
print(OUT, img.size)
