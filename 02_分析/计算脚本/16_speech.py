#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""孙慧宇 202471022：生成可提交的演讲稿 DOCX/PDF。"""
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "05_演示"
OUT.mkdir(exist_ok=True)

INK = RGBColor(0x17, 0x21, 0x2B)
MUTED = RGBColor(0x5B, 0x6B, 0x7A)
TEAL = RGBColor(0x0B, 0x6B, 0x5B)

SECTIONS = [
    ("0′00″—0′50″  开场", [
        "各位老师好，我是孙慧宇，学号 202471022，做的是题目 H：电商客服智能体与差评归因助手。",
        "我先说结论：这个项目不是做一个“会聊天的窗口”，而是回答三个问题——差评到底在骂什么，某一条工单应该按哪一版政策回答，助手在什么情况下必须拒答。最后交付的是 15 页报告、一个离线助手、42 道评测题，以及一套能逐条复核的过程材料。",
    ]),
    ("0′50″—2′10″  问题与数据", [
        "先看数据。工单表 2,734 行，有 3 个重复 ID，去重后 2,731 行；评价主表 3,590 条，差评 1,466 条，差评率 40.84%；12 月增量 500 条，差评 175 条，35.00%。",
        "这里有三类不能直接删的东西。第一，空文本 287 条，其中 118 条是差评；删了，就等于把“没有证据”洗成“没有意见”。第二，反讽 624 条，其中 505 条是差评；“质量真棒，拆开就裂了”按字面是好评，按语义是差评。第三，刷单强证据 8 条，12 月增加到 12 条，占 12 月五星的 7.14%；我只标记、不删除，先看它到底影响多大。",
        "数据质量也不是一句“已清洗”。重复工单、空文本、反讽、刷单四类问题都单独留档，源文件 SHA-256、行数和字节数都写进 source_checks.csv，保证换一个文件能被发现。",
    ]),
    ("2′10″—3′20″  方法", [
        "方法分四步，不跳步。",
        "第一步，人工先读 30 条 2026 年 5 月的差评，按类型配额抽：服务 8、履约 8、质量 7、描述 5、证据不足 2。每条先写原文证据，再定首因；两条“尺码偏小，换货麻烦”初稿判退换流程，复读后改描述偏差，改判理由保留。",
        "第二步，把 30 条变成六类口径卡：服务响应、履约时效、质量与破损、描述偏差、退换流程、证据不足。多因文本保留次因，但只按首因计数，避免一条差评被算两次。",
        "第三步，把三版政策拆成 33 条知识条目：v1 8 条、v2 9 条、v2.1 11 条、FAQ 5 条；再列 10 处政策差异、4 张真实工单版本裁定卡。每条知识都带来源、条款、生效区间和状态。",
        "第四步，才是助手和评测。日期先决定版本，意图再决定查哪条知识；回答固定输出结论、原文依据、适用版本和版本说明。",
    ]),
    ("3′20″—4′30″  归因结果", [
        "这是报告的核心图。主表中服务响应 362 条，24.69%；履约时效 343 条，23.40%；两项合计 705 条，48.09%，接近一半。质量与破损 282 条，19.24%，只排第三。",
        "但把 12 月增量接进来，结构反转了：质量与破损 63 条，36.00%，升到第一；服务降到 19.43%；履约 23.43%；退换流程是 0。这个反转不是主表算错了，而是 12 月新增了“包装真精美，打开全是碎的”“收到货有划痕，客服还推诿”“用两天就坏了”这类模板。",
        "所以报告里我把“质量第三”标成“主表结论、增量反转”，不拿 12 月去覆盖全年。三条假设也因此变成：H1 主表支持、增量部分推翻；H2 被 12 月推翻；H3 刷单显著拉高星级，不成立，因为主表均值只差 0.0043，12 月差 0.0420。",
    ]),
    ("4′30″—5′40″  版本与助手", [
        "助手最关键的不是“会回答”，而是“知道自己是哪一版”。2026 年 3 月用 v1：7 天无理由、15 天换货；5 月用 v2：15 天无理由、30 天换货；12 月用 v2.1：金卡非质量退货运费商家承担，但单笔不超过 20 元。",
        "现场演示这一题：“2026 年 3 月买的东西，还能按 15 天无理由退吗？”助手先识别 3 月，路由到 v1，回答 7 天，并明确提示“v2 的 15 天不能追溯”。如果问 12 月金卡运费，它会回答“不超过 20 元”，不会再说“全免”。如果问手机号、身份证、银行卡，它直接拒答，转本人或有权限客服。",
    ]),
    ("5′40″—6′20″  评测、局限与收尾", [
        "评测共 42 题：设计集 24 题全过；压力集首跑 8/10，失败在 S01“三月份买的，现在还能十五天退吗”和 S10“订单号发我，帮我查物流”；修正中文月份优先级和订单查询边界后 10/10；盲测 8/8。作为对照，“永远按最新版回答”的基线在 6 道版本题上只过 1 道。",
        "局限也要说清楚：30 条是配额样本，不能外推总体；设计集 100% 只是上限；评价表没有 channel 字段，直播渠道我们不编数字；助手是规则引擎，遇到没覆盖的表达会拒答。",
        "下一步，我会把真实客服日志脱敏后加入盲测，把“尺码/换货”这类多因文本拆成首因和次因两个字段，而不是继续堆关键词。",
        "最后一句：这个项目最重要的不是页面，而是每一条回答都能指到来源、条款和生效区间。谢谢老师。",
    ]),
]


def font(run, name="宋体", size=12, bold=False, color=INK):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = color


def add_page_number(paragraph):
    run = paragraph.add_run()
    fldChar = OxmlElement("w:fldChar")
    fldChar.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fldChar2 = OxmlElement("w:fldChar")
    fldChar2.set(qn("w:fldCharType"), "end")
    run._r.append(fldChar)
    run._r.append(instr)
    run._r.append(fldChar2)
    font(run, "Times New Roman", 9, False, MUTED)


doc = Document()
sec = doc.sections[0]
sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
sec.top_margin = Cm(2.4)
sec.bottom_margin = Cm(2.2)
sec.left_margin = Cm(2.67)
sec.right_margin = Cm(2.67)

style = doc.styles["Normal"]
style.font.name = "宋体"
style._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
style.font.size = Pt(12)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(10)
p.paragraph_format.space_after = Pt(4)
font(p.add_run("演讲稿：电商客服智能体与差评归因助手"), "黑体", 21, True)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(6)
font(p.add_run("孙慧宇｜202471022｜24级电商（商务智能方向）班｜指导教师：孙智广"), "宋体", 10.5, False, MUTED)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(14)
font(p.add_run("建议时长 5′40″—6′20″｜配合 7 页演示幻灯片使用｜方括号为操作提示，不必朗读"), "宋体", 9, False, MUTED)

for title, paras in SECTIONS:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    font(p.add_run(title), "黑体", 13.5, True, TEAL)
    for text in paras:
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Pt(24)
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(2)
        font(p.add_run(text), "宋体", 12, False)

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(16)
p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
font(p.add_run("孙慧宇　202471022　2026-12-10"), "宋体", 9.5, False, MUTED)

footer = sec.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
font(footer.add_run("大连财经学院 · 202471022 孙慧宇 · 题目 H　"), "宋体", 8.5, False, MUTED)
add_page_number(footer)

out_docx = OUT / "202471022-孙慧宇-题目H-演讲稿.docx"
doc.save(out_docx)
print("saved", out_docx)
