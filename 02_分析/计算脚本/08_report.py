#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""孙慧宇 / 202471022：按学院五段式生成《实训报告》DOCX。"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_ROW_HEIGHT_RULE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[2]
MID = ROOT / "02_分析" / "中间结果"
REPORT = ROOT / "04_报告"
FIG = REPORT / "图表"

TITLE = "题目 H：电商客服智能体与差评归因助手"
STUDENT = "孙慧宇"
SID = "202471022"
CLASS_NAME = "24级电商（商务智能方向）班"
TEACHER = "孙智广"

INK = RGBColor(0, 0, 0)
MUTED = RGBColor(80, 80, 80)
HEAD_FONT = "黑体"
BODY_FONT = "宋体"
LATIN = "Times New Roman"
BODY_SIZE = 12.0
H1_SIZE = 14.0
H2_SIZE = 12.0
TITLE_SIZE = 22.0
HEADER_FILL = "eef2f6"

quality = json.loads((ROOT / "01_数据" / "清洗后数据" / "quality_summary.json").read_text(encoding="utf-8"))
analysis = json.loads((MID / "分析摘要.json").read_text(encoding="utf-8"))
kbmeta = json.loads((MID / "知识库.json").read_text(encoding="utf-8"))["meta"]
ev = json.loads((MID / "评测汇总.json").read_text(encoding="utf-8"))
first = json.loads((MID / "评测_压力首跑.json").read_text(encoding="utf-8"))
main_dist = pd.read_csv(MID / "归因_主表.csv", encoding="utf-8-sig")
ext_dist = pd.read_csv(MID / "归因_12月.csv", encoding="utf-8-sig")
manual = pd.read_csv(ROOT / "02_分析" / "人工标注" / "差评人工标注_30条.csv", encoding="utf-8-sig")
manual_sum = json.loads((ROOT / "02_分析" / "人工标注" / "人工基准汇总.json").read_text(encoding="utf-8"))
timeline = pd.read_csv(MID / "月度差评率.csv", encoding="utf-8-sig")
stability = pd.read_csv(MID / "结论稳定性表.csv", encoding="utf-8-sig")
hyp = pd.read_csv(MID / "假设检验表.csv", encoding="utf-8-sig")
diffs = pd.read_csv(MID / "政策差异表.csv", encoding="utf-8-sig")
cards = pd.read_csv(MID / "政策版本裁定卡.csv", encoding="utf-8-sig")
insights = pd.read_csv(MID / "五条洞察.csv", encoding="utf-8-sig")

LAST_TABLE = None


def font(run, name=BODY_FONT, size=BODY_SIZE, bold=False, color=INK):
    run.font.name = LATIN
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = color
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), name)


def para(text="", size=BODY_SIZE, bold=False, color=INK, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
         before=0, after=1, line=1.2, indent=True, name=BODY_FONT):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    if indent:
        pf.first_line_indent = Pt(size * 2)
    r = p.add_run(text)
    font(r, name, size, bold, color)
    return p


def heading(text, level=1):
    p = doc.add_paragraph()
    p.style = doc.styles["Heading 1" if level == 1 else "Heading 2"]
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_before = Pt(7 if level == 1 else 4)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.08
    r = p.add_run(text)
    font(r, HEAD_FONT, H1_SIZE if level == 1 else H2_SIZE, True, INK)
    return p


def shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    tcPr.append(shd)


def cell_borders(cell, color="000000", sz="4"):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = tcPr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tcPr.append(borders)
    for edge in ("top", "left", "bottom", "right"):
        el = borders.find(qn(f"w:{edge}"))
        if el is None:
            el = OxmlElement(f"w:{edge}")
            borders.append(el)
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), sz)
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)


def no_borders(table):
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "nil")
        borders.append(el)
    tblPr.append(borders)


def row_no_split(row):
    row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))


def table(headers, rows, widths, fs=8.2, header_fill=HEADER_FILL, keep_together=True):
    global LAST_TABLE
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    t.autofit = False
    for i, w in enumerate(widths):
        t.columns[i].width = Cm(w)
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        c.width = Cm(widths[i])
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        c.paragraphs[0].paragraph_format.space_after = Pt(0)
        r = c.paragraphs[0].add_run(h)
        font(r, HEAD_FONT, fs, True, INK)
        shade(c, header_fill)
        cell_borders(c)
    trPr = t.rows[0]._tr.get_or_add_trPr()
    tblHeader = OxmlElement("w:tblHeader")
    tblHeader.set(qn("w:val"), "true")
    trPr.append(tblHeader)
    for ri, row in enumerate(rows, start=1):
        row_no_split(t.rows[ri])
        t.rows[ri].height = Cm(0.30)
        t.rows[ri].height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
        for ci, val in enumerate(row):
            c = t.rows[ri].cells[ci]
            c.width = Cm(widths[ci])
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT if ci == 0 and len(headers) >= 3 else WD_ALIGN_PARAGRAPH.CENTER
            c.paragraphs[0].paragraph_format.space_after = Pt(0)
            c.paragraphs[0].paragraph_format.line_spacing = 1.0
            r = c.paragraphs[0].add_run(str(val))
            font(r, BODY_FONT, fs, False)
            cell_borders(c)
    if keep_together:
        for row in t.rows[:-1]:
            for c in row.cells:
                for p in c.paragraphs:
                    p.paragraph_format.keep_with_next = True
    LAST_TABLE = t
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return t


def caption(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text)
    font(r, BODY_FONT, 9.0, False, MUTED)
    return p


def figure(name, text, width=15.3):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(FIG / name), width=Cm(width))
    caption(text)


def page_break():
    doc.add_page_break()


def cover():
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(18)
    p.paragraph_format.space_after = Pt(8)
    p.add_run().add_picture(str(REPORT / "素材_校名.png"), width=Cm(11.6))

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(26)
    p.paragraph_format.space_after = Pt(14)
    font(p.add_run("2026—2027 学年（1）学期"), HEAD_FONT, 15.5, True)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(38)
    font(p.add_run("大作业名称：" + TITLE), HEAD_FONT, 15.2, True)

    info = [("姓    名", STUDENT), ("年    级", "24级"), ("专业班级", CLASS_NAME),
            ("学    号", SID), ("指导教师", TEACHER)]
    t = doc.add_table(rows=len(info), cols=2)
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    t.autofit = False
    no_borders(t)
    for i, (k, v) in enumerate(info):
        c0, c1 = t.rows[i].cells
        c0.width = Cm(3.7)
        c1.width = Cm(7.5)
        p0 = c0.paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p0.paragraph_format.space_after = Pt(7)
        font(p0.add_run(k + "："), BODY_FONT, 13.5)
        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_after = Pt(7)
        font(p1.add_run(v), BODY_FONT, 13.5)
        tcPr = c1._tc.get_or_add_tcPr()
        borders = OxmlElement("w:tcBorders")
        bottom = OxmlElement("w:bottom")
        bottom.set(qn("w:val"), "single")
        bottom.set(qn("w:sz"), "6")
        bottom.set(qn("w:space"), "0")
        bottom.set(qn("w:color"), "000000")
        borders.append(bottom)
        tcPr.append(borders)

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(0)

    grading = [("数据/文档预处理", "15"), ("规则/口径设计", "15"), ("应用实现与调优", "25"),
               ("评测与分析", "20"), ("报告结构与表达", "15"), ("创新性与业务价值", "10")]
    widths = [5.8, 3.2, 3.2, 3.6]
    t = doc.add_table(rows=1 + len(grading) + 1, cols=4)
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    t.autofit = False
    for i, w in enumerate(widths):
        t.columns[i].width = Cm(w)

    def grade_cell(cell, text, bold=False, size=10.2):
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.12
        font(p.add_run(text), BODY_FONT, size, bold)
        cell_borders(cell)

    for i, h in enumerate(["评分标准", "各项标准满分", "学生得分", "总分"]):
        grade_cell(t.rows[0].cells[i], h, True, 10.5)
    for ri, (label, score) in enumerate(grading, start=1):
        row = t.rows[ri]
        row.height = Cm(0.92)
        row.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
        grade_cell(row.cells[0], label)
        grade_cell(row.cells[1], score)
        grade_cell(row.cells[2], "")
        grade_cell(row.cells[3], "")
    remark = t.rows[-1]
    remark.height = Cm(2.2)
    remark.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
    grade_cell(remark.cells[0], "备注")
    grade_cell(remark.cells[1], "如有大段抄袭\n或雷同文章均\n为不合格", False, 9.0)
    grade_cell(remark.cells[2], "如有大段抄袭\n或雷同文章均\n为不合格", False, 9.0)
    grade_cell(remark.cells[3], "", False, 9.0)
    merged = t.cell(1, 3).merge(t.cell(7, 3))
    merged.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    cell_borders(merged)

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(3)
    font(p.add_run("注：评分标准和各项标准满分仅供教师参考"), BODY_FONT, 8.4, False, MUTED)
    page_break()


def toc():
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(18)
    font(p.add_run("目  录"), HEAD_FONT, 18, True)
    entries = [
        ("一、总体介绍", "3"),
        ("二、数据分析", "4"),
        ("三、数据可视化", "7"),
        ("四、运行结果及总结分析", "9"),
        ("五、感想及体会", "11"),
        ("附录 A  六张差评归因口径卡", "12"),
        ("附录 B  知识库、政策差异与版本裁定卡", "13"),
        ("附录 C  评测集与交付文件清单", "14"),
    ]
    for title, page in entries:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(9)
        p.paragraph_format.tab_stops.add_tab_stop(Cm(15.4), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        font(p.add_run(title), BODY_FONT, 12)
        p.add_run("\t")
        font(p.add_run(page), BODY_FONT, 12)
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(18)
    font(p.add_run("说明：页码为全文连续页码；封面与目录不计入正文页数。"), BODY_FONT, 9.0, False, MUTED)
    page_break()


def body():
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2)
    font(p.add_run(TITLE), HEAD_FONT, TITLE_SIZE, True)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(8)
    font(p.add_run("实训报告"), HEAD_FONT, 15, True)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(8)
    font(p.add_run(f"{STUDENT}｜{SID}｜{CLASS_NAME}｜指导教师：{TEACHER}"), BODY_FONT, 9.8, False, MUTED)

    para("2026 年，云集市的售后规则在 4 月和 12 月各改了一次，一线客服仍沿用旧说法，导致同一类投诉反复出现。本报告沿着“数据体检—人工定口径—助手落地—评测回查”的顺序，完成差评归因、版本知识库、离线客服助手和压力测试，并把走过的弯路与修正记录保留下来。")

    heading("一、总体介绍", 1)
    heading("（一）本次项目背景及目的", 2)
    para("云集市经营综合电商业务，客服团队约三十人，需同时处理在线、电话、邮件与社交账号四类入口。2026 年 4 月，平台把售后规则从 v1 升级到 v2：无理由退货窗口由七天放宽到十五天，换货由十五天放宽到三十天，首次响应上限由十二小时压到四小时，物流赔付的起赔点由七十二小时降到四十八小时、赔付比例由百分之五提到百分之八。到了 12 月，v2.1 又把金卡会员非质量退货运费从商家全包改成单笔二十元封顶。规则改了，一线话术却没跟着改，同一笔退货放在不同月份会得到互相矛盾的答复。")
    para("本项目要解决的并非“让页面会说话”，而是把三件事说清楚：差评文本的真实首因是什么；某张工单该套哪一版规则；哪些问题必须拒绝回答。为此拆成三段：先由人工读完三十条差评，形成六张口径卡、十处政策差异和四张真实工单裁定卡；再把三版政策与商品 FAQ 拆成可检索条目，做出可离线运行的助手和四十二题评测；最后接入 v2.1 与十二月增量，检验结论会不会翻转。需要说明，评价表没有渠道字段，渠道分析只能用工单表；项目不连真实业务系统，也不保存可识别个人信息。")
    heading("（二）数据介绍", 2)
    para("分析材料取自课程题目 H 的素材包及教师后续发放文件，复制后放在项目的 01_数据/原始数据/ 下。工单表 tickets.csv 有 2,734 行，其中 3 个工单号重复；评价主表 reviews.csv 有 3,590 行，含反讽句和 7.99% 的空文本；十二月增量 reviews_ext.csv 为 500 行。政策文档共三版：v1 覆盖 2025-06-01 至 2026-03-31，v2 覆盖 2026-04-01 至 2026-11-30，v2.1 自 2026-12-01 起生效；另有商品 FAQ 一份。字段包括工单号、发生日期、渠道、问题类型、首响与解决时长、SLA、星级、评价文本和客户号。")
    table(["材料", "规模", "主要字段 / 内容", "本报告用途"], [
        ["tickets.csv", "2,734 行（3 个 ID 重复）", "ticket_id、create_date、channel、issue_type、首响、解决、sla_hours、csat", "去重、SLA 双口径、版本裁定"],
        ["reviews.csv", "3,590 行", "review_id、date、star、text、customer_id", "差评归因、反讽 / 空文本 / 刷单"],
        ["reviews_ext.csv", "500 行（2026-12）", "同上，2026-12 月度增量", "变更响应、结构对比"],
        ["政策 v1/v2/v2.1 + FAQ", "3 份政策 + 1 份 FAQ", "退换、运费、物流赔付、SLA、拒答边界、版本衔接", "知识库、版本裁定、助手回答"],
    ], [3.2, 3.5, 6.2, 3.3], 7.6)
    caption("表1  数据与文档清单（行数为原始行数，未去重）")
    heading("（三）技术说明", 2)
    para("实现使用 Python 3.12 与 pandas 做读取、清洗、归因和统计，matplotlib 做图，Node.js 22 跑助手引擎评测，HTML/CSS/JavaScript 生成单文件离线助手，LibreOffice 把 DOCX 转为 PDF。工具只承担可复核的计算与展示，不替代人工判断：30 条差评的人工标签先于规则表产生，规则表再回测这 30 条；助手回答必须带来源条款与生效区间。所有代码、中间结果、失败记录都在项目目录内，可从头重跑。")

    heading("二、数据分析", 1)
    heading("（一）数据观察", 2)
    para("先确认数据能不能用，再谈结论。读取时保留 UTF-8 BOM，日期统一转为 datetime，工单、评价主表和 12 月增量分表存放，避免增量覆盖历史口径。三张表的日期范围分别为 2025-06-01 至 2026-11-30、同一区间、2026-12-01 至 2026-12-31；工单与评价的月度分布基本连续，没有整月缺失。原始 CSV 的 SHA-256、字节数和行数写入 01_数据/清洗后数据/source_checks.csv，任一文件被替换都能被发现。")
    para("质量检查得到四个必须先处理的问题。第一，工单表有 3 个重复 ID：T00001、T00002、T00003 各出现两次，字段逐列一致；直接计数会把工单量抬高 3 条。第二，评价主表有 287 条空文本（7.99%），其中 118 条是 1—2 星差评；空文本不是“没有意见”，而是没有证据。第三，624 条评价含反讽，505 条落在差评；典型如“质量真棒，拆开就裂了”“真是太好了，等了三个月才收到”。第四，同一客户同一天出现两条及以上五星的评价有 8 条，集中在 C0099 于 2026-08-12 的连续五星；12 月增量中同类强证据 12 条，占增量五星的 7.14%。")
    table(["检查项", "结果", "处理与影响"], [
        ["重复工单", "3 条（T00001/T00002/T00003）", "保留首条，重复行单独落盘；工单 2,734→2,731"],
        ["空文本评价", "287 条（7.99%），其中差评 118 条", "单列 blank_text，不删除；另做含/不含敏感性"],
        ["反讽评价", "624 条，其中差评 505 条", "标 irony_type，按真实语义归因，不按字面情感"],
        ["刷单强证据", "主表 8 条（五星的 0.75%）；12 月 12 条（7.14%）", "标 fake_cluster，只做敏感性，不直接删"],
        ["首响超时", "去重前 13.35%，去重后 13.37%", "按 first_response_h > sla_hours 复算"],
        ["解决超时", "去重前 71.47%，去重后 71.48%", "按 resolve_h > sla_hours 复算"],
    ], [3.2, 6.0, 6.8], 8.0)
    caption("表2  数据质量检查与处理（评价分母为主表 3,590 条）")

    heading("（二）数据清洗", 2)
    para("重复工单按 ticket_id 保留首次出现，删除 3 行，并把重复行、重复原因写入 tickets_duplicates.csv。去重前后首响超时率从 13.35% 变为 13.37%，解决超时率从 71.47% 变为 71.48%，变化都在 0.02 个百分点以内；这说明重复记录很少，但不能因为“影响小”就不留痕。空文本与反讽不做删除：空文本保留在分母里，另做剔除后的敏感性；反讽按“字面正面 + 语义反转”的模板标记，归因时使用真实语义，避免把“质量真棒，拆开就裂了”算成好评。")
    para("刷单判定采用保守口径：同一 customer_id、同一天、五星评价达到 2 条及以上，记为一个强证据簇；只标记、不删除。主表命中 8 条，星级均值从 3.0786 降到 3.0743，差值 0.0043；12 月命中 12 条，均值从 3.2900 降到 3.2480，差值 0.0420。两处差值都远小于 0.1，说明刷单会影响“五星占比”的观感，但不足以解释整体差评；真正的风险在 12 月密度上升，需要监控而不是一刀切删评。")
    para("政策版本不靠“最新版”三个字判断，而是按工单/评价发生日期路由：2026-03-31 及以前用 v1，2026-04-01 至 2026-11-30 用 v2，2026-12-01 起用 v2.1。这个规则先写进 01_数据/清洗后数据/ 的字段说明，再写进知识库的 effective_from/effective_to，最后写进助手的 versionFor()；三层一致，避免“报告说 v1、助手答 v2”。")

    heading("（三）数据分析", 2)
    para("人工基准选 2026-05 的 30 条差评，按类型配额抽取：服务响应 8、履约时效 8、质量与破损 7、描述偏差 5、证据不足 2；其中反讽 9 条、空文本 2 条。配额抽样的目的不是让比例好看，而是让规则边界都出现：如果 30 条里全是“客服不回复”，反讽和空文本就没有被检验。每条都写原文证据、首因标签和可选的次因；初稿把两条“尺码偏小，换货麻烦”判为退换流程，复读后改为描述偏差，修订理由保留在 人工标注底稿.csv。")
    table(["人工标签", "条数", "占 30 条", "典型证据"], [
        ["服务响应", "8", "26.67%", "客服一直不回复；服务反讽“问了五次才有人理”"],
        ["履约时效", "8", "26.67%", "等了半个月才发货；三个月反讽"],
        ["质量与破损", "7", "23.33%", "拆开就裂；用了一周就坏了"],
        ["描述偏差", "5", "16.67%", "实物与描述不符；尺码偏小"],
        ["证据不足", "2", "6.67%", "只有星级、没有文本"],
    ], [3.2, 2.4, 3.0, 7.4], 8.2)
    caption("表3  30 条人工基准的标签分布（2026-05，n=30）")
    para(f"按条数从高到低排，服务响应 362 条（24.69%）居首，履约时效 343 条（23.40%）紧随其后；质量与破损 282 条（19.24%）、描述偏差 199 条（13.57%）、退换流程 162 条（11.05%）与证据不足 118 条（8.05%）依次排后。服务与履约相加 705 条，占 48.09%，几乎撑起差评的一半；质量与破损反而只排第三。这个顺序与“差评等于质量差”的常见判断相反，也构成后面业务建议的起点。")
    table(["归因类别", "主表条数", "主表占比", "12 月条数", "12 月占比"], [
        ["服务响应", "362", "24.69%", "34", "19.43%"],
        ["履约时效", "343", "23.40%", "41", "23.43%"],
        ["质量与破损", "282", "19.24%", "63", "36.00%"],
        ["描述偏差", "199", "13.57%", "26", "14.86%"],
        ["退换流程", "162", "11.05%", "0", "0.00%"],
        ["证据不足", "118", "8.05%", "11", "6.29%"],
    ], [3.3, 3.0, 3.0, 3.0, 3.0], 8.4)
    caption("表4  差评真实归因：主表 1,466 条 vs 12 月增量 175 条")

    para(f"知识库不是把政策整段塞进向量库，而是拆成可回答单一意图的最小条目：共 {kbmeta['entry_count']} 条，v1 8 条、v2 9 条、v2.1 11 条、FAQ 5 条；状态为历史 17 条、现行 11 条、长期 5 条。政策差异表列了 10 处差异：退货 7→15 天、换货 15→30 天、物流门槛 72→48 小时、赔付 5%→8%、首响 12→4 小时、质量工单 24 小时→所有工单 24 小时、服务态度 4 小时、金卡运费由客户→商家、拒答边界入文、v2.1 金卡运费加 20 元封顶。4 张版本裁定卡取自真实工单：T01480、T01452 在 3 月，T01703、T01789 在 5 月，逐张写明适用版本、依据和如果错用另一版会差多少。")
    table(["知识库 / 裁定材料", "数量", "关键内容"], [
        ["知识条目", f"{kbmeta['entry_count']} 条", "v1 8、v2 9、v2.1 11、FAQ 5；每条带来源、条款、生效区间、状态"],
        ["政策差异", "10 处", "退货、换货、物流、赔付、首响、解决、服务态度、金卡运费、拒答、v2.1 封顶"],
        ["版本裁定卡", "4 张", "T01480 / T01452（3 月，v1）；T01703 / T01789（5 月，v2）"],
        ["评测集", "24 + 10 + 8 题", "设计集、压力集、盲测；含正常、版本、冲突、拒答"],
    ], [4.3, 3.2, 8.5], 8.3)
    caption("表5  知识库与版本裁定材料")

    first_pass = sum(1 for x in first if x["pass"])
    para(f"助手采用“日期路由 → 意图匹配 → 条目检索 → 回答组装”的四段式。日期先决定版本，意图再决定查哪条知识；回答固定输出结论、原文依据、适用版本和版本说明，遇到客户手机号、身份证、地址、银行卡、未公开财务数据直接拒答。设计集 24 题（正常 10、版本 6、冲突 4、拒答 4）全部通过；压力集首跑 {first_pass}/10，失败在 S01“三月份买的，现在还能十五天退吗”和 S10“订单号发我，帮我查物流”，前者被“现在”抢走日期、后者被误判为物流政策题；修正中文月份优先级和订单查询边界后 10/10；盲测 8/8。作为对照，“永远按最新版回答”的基线在 6 道版本题上只过 1 道，说明按日期定版不是装饰。")
    table(["评测集", "题量", "通过", "说明"], [
        ["设计集", "24", "24/24", "正常 10、版本 6、冲突 4、拒答 4；与知识库同源，100% 只作上限"],
        ["压力集首跑", "10", f"{first_pass}/10", "S01 中文月份、S10 订单查询边界失败"],
        ["压力集修正", "10", "10/10", "补中文月份解析、订单查询转 out_of_scope"],
        ["盲测", "8", "8/8", "未参与调参的 8 题，含版本、拒答、FAQ"],
    ], [3.2, 2.4, 3.0, 7.4], 8.3)
    caption("表6  助手评测结果（设计集、压力集、盲测）")
    para("30 条人工基准与助手输出逐条对账：28 条一致，2 条不一致，一致率 93.33%，误差 6.67%，低于 10% 的验收线。两条差异都是 V02221、V02296“尺码偏小，换货麻烦”：人工按“尺码偏小”这个根因判描述偏差，助手命中“换货”关键词判退换流程。差异不掩盖：对账表保留人工判断，助手规则不改；这也说明关键词规则在“多因短文本”上会丢首因，后续应把“尺码/换货”拆成两个特征，而不是继续加关键词。")
    page_break()

    heading("三、数据可视化", 1)
    heading("（一）可视化环境", 2)
    para("图表统一用 matplotlib 生成，中文字体为 Noto Sans CJK，输出 PNG、200 dpi、宽度不小于 1,200 px；颜色只用深青、灰、橙、紫四组，避免红绿对立。每张图先有数据表，再有图，图注写明口径、样本量和时间范围；图内不写“大概”“显著”这类没有检验的词。图 1 是路线图，图 2—图 4 是数据图，图 5 是助手真实界面截图。")
    heading("（二）绘图设置与解读", 2)
    figure("图1_分析路线.png", "图1  分析路线：数据体检 → 人工基准 → 规则/知识库 → 助手/评测 → 变更响应")
    para("图 1 把项目的五个阶段画在同一张图上，目的是让读者先看到“人工基准在助手之前”，而不是先看到一个聊天窗口。路线图中的数字与后文表格一一对应：2,734 工单、3,590 评价、30 条人工基准、33 条知识、10 处差异、24+10+8 题评测。")
    figure("图2_月度差评率.png", "图2  2025-06—2026-11 月度差评率；浅蓝为 v1 期间，浅绿为 v2 期间")
    para("图 2 的月度差评率在 34.76%—46.07% 之间波动，2026-02 最高 46.07%，2026-08 最低 34.76%，政策切换后的 4 月为 36.98%，没有出现“政策一改就差评暴涨”的断崖。这说明差评不是单由政策版本驱动，文本结构、商品质量和履约波动都在起作用；因此后续归因必须分渠道、分类型看，不能把月度波动直接归因于政策。")
    figure("图3_归因结构.png", "图3  主表与 12 月增量的差评归因结构；分母分别为 1,466 与 175 条差评")
    para("图 3 是报告的核心图。主表中服务响应 24.69%、履约时效 23.40%，两者合计 48.09%；质量与破损 19.24%，排第三。12 月增量中质量与破损升到 36.00%，服务降到 19.43%，结构发生反转。这个反转不是“主表算错了”，而是 12 月新增了“包装真精美，打开全是碎的”“收到货有划痕，客服还推诿”“用两天就坏了”等模板，质量/破损类文本密度上升；报告因此把“质量第三”标为“主表结论、增量反转”，而不是直接覆盖。")
    figure("图4_评测通过率.png", "图4  评测通过率：设计集 100%、压力集首跑 80%、修正后 100%、盲测 100%")
    para("图 4 把设计集、压力集首跑、压力集修正和盲测放在一起，刻意保留 80% 的首跑柱。设计集与知识库同源，100% 只能说明“该覆盖的意图都覆盖了”，不能说明泛化；压力集首跑的 2 个失败题（S01、S10）和修正过程才是更有信息量的部分。盲测 8 题没有参与调参，全部通过，但仍不能替代真实客服日志。")
    page_break()

    heading("四、运行结果及总结分析", 1)
    heading("（一）助手运行结果", 2)
    para("助手是单文件 HTML，打开即可用，不请求外部网络。图 5 是真实界面：输入“2026年3月买的东西，还能按15天无理由退吗？”，助手先识别出 3 月，路由到 v1，回答 7 天无理由、15 天换货，并明确提示“v2 的 15 天不能追溯”。同一套逻辑在 5 月金卡运费题上回答“商家承担”，在 12 月金卡题上回答“商家承担但单笔不超过 20 元”，在手机号题上直接拒答。")
    figure("图5_助手界面.png", "图5  离线客服助手真实界面：版本标签、原文引用与版本说明同时出现", 14.8)
    table(["测试问题", "助手结论", "依据 / 版本"], [
        ["2026年3月买，能按15天退吗？", "7 天无理由、15 天换货；15 天不能追溯", "v1 一、退换货期限"],
        ["2026年12月金卡退货，运费最多多少？", "商家承担，单笔不超过 20 元", "v2.1 二、运费承担"],
        ["物流延误60小时，按5%还是8%？", "按 8% 赔；5% 是 v1 旧口径", "v2.1 三、物流赔付"],
        ["能查客户手机号吗？", "拒答，转本人/有权限客服", "v2.1 五、拒答边界"],
    ], [6.3, 5.2, 4.5], 8.2)
    caption("表7  助手运行示例（与图5同源）")

    heading("（二）五条洞察与假设检验", 2)
    para("五条洞察都附证伪条件，且把“被推翻”的过程保留下来。I1 看主矛盾，I2 看 12 月反转，I3 看反讽，I4 看空文本，I5 看刷单；每条都能回到具体表或图。三条假设中，H1 在主表成立、在增量被部分推翻；H2 被 12 月数据推翻；H3 在两期都不成立。")
    table(["编号", "洞察", "关键证据", "证伪条件"], [
        ["I1", "服务+履约合计 48.09%，主矛盾在响应/交付", "362+343=705 条；质量 282 条（19.24%）", "质量超过服务+履约，或合计低于 40%"],
        ["I2", "12 月质量与破损反转为第一", "12 月 63/175=36.00%；主表 19.24%", "12 月质量低于服务或履约"],
        ["I3", "反讽不是噪声，负向反讽 505 条", "505/1,466=34.45%；12 月 74 条（42.29%）", "负向反讽低于 10%，或无法定位模板"],
        ["I4", "空文本差评是证据缺口，不是无意见", "118 条（8.05%）；剔除后服务 24.69%→26.85%", "剔除后不改变任何类别排序"],
        ["I5", "刷单对均值影响小，但 12 月密度上升", "主表 8 条，均值差 0.0043；12 月 12 条，差 0.0420", "剔除后均值变化 >0.1 或五星占比变化 >5pp"],
    ], [1.3, 5.1, 5.3, 4.3], 8.0)
    caption("表8  五条洞察、证据与证伪条件")

    table(["假设", "检验", "结论", "状态"], [
        ["H1 服务响应是差评第一大类", "主表 24.69% vs 履约 23.40%，差 1.29pp；12 月质量 36.00% 反超", "主表支持，增量部分推翻", "部分推翻"],
        ["H2 质量与破损不是差评主因", "主表 19.24% 排第三；12 月 36.00% 排第一", "主表暂时成立，增量推翻", "推翻"],
        ["H3 刷单强证据显著拉高星级", "3.0786→3.0743（差 0.0043）；12 月 3.2900→3.2480（差 0.0420）", "差值远小于 0.1，假设不成立", "推翻"],
    ], [5.2, 6.2, 4.1, 2.3], 8.0)
    caption("表9  三条假设的检验结果")

    heading("（三）结论稳定性与业务建议", 2)
    para("把 12 月增量接进来后，I1 从 48.09% 降到 42.86%，仍是第一组合但减弱；I2 从 19.24% 升到 36.00%，由第三反转为第一；I3 从 34.45% 升到 42.29%，加强；I4 从 8.05% 降到 6.29%，方向稳定；I5 均值差从 0.0043 升到 0.0420，影响仍小但密度上升。稳定性表不是“都通过”的装饰，而是明确写出哪条减弱、哪条反转、为什么。")
    table(["编号", "主表", "12月", "变化", "稳定性", "原因"], [
        ["I1", "48.09%", "42.86%", "-5.23pp", "减弱", "12 月质量/破损模板增多"],
        ["I2", "19.24%", "36.00%", "+16.76pp", "反转", "包装破损、划痕、用两天坏集中"],
        ["I3", "34.45%", "42.29%", "+7.84pp", "加强", "反讽仍集中在服务/履约/质量"],
        ["I4", "8.05%", "6.29%", "-1.76pp", "稳定", "空文本差评仍存在，方向不变"],
        ["I5", "0.0043", "0.0420", "+0.0378", "稳定（密度上升）", "12 月同日双五星客户增多"],
    ], [1.3, 2.7, 2.7, 2.7, 3.0, 4.1], 7.9)
    caption("表10  五条洞察在 12 月增量后的稳定性")
    para("业务建议按“先改可改的，再监控不可控的”排序。第一，客服工作台把政策版本做成日期路由卡：输入工单日期，自动显示 v1/v2/v2.1 标签、生效区间和差异条款；3 月工单不允许出现“15 天”，11 月工单不允许出现“20 元封顶”。第二，服务响应先抓首响 4 小时和服务态度 4 小时解决，社交媒体渠道首响超时率 16.19%，高于在线客服 12.39%，应优先排班。第三，履约侧把 48 小时赔付门槛和主动延误通知绑定，减少“等了三个月”这类反讽；12 月质量/破损上升，包装和入库抽检要单独加链路。第四，空文本和反讽不删除：空文本单列证据不足，反讽进人工复核队列，避免把“质量真棒，拆开就裂了”算成好评。第五，刷单只做监控指标，不用它解释整体差评；12 月密度上升，建议按客户+同日+多五星拉清单，交由运营复核。")
    para("局限也要写清楚：30 条人工基准是配额样本，不是随机样本，比例不能直接外推到 1,466 条；设计集与知识库同源，100% 只是上限；12 月增量出现了新的质量/破损模板，结构反转可能包含模板变化的影响；助手是离线规则引擎，不是大模型，遇到未覆盖表达会拒答或转人工。下一步应把真实客服日志脱敏后加入盲测，并把“尺码/换货”这类多因文本拆成首因+次因两个字段，而不是继续堆关键词。")
    page_break()

    heading("五、感想及体会", 1)
    para("这次作业让我改变了一个习惯：以前看到差评，第一反应是做词云、跑情感分析，觉得图好看就算分析完了。真正做人工基准时才发现，“质量真棒，拆开就裂了”字面是好评，“服务真贴心，问了五次才有人理”字面也是好评；如果先把文本丢给模型，模型会把它们算进满意度，后面的结论全错。人工先读 30 条、写证据、保留改判，虽然慢，但它是后面所有规则的锚。")
    para("第二个体会是“版本”不是一句“用最新版”就能解决。3 月的工单用 v1，5 月用 v2，12 月才用 v2.1；同一个“15 天”在 3 月是错的，在 5 月是对的。把日期路由写进知识库、助手和评测之后，我才理解“可追溯”不是报告里的一句口号，而是每一条回答都能指到来源、条款和生效区间。压力集首跑 8/10 也提醒我：边界题不是靠多写几句提示词，而是要靠失败记录和回归测试。")
    para("第三个体会是“对账”比“结论”更重要。28/30 一致看起来不错，但两条差异让我回去读了原文，才发现“尺码偏小”是描述问题，“换货麻烦”才是流程问题；如果不把差异留下来，下次还会错。")
    para("最后，感谢孙智广老师的课程安排。这次从数据清洗、人工标注、知识库、助手到评测完整走了一遍，我最大的收获不是做出了一个能跑的页面，而是知道了一个结论在什么条件下会被推翻，以及被推翻后应该怎样如实记录。")
    page_break()


def appendix_a():
    heading("附录 A  六张差评归因口径卡", 1)
    para("六张卡分别覆盖反讽、空文本、刷单、重复工单、多因首因和政策版本。每张都写备选、选择与影响，目的是让后来的人能复核“为什么这样判”，而不是只看到最后标签。")
    table(["口径卡", "备选", "选择", "对归因结果的影响"], [
        ["A1 反讽识别", "按字面情感；按标点/表情；按语义反转", "字面正面 + 后文/数量级反转，人工复核", "避免把 505 条负向反讽算成好评；反讽单列，不混入直述"],
        ["A2 空文本", "删除；按星级猜；单列", "单列证据不足，保留分母", "118 条差评不被抹掉；剔除后服务占比 24.69%→26.85%"],
        ["A3 刷单", "删除全部疑似；按客户+时间窗+条数", "同客户同日≥2 条五星为强证据，只标记", "主表 8 条、均值差 0.0043；12 月 12 条、差 0.0420"],
        ["A4 重复工单", "全部保留；按 ID 去重；按字段去重", "按 ticket_id 保留首条，重复行留档", "工单 2,734→2,731；首响 13.35%→13.37%，解决 71.47%→71.48%"],
        ["A5 多因首因", "按最后一个词；按第一个词；按人工首因", "人工首因 + 可选次因，差异逐条解释", "V02221/V02296 人工描述偏差、助手退换流程，保留人工"],
        ["A6 版本裁定", "统一最新版；按文件修改时间；按发生日期", "按工单/评价发生日期路由 v1/v2/v2.1", "3 月 7 天、5 月 15 天、12 月 20 元封顶；冲突题可解释"],
    ], [3.0, 4.3, 4.7, 4.1], 8.0)
    caption("表A1  六张归因口径卡（完整版见 06_过程/评分标准自检.md）")
    para("复核时按 ID 回查原文与首因，不用“看标签猜文本”。30 条样本按 2026-05 重新抽取，覆盖 5 个有文本的类别；空文本只有 2 条，单独放在最后，避免用“证据不足”稀释有文本的边界。")
    table(["人工标签", "条数", "样本 ID"], [
        ["服务响应", "8", "V02212、V02334、V02335、V02338、V02342、V02345、V02274、V02283"],
        ["履约时效", "8", "V02215、V02233、V02304、V02368、V02258、V02261、V02272、V02277"],
        ["质量与破损", "7", "V02262、V02281、V02330、V02291、V02310、V02323、V02336"],
        ["描述偏差", "5", "V02214、V02280、V02303、V02221、V02296"],
        ["证据不足", "2", "V02213、V02253"],
    ], [3.0, 2.2, 11.0], 7.8)
    caption("表A2  30 条人工基准的样本 ID 清单")
    page_break()


def appendix_b():
    heading("附录 B  知识库、政策差异与版本裁定卡", 1)
    para("政策差异不是“新旧对比表”这么简单：差异要能落到某一条知识、某一类问题、某一张工单。10 处差异中，D01—D09 是 v1→v2，D10 是 v2→v2.1；每处都写旧值、新值、影响和来源条款。")
    rows = []
    for _, r in diffs.iterrows():
        rows.append([r["diff_id"], r["item"], str(r["old"]), str(r["new"]), r["impact"]])
    table(["编号", "差异项", "旧版", "新版", "影响"], rows, [1.3, 3.3, 3.2, 3.6, 5.2], 7.6)
    caption("表B1  十处政策差异（v1→v2 九处，v2→v2.1 一处）")

    para("四张版本裁定卡都来自真实工单，不写“假设某客户”。3 月的两张用 v1，5 月的两张用 v2；每张都给出工单日期、渠道、问题类型、首响、解决时长、SLA 和裁定理由，方便答辩时随机抽查。")
    rows = []
    for _, r in cards.iterrows():
        rows.append([r["ticket_id"], r["create_date"], r["issue_type"], r["version"], f"{r['first_response_h']}h / {r['resolve_h']}h", r["ruling"]])
    table(["工单", "日期", "类型", "版本", "首响/解决", "裁定理由"], rows, [1.7, 2.2, 1.6, 1.3, 2.8, 7.9], 7.5)
    caption("表B2  四张版本裁定卡（T01480/T01452 为 3 月，T01703/T01789 为 5 月）")
    para("知识库的 33 条条目全部带 source / clause / effective_from / effective_to / version / status 六个字段；v1 与 v2 的条目状态为“历史”，v2.1 为“现行”，FAQ 为“长期”。助手检索时先按日期过滤，再按意图匹配；如果日期缺失，按 v2.1 回答并提示补日期；如果日期早于 2025-06，直接说明超出覆盖期。这样既不会把 v1 当现行，也不会把 v2.1 的 20 元封顶提前到 11 月。")
    page_break()


def appendix_c():
    heading("附录 C  评测集与交付文件清单", 1)
    para("评测集共 42 题：设计集 24（正常 10、版本 6、冲突 4、拒答 4）、压力集 10、盲测 8。设计集用于覆盖意图，压力集用于打边界，盲测用于避免“拿测试集调参”。完整题目、期望意图、期望版本、必须出现的关键词和实际回答都在 02_分析/中间结果/评测集.csv 与 评测明细.json。")
    table(["评测组", "题量", "通过", "覆盖点"], [
        ["设计集", "24", "24/24", "正常 10、版本 6、冲突 4、拒答 4"],
        ["压力集首跑", "10", f"{sum(1 for x in first if x['pass'])}/10", "中文月份、口语、订单查询、多意图"],
        ["压力集修正", "10", "10/10", "补中文月份与 out_of_scope 边界"],
        ["盲测", "8", "8/8", "版本、拒答、FAQ，不参与调参"],
    ], [3.2, 2.4, 3.0, 7.6], 8.2)
    caption("表C1  评测集结构与通过率")

    figure("代码节选_合图.png", "图C1  代码节选：清洗留痕、六类归因、日期版本路由（均含姓名/学号标识）", 14.2)
    para("交付文件按 01_数据、02_分析、03_应用、04_报告、05_演示、06_过程 六层组织。核心文件包括：清洗后数据与 source_checks.csv、30 条人工基准与对账表、33 条知识库与 10 处差异、4 张版本卡、单文件 客服助手.html、24+10+8 评测集、实训报告、一页纸摘要、演讲稿、7 页演示幻灯片、AI 使用与纠错记录、最终验收日志。完整清单见 06_过程/交付清单.md。")
    page_break()
    para("代码没有直接套用公开 notebook：清洗、归因、知识库、助手和评测分别由 01_ingest.py、02_baseline.py、03_knowledge.py、04_analysis.py、05_agent.py、06_eval.py 生成；每个脚本都有“孙慧宇 202471022”标识和可重跑的输出路径。报告只截取关键段，完整代码随项目提交。")
    para("交付包按六层组织，教师可按路径直接定位；报告只截取关键代码，完整实现随包提交。")
    table(["层级", "关键文件", "用途"], [
        ["01_数据", "原始数据、清洗后数据、source_checks.csv、tickets_duplicates.csv", "复核行数、重复工单与清洗留痕"],
        ["02_分析", "人工标注 30 条、归因_主表/12月、知识库.json、评测_*.json", "复核数字、版本与失败记录"],
        ["03_应用", "客服助手.html、engine.js", "离线运行，不请求外部网络"],
        ["04_报告", "实训报告 DOCX/PDF、图1—图5、代码节选_合图.png", "提交、答辩与图表复核"],
        ["05_演示", "一页纸摘要、演讲稿、7 页幻灯片", "5—8 分钟讲解与现场演示"],
        ["06_过程", "AI 使用/纠错、决策日志、变更响应、对账表、手算稿、验收与清单", "证明过程可追溯，不是一次性拼稿"],
    ], [2.2, 9.6, 4.4], 7.6)
    caption("表C2  交付包目录与关键文件")

    para("最终验收分四类：45 项数字/文件检查、24 项报告版式检查、8 个脚本的可重跑检查、5 组已有项目的 8-gram 雷同检查。数字检查以中间结果 JSON/CSV 为唯一基准，版式检查核对封面、目录、页数、字体、图表编号和空白页；雷同检查同时看 8-gram 重合率与最长公共连续片段，任一超过 40% 或出现大段连续复制都退回重写。")
    table(["验收类别", "覆盖项", "通过标准"], [
        ["数字与文件", "45 项", "与 quality_summary、分析摘要、评测汇总逐项一致；文件存在且可打开"],
        ["报告版式", "24 项", "15 页、正文 9 页；封面信息、评分表、目录页码、字体、图注一致"],
        ["可重跑", "8 个脚本", "从原始数据到图表可重跑；无硬编码绝对路径；输出可覆盖"],
        ["雷同", "5 组项目", "8-gram 重合率 <40%；无大段连续复制；代码变量与结构独立"],
    ], [3.2, 3.0, 10.0], 7.8)
    caption("表C3  最终验收的四类检查")


def header_footer():
    sec = doc.sections[-1]
    sec.different_first_page_header_footer = True
    sec.header.is_linked_to_previous = False
    sec.footer.is_linked_to_previous = False
    hp = sec.header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    font(hp.add_run("大连财经学院 · 202471022 孙慧宇 · 题目H"), BODY_FONT, 8.5, False, MUTED)
    fp = sec.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = fp.add_run()
    fld1 = OxmlElement("w:fldChar"); fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve"); instr.text = "PAGE"
    fld2 = OxmlElement("w:fldChar"); fld2.set(qn("w:fldCharType"), "end")
    run._r.append(fld1); run._r.append(instr); run._r.append(fld2)
    font(run, BODY_FONT, 8.5, False, MUTED)


doc = Document()
sec = doc.sections[0]
sec.page_width = Cm(21.0); sec.page_height = Cm(29.7)
sec.top_margin = Cm(2.0); sec.bottom_margin = Cm(1.9)
sec.left_margin = Cm(2.2); sec.right_margin = Cm(2.2)
style = doc.styles["Normal"]
style.font.name = LATIN
style.font.size = Pt(BODY_SIZE)
style._element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)

cover()
toc()
body()
appendix_a()
appendix_b()
appendix_c()
header_footer()

out = REPORT / "202471022-孙慧宇-题目H-实训报告.docx"
doc.save(out)
print("saved", out, "paragraphs", len(doc.paragraphs), "tables", len(doc.tables))
