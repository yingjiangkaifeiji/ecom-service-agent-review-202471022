#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 孙慧宇 202471022 演示幻灯片
from pathlib import Path

from reportlab.lib.colors import HexColor, white
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "05_演示"
SLIDES = OUT / "幻灯片"
SLIDES.mkdir(parents=True, exist_ok=True)
FIG = ROOT / "04_报告" / "图表"
PDF = OUT / "202471022-孙慧宇-题目H-演示幻灯片.pdf"

FONT = "WQY"
pdfmetrics.registerFont(TTFont(FONT, "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"))
pdfmetrics.registerFontFamily(FONT, normal=FONT, bold=FONT, italic=FONT, boldItalic=FONT)

INK = HexColor("#18211e")
MUTED = HexColor("#5d6a64")
DARK = HexColor("#102b26")
TEAL = HexColor("#2f7d6d")
MINT = HexColor("#dcece5")
PALE = HexColor("#f4f8f5")
ORANGE = HexColor("#d9824a")
LINE = HexColor("#c9d8d0")
WHITE = white

W, H = 1280, 720
M = 58

def text(c, s, x, y, size=20, color=INK, align="left"):
    c.setFillColor(color)
    c.setFont(FONT, size)
    if align == "center":
        c.drawCentredString(x, y, s)
    elif align == "right":
        c.drawRightString(x, y, s)
    else:
        c.drawString(x, y, s)

def wrap(c, s, x, y_top, width, size=18, color=INK, leading=None):
    leading = leading or size * 1.55
    words = list(s)
    line = ""
    yy = y_top
    for ch in words:
        if ch == "\n":
            c.setFillColor(color); c.setFont(FONT, size); c.drawString(x, yy, line)
            line = ""; yy -= leading
            continue
        trial = line + ch
        if pdfmetrics.stringWidth(trial, FONT, size) > width and line:
            c.setFillColor(color); c.setFont(FONT, size); c.drawString(x, yy, line)
            line = ch; yy -= leading
        else:
            line = trial
    if line:
        c.setFillColor(color); c.setFont(FONT, size); c.drawString(x, yy, line)
        yy -= leading
    return yy

def header(c, title, no):
    c.setFillColor(DARK)
    c.rect(0, H - 86, W, 86, fill=1, stroke=0)
    text(c, f"题目 H｜电商客服智能体与差评归因助手", M, H - 33, 14, HexColor("#a9d4c6"))
    text(c, title, M, H - 67, 32, WHITE)
    text(c, f"{no:02d} / 07", W - M, H - 33, 12, HexColor("#a9d4c6"), "right")
    c.setStrokeColor(HexColor("#3d6f61"))
    c.setLineWidth(1)
    c.line(M, 48, W - M, 48)
    text(c, "孙慧宇｜202471022｜24级电商（商务智能方向）班｜指导教师 孙智广", M, 27, 11, MUTED)
    text(c, "2026-12", W - M, 27, 11, MUTED, "right")

def card(c, x, y, w, h, fill=PALE):
    c.setFillColor(fill)
    c.roundRect(x, y, w, h, 6, fill=1, stroke=0)

def image_fit(c, path, x, y, w, h):
    im = ImageReader(str(path))
    iw, ih = im.getSize()
    scale = min(w / iw, h / ih)
    dw, dh = iw * scale, ih * scale
    c.drawImage(im, x + (w - dw) / 2, y + (h - dh) / 2, dw, dh, mask="auto")

# Slide 1
c = canvas.Canvas(str(PDF), pagesize=(W, H))
c.setTitle("202471022 孙慧宇 题目H 演示幻灯片")
c.setFillColor(DARK)
c.rect(0, 0, W, H, fill=1, stroke=0)
c.setFillColor(HexColor("#173d35"))
c.circle(W - 90, H - 40, 240, fill=1, stroke=0)
c.setFillColor(HexColor("#1e4a40"))
c.circle(W - 30, -20, 180, fill=1, stroke=0)
text(c, "大连财经学院 · 2026—2027 学年（1）学期", M, H - 66, 14, HexColor("#a9d4c6"))
text(c, "电商客服智能体与差评归因助手", M, H - 166, 50, WHITE)
text(c, "题目 H｜实训答辩", M, H - 212, 22, HexColor("#d7e9e1"))
text(c, "孙慧宇｜202471022｜24级电商（商务智能方向）班", M, H - 248, 15, HexColor("#a9d4c6"))
c.setStrokeColor(HexColor("#3d6f61")); c.setLineWidth(2)
c.line(M, H - 278, W - M, H - 278)
metrics = [("2,731", "有效工单", "2,734 去重"), ("3,590", "评价", "1,466 条差评"), ("42", "评测题", "24+10+8")]
for i, (n, t, s) in enumerate(metrics):
    x = M + i * 240
    text(c, n, x, H - 345, 34, WHITE)
    text(c, t, x, H - 372, 14, HexColor("#d7e9e1"))
    text(c, s, x, H - 396, 11, HexColor("#8fc2b2"))
text(c, "“不是做一个会聊天的窗口，而是让每条回答都能指到来源、条款和生效区间。”", M, 112, 17, HexColor("#d7e9e1"))
text(c, "报告 15 页（正文 9 页）｜离线助手｜42 题评测｜演示视频", M, 70, 11, HexColor("#8fc2b2"))
c.showPage()

# Slide 2
header(c, "数据先体检：三类问题不能直接删", 2)
# cards left
cards = [
    ("2,734 → 2,731", "工单去重", "3 个重复 ID：T00001/T00002/T00003"),
    ("1,466 / 40.84%", "差评 / 差评率", "主表 3,590 条；12 月增量 175/500"),
    ("287 / 118", "空文本 / 其中差评", "单列证据不足；不删除、不猜标签"),
]
for i, (n, t, s) in enumerate(cards):
    y = 520 - i * 115
    card(c, M, y, 345, 96)
    text(c, n, M + 16, y + 52, 21, DARK)
    text(c, t, M + 16, y + 32, 12, TEAL)
    wrap(c, s, M + 16, y + 17, 315, 10, MUTED, 14)
# right chart
card(c, 435, 245, 785, 365, WHITE)
c.setStrokeColor(LINE); c.setLineWidth(0.8); c.roundRect(435, 245, 785, 365, 6, fill=0, stroke=1)
image_fit(c, FIG / "图2_月度差评率.png", 450, 270, 755, 315)
text(c, "图2 月度差评率 34.76%—46.07%；4 月政策切换没有断崖", 455, 252, 10, MUTED)
# bottom facts
facts = [("624 / 505", "反讽 / 差评"), ("8 / 0.75%", "刷单强证据 / 五星"), ("12 / 7.14%", "12 月刷单 / 五星")]
for i, (n, t) in enumerate(facts):
    x = M + i * 250
    text(c, n, x, 190, 20, ORANGE)
    text(c, t, x, 168, 11, MUTED)
text(c, "处理原则：重复只留首条并留档；空文本、反讽、刷单只标记，不删除。", M, 120, 14, INK)
c.showPage()

# Slide 3
header(c, "先人工、再规则：30 条基准长什么样", 3)
steps = [
    ("1", "抽 2026-05 的 30 条差评", "服务 8、履约 8、质量 7、描述 5、证据不足 2"),
    ("2", "先写原文证据，再定首因", "多因保留次因；“尺码偏小，换货麻烦”归描述偏差"),
    ("3", "六类口径卡 + 版本差异", "10 处政策差异、4 张真实工单裁定卡"),
    ("4", "助手回测 30 条", "28/30 一致；2 条差异保留人工判断"),
]
for i, (n, h, s) in enumerate(steps):
    y = 535 - i * 112
    c.setFillColor(TEAL); c.circle(M + 18, y + 18, 17, fill=1, stroke=0)
    text(c, n, M + 18, y + 12, 14, WHITE, "center")
    text(c, h, M + 52, y + 22, 18, INK)
    wrap(c, s, M + 52, y + 2, 590, 12, MUTED, 16)
# distribution card
card(c, 720, 180, 500, 420, WHITE)
c.setStrokeColor(LINE); c.setLineWidth(0.8); c.roundRect(720, 180, 500, 420, 6, fill=0, stroke=1)
text(c, "人工标签分布（n=30）", 744, 565, 15, DARK)
rows = [("服务响应", 8, "26.67%"), ("履约时效", 8, "26.67%"), ("质量与破损", 7, "23.33%"),
        ("描述偏差", 5, "16.67%"), ("证据不足", 2, "6.67%")]
for i, (label, n, pct) in enumerate(rows):
    y = 515 - i * 52
    text(c, label, 744, y, 13, INK)
    c.setFillColor(MINT); c.rect(870, y - 4, max(8, n * 18), 14, fill=1, stroke=0)
    text(c, f"{n} 条", 870 + max(8, n * 18) + 8, y, 11, TEAL)
    text(c, pct, 1140, y, 11, MUTED, "right")
text(c, "一致 28/30 = 93.33%", 744, 220, 15, TEAL)
text(c, "差异：V02221、V02296 人工描述偏差，助手退换流程", 744, 198, 10, MUTED)
text(c, "6 张归因口径卡 ｜ 10 处政策差异 ｜ 4 张真实工单裁定卡", M, 100, 12, MUTED)
c.showPage()

# Slide 4
header(c, "主表说服务，12 月说质量", 4)
card(c, 40, 95, 1200, 520, WHITE)
c.setStrokeColor(LINE); c.setLineWidth(0.8); c.roundRect(40, 95, 1200, 520, 6, fill=0, stroke=1)
image_fit(c, FIG / "图3_归因结构.png", 60, 125, 1160, 445)
text(c, "主表：服务+履约 48.09%，质量 19.24% 排第三", 70, 100, 10, MUTED)
text(c, "12 月：质量 36.00% 反转为第一；服务+履约 42.86%", 1210, 100, 10, ORANGE, "right")
c.showPage()

# Slide 5
header(c, "版本不是一句“用最新版”", 5)
versions = [
    ("v1", "2025-06-01 — 2026-03-31", ["7 天无理由退货", "15 天换货", "首响 12 小时", "物流赔付 5%"]),
    ("v2", "2026-04-01 — 2026-11-30", ["15 天无理由退货", "30 天换货", "首响 4 小时", "物流赔付 8%"]),
    ("v2.1", "2026-12-01 起", ["沿用 v2 退换期限", "金卡运费商家承担", "单笔不超过 20 元", "新增拒答边界"]),
]
for i, (v, date, items) in enumerate(versions):
    x = 55 + i * 400
    fill = DARK if v == "v2.1" else PALE
    card(c, x, 300, 375, 270, fill)
    col = WHITE if v == "v2.1" else DARK
    text(c, v, x + 20, 530, 28, col)
    text(c, date, x + 20, 505, 10, HexColor("#a9d4c6") if v == "v2.1" else MUTED)
    for j, it in enumerate(items):
        text(c, "· " + it, x + 20, 465 - j * 31, 12, col if v == "v2.1" else INK)
text(c, "按工单/评价发生日期路由；不是按文件修改时间，也不是永远最新版。", M, 245, 15, TEAL)
metrics = [("33", "知识条目"), ("10", "政策差异"), ("4", "版本裁定卡"), ("6/6", "版本题")]
for i, (n, t) in enumerate(metrics):
    x = 70 + i * 295
    text(c, n, x, 180, 26, DARK)
    text(c, t, x + 52, 182, 11, MUTED)
text(c, "裁定卡：T01480 / T01452（3 月，v1）｜T01703 / T01789（5 月，v2）", M, 115, 11, MUTED)
c.showPage()

# Slide 6
header(c, "助手：每条回答都带来源和版本", 6)
card(c, 42, 230, 760, 380, WHITE)
c.setStrokeColor(LINE); c.setLineWidth(0.8); c.roundRect(42, 230, 760, 380, 6, fill=0, stroke=1)
image_fit(c, FIG / "图5_助手界面.png", 52, 245, 740, 340)
text(c, "真实界面：3 月问题回答 v1 的 7 天，并提示 v2 不追溯", 55, 210, 10, MUTED)
# right points
points = [
    ("日期 → 版本", "3 月 v1、5 月 v2、12 月 v2.1；中文月份优先"),
    ("意图 → 条目", "退换、运费、物流、SLA、拒答分开检索"),
    ("回答 → 证据", "结论 + 原文条款 + 适用版本 + 生效区间"),
]
for i, (h, s) in enumerate(points):
    y = 555 - i * 95
    text(c, h, 835, y, 15, TEAL)
    wrap(c, s, 835, y - 20, 380, 12, INK, 16)
text(c, "评测：设计 24/24 ｜ 压力 8/10 → 10/10 ｜ 盲测 8/8", 835, 240, 13, DARK)
text(c, "拒答：手机号、身份证、地址、银行卡、未公开财务数据", 835, 215, 10, MUTED)
text(c, "演示路径：客服助手.html?q=2026年3月买的东西，还能按15天无理由退吗", 55, 150, 11, TEAL)
text(c, "现场可改日期/会员等级，观察版本标签、原文依据和拒答提示变化。", 55, 128, 10, MUTED)
c.showPage()

# Slide 7
header(c, "评测与局限：把失败也留下", 7)
card(c, 45, 200, 650, 380, WHITE)
c.setStrokeColor(LINE); c.setLineWidth(0.8); c.roundRect(45, 200, 650, 380, 6, fill=0, stroke=1)
image_fit(c, FIG / "图4_评测通过率.png", 55, 215, 630, 340)
text(c, "图4 设计 100%、压力首跑 80%、修正 100%、盲测 100%", 55, 175, 10, MUTED)
rows = [("设计集", "24/24", "覆盖意图，不是泛化"), ("压力集", "8/10 → 10/10", "S01 中文月份、S10 订单边界"),
        ("盲测", "8/8", "不参与调参"), ("最新版基线", "1/6", "说明日期路由不是装饰")]
for i, (a, b, d) in enumerate(rows):
    y = 545 - i * 76
    text(c, a, 740, y, 13, MUTED)
    text(c, b, 860, y, 17, DARK)
    wrap(c, d, 1085, y + 4, 150, 9.4, MUTED, 12)
text(c, "局限：30 条是配额样本；设计集 100% 只是上限；评价表无 channel 字段；规则引擎会拒答未覆盖表达。", 740, 190, 10, MUTED)
text(c, "下一步：真实客服日志脱敏后盲测；多因文本拆首因/次因；补商品与仓库维度。", 740, 120, 10, TEAL)
c.showPage()

c.save()
print("saved", PDF)
