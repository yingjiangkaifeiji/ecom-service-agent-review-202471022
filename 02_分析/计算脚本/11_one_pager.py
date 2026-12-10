#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 孙慧宇 202471022 一页纸摘要
from pathlib import Path

from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "05_演示"
OUT.mkdir(parents=True, exist_ok=True)
PDF = OUT / "202471022-孙慧宇-题目H-一页纸摘要.pdf"

FONT = "WQY"
pdfmetrics.registerFont(TTFont(FONT, "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"))
pdfmetrics.registerFontFamily(FONT, normal=FONT, bold=FONT, italic=FONT, boldItalic=FONT)

INK = HexColor("#18211e")
MUTED = HexColor("#5d6a64")
DARK = HexColor("#123c36")
TEAL = HexColor("#2f7d6d")
MINT = HexColor("#dcece5")
PALE = HexColor("#f3f7f4")
ORANGE = HexColor("#d9824a")
LINE = HexColor("#c9d8d0")

W, H = A4
M = 34

def P(text, size=9.2, color=INK, leading=None, bold=False):
    return Paragraph(text, ParagraphStyle(
        "p", fontName=FONT, fontSize=size, leading=leading or size * 1.48,
        textColor=color, wordWrap="CJK", spaceAfter=0, spaceBefore=0,
        alignment=0,
    ))

def draw_p(c, text, x, y_top, width, size=9.2, color=INK, leading=None):
    p = P(text, size, color, leading)
    _, h = p.wrap(width, 1000)
    p.drawOn(c, x, y_top - h)
    return h

def label(c, num, text, x, y):
    c.setFillColor(TEAL)
    c.circle(x + 7, y - 2.5, 7, fill=1, stroke=0)
    c.setFillColor(white)
    c.setFont(FONT, 7.4)
    c.drawCentredString(x + 7, y - 4.8, num)
    c.setFillColor(INK)
    c.setFont(FONT, 12.4)
    c.drawString(x + 21, y - 7, text)

def rule(c, x1, y, x2, color=LINE, width=0.7):
    c.setStrokeColor(color)
    c.setLineWidth(width)
    c.line(x1, y, x2, y)

def metric(c, x, y, num, unit, desc, w=92):
    c.setFillColor(DARK)
    c.setFont(FONT, 19)
    c.drawString(x, y, num)
    nw = pdfmetrics.stringWidth(num, FONT, 19)
    c.setFont(FONT, 7.6)
    c.setFillColor(MUTED)
    c.drawString(x + nw + 2, y + 1, unit)
    c.setFont(FONT, 7.4)
    c.setFillColor(MUTED)
    c.drawString(x, y - 13, desc)

c = canvas.Canvas(str(PDF), pagesize=A4)
c.setTitle("202471022 孙慧宇 题目H 一页纸摘要")

# header
c.setFillColor(DARK)
c.rect(0, H - 124, W, 124, fill=1, stroke=0)
c.setFillColor(HexColor("#a9d4c6"))
c.setFont(FONT, 8.6)
c.drawString(M, H - 27, "202471022 · 孙慧宇 · 24级电商（商务智能方向）班 · 指导教师 孙智广")
c.setFillColor(white)
c.setFont(FONT, 22.5)
c.drawString(M, H - 57, "电商客服智能体与差评归因助手")
c.setFont(FONT, 10.5)
c.setFillColor(HexColor("#d7e9e1"))
c.drawString(M, H - 78, "题目 H｜先看数据，再定口径，最后做助手：让每一条回答都能指到来源和版本")
c.setFillColor(HexColor("#8fc2b2"))
c.setFont(FONT, 7.8)
c.drawString(M, H - 99, "课程实训一页纸｜数据：2,731 张有效工单 / 3,590 条评价 / 500 条 12 月增量")

# left column
LX, LW = M, 318
y = H - 146
label(c, "01", "问题：差评到底在骂什么", LX, y)
y -= 18
y -= draw_p(c, "云集市在 2026 年 4 月、12 月两次调整售后政策，客服仍用旧口径回答。差评文本里既有直述，也有“质量真棒，拆开就裂了”的反讽，还有 8% 的空文本。", LX, y, LW, 8.8, MUTED)
y -= 8
y -= draw_p(c, "<b>三个业务问题</b>：差评的真实首因是什么；某条工单应按哪一版政策回答；助手在什么情况下必须拒答。", LX, y, LW, 8.8, INK)
y -= 12
label(c, "02", "做法：四步，不跳步", LX, y)
y -= 20
steps = [
    ("1", "数据体检", "2,734 工单去重到 2,731；3 条重复留档；空文本、反讽、刷单只标记不删除。"),
    ("2", "人工基准", "2026-05 配额抽 30 条：服务 8、履约 8、质量 7、描述 5、证据不足 2；先写证据再定标签。"),
    ("3", "规则与知识库", "六类归因 + 6 张口径卡；三版政策拆成 33 条知识、10 处差异、4 张真实工单版本裁定卡。"),
    ("4", "助手与评测", "日期路由 → 意图匹配 → 原文引用 → 拒答；24 设计 + 10 压力 + 8 盲测，失败题保留。"),
]
for num, head, body in steps:
    c.setFillColor(PALE)
    c.circle(LX + 7, y - 3, 7, fill=1, stroke=0)
    c.setFillColor(TEAL)
    c.setFont(FONT, 7.5)
    c.drawCentredString(LX + 7, y - 5.4, num)
    c.setFillColor(INK)
    c.setFont(FONT, 8.8)
    c.drawString(LX + 20, y - 6, head)
    y -= 14
    y -= draw_p(c, body, LX + 20, y, LW - 20, 8.2, MUTED)
    y -= 6

# key numbers cards
y -= 2
label(c, "03", "关键数字", LX, y)
y -= 22
card_w = (LW - 12) / 3
cards = [
    ("2,731", "有效工单", "13.37% 首响超时"),
    ("1,466", "差评", "40.84% 差评率"),
    ("705", "服务+履约", "48.09% 差评"),
]
for i, (num, title, sub) in enumerate(cards):
    x = LX + i * (card_w + 6)
    c.setFillColor(PALE)
    c.roundRect(x, y - 48, card_w, 45, 3, fill=1, stroke=0)
    c.setFillColor(DARK)
    c.setFont(FONT, 16.5)
    c.drawString(x + 7, y - 22, num)
    c.setFont(FONT, 6.8)
    c.setFillColor(MUTED)
    c.drawString(x + 7, y - 33, title)
    c.setFont(FONT, 6.3)
    c.drawString(x + 7, y - 42, sub)
y -= 62

# right column chart
RX, RW = W - M - 184, 184
cy = H - 146
label(c, "04", "归因结构", RX, cy)
cy -= 18
c.setFillColor(MUTED)
c.setFont(FONT, 7.0)
c.drawString(RX, cy, "主表 1,466 条 vs 12 月 175 条差评")
cy -= 12

chart_top = cy
chart_h = 142
chart_w = RW
bar_x = RX + 42
bar_max = 118
cats = [("服务响应", 24.69, 19.43), ("履约时效", 23.40, 23.43), ("质量与破损", 19.24, 36.00)]
for i, (name, main, ext) in enumerate(cats):
    top = chart_top - i * 44
    c.setFillColor(INK)
    c.setFont(FONT, 7.2)
    c.drawRightString(bar_x - 4, top - 10, name)
    # grid
    c.setStrokeColor(HexColor("#e5ece8"))
    c.setLineWidth(0.4)
    for g in (0, 20, 40):
        gx = bar_x + bar_max * g / 40
        c.line(gx, top - 30, gx, top + 2)
    c.setFillColor(HexColor("#9bada5"))
    c.setFont(FONT, 5.8)
    for g in (0, 20, 40):
        c.drawCentredString(bar_x + bar_max * g / 40, top - 39, str(g))
    # main bar
    c.setFillColor(TEAL)
    c.rect(bar_x, top - 11, bar_max * main / 40, 8, fill=1, stroke=0)
    c.setFillColor(INK)
    c.setFont(FONT, 6.2)
    c.drawString(bar_x + bar_max * main / 40 + 3, top - 9, f"{main:.2f}%")
    # ext bar
    c.setFillColor(ORANGE)
    c.rect(bar_x, top - 23, bar_max * ext / 40, 8, fill=1, stroke=0)
    c.setFillColor(INK)
    c.drawString(bar_x + bar_max * ext / 40 + 3, top - 21, f"{ext:.2f}%")

# legend
ly = chart_top - 132
c.setFillColor(TEAL); c.rect(RX, ly, 8, 5, fill=1, stroke=0)
c.setFillColor(MUTED); c.setFont(FONT, 6.2); c.drawString(RX + 11, ly - 1, "主表")
c.setFillColor(ORANGE); c.rect(RX + 48, ly, 8, 5, fill=1, stroke=0)
c.setFillColor(MUTED); c.drawString(RX + 59, ly - 1, "12 月增量")

# conclusions
cy = ly - 24
label(c, "05", "结论", RX, cy)
cy -= 19
conclusions = [
    ("主表", "服务 24.69% + 履约 23.40%，合计 48.09%，主矛盾在响应/交付。"),
    ("12 月", "质量与破损 36.00%，由第三反转为第一；主表 19.24% 不能直接外推。"),
    ("版本", "3 月 v1 七天、5 月 v2 十五天、12 月 v2.1 金卡运费 20 元封顶。"),
    ("评测", "设计 24/24、压力首跑 8/10 → 修正 10/10、盲测 8/8；最新版基线仅 1/6。"),
]
for tag, text in conclusions:
    c.setFillColor(MINT)
    c.roundRect(RX, cy - 29, RW, 25, 2, fill=1, stroke=0)
    c.setFillColor(TEAL)
    c.setFont(FONT, 6.8)
    c.drawString(RX + 5, cy - 9, tag)
    draw_p(c, text, RX + 5, cy - 13, RW - 10, 7.0, INK, 8.6)
    cy -= 32

# boundary strip
panel_top = 336
panel_bottom = 250
c.setFillColor(HexColor("#f7faf8"))
c.roundRect(M, panel_bottom, W - 2 * M, panel_top - panel_bottom, 4, fill=1, stroke=0)
c.setFillColor(TEAL)
c.setFont(FONT, 8.2)
c.drawString(M + 10, panel_top - 12, "边界：三类问题不混在一起，避免把“证据不足”洗成“没有意见”")
cards2 = [
    ("空文本 287 条", "其中差评 118 条", "单列证据不足，不删除；剔除后服务 24.69%→26.85%，排序不变。"),
    ("反讽 624 条", "其中差评 505 条", "按语义归因，不按字面情感；负向反讽占差评 34.45%。"),
    ("刷单 8 条", "五星的 0.75%", "同客户同日≥2 条五星只标记；均值差 0.0043，12 月密度 7.14%。"),
]
cw = (W - 2 * M - 20) / 3
for i, (h1, h2, body) in enumerate(cards2):
    x = M + 10 + i * (cw + 5)
    c.setFillColor(DARK)
    c.setFont(FONT, 8.4)
    c.drawString(x, panel_top - 27, h1)
    c.setFillColor(TEAL)
    c.setFont(FONT, 6.8)
    c.drawString(x, panel_top - 37, h2)
    draw_p(c, body, x, panel_top - 43, cw - 4, 6.2, MUTED, 8.2)
# limitation line
c.setFillColor(MUTED)
c.setFont(FONT, 6.4)
c.drawString(M + 10, panel_bottom + 6, "限制：30 条为配额样本；设计集 100% 只是上限；评价表无 channel 字段，直播渠道不编造数字。")

# bottom band
by = 78
c.setFillColor(PALE)
c.roundRect(M, by, W - 2 * M, 54, 3, fill=1, stroke=0)
c.setFillColor(DARK)
c.setFont(FONT, 9.2)
c.drawString(M + 10, by + 35, "交付：15 页实训报告（正文 9 页）｜单文件离线助手 ｜ 42 题评测 ｜ 33 条知识库 ｜ 演示视频")
c.setFillColor(MUTED)
c.setFont(FONT, 7.1)
c.drawString(M + 10, by + 19, "GitHub：github.com/yingjiangkaifeiji/ecom-service-agent-review-202471022")
c.setFillColor(TEAL)
c.setFont(FONT, 7.1)
c.drawRightString(W - M - 10, by + 19, "2026-12-10")

# quote
c.setFillColor(DARK)
c.rect(M, 34, W - 2 * M, 28, fill=1, stroke=0)
c.setFillColor(white)
c.setFont(FONT, 8.4)
c.drawString(M + 10, 44, "“不是做一个会聊天的窗口，而是让每条回答都能指到来源、条款和生效区间。”")

# footer line
c.setStrokeColor(LINE)
c.setLineWidth(0.5)
c.line(M, 25, W - M, 25)
c.setFillColor(MUTED)
c.setFont(FONT, 6.4)
c.drawString(M, 14, "数据来源：课程交付包题目 H；评价表无 channel 字段，渠道分析只用工单表。")
c.drawRightString(W - M, 14, "孙慧宇 · 202471022")

c.save()
print("saved", PDF)
