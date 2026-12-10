#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 孙慧宇 202471022 最终验收：45 项数字/文件 + 24 项报告版式
from __future__ import annotations

import csv
import json
import re
from pathlib import Path

import pandas as pd

from docx import Document
from docx.oxml.ns import qn
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[2]
MID = ROOT / "02_分析" / "中间结果"
OUT = ROOT / "06_过程" / "最终验收"
OUT.mkdir(parents=True, exist_ok=True)
REPORT = ROOT / "04_报告" / "202471022-孙慧宇-题目H-实训报告"
DOCX = REPORT.with_suffix(".docx")
PDF = REPORT.with_suffix(".pdf")

q = json.loads((ROOT / "01_数据" / "清洗后数据" / "quality_summary.json").read_text(encoding="utf-8"))
a = json.loads((MID / "分析摘要.json").read_text(encoding="utf-8"))
m = json.loads((ROOT / "02_分析" / "人工标注" / "人工基准汇总.json").read_text(encoding="utf-8"))
kb = json.loads((MID / "知识库摘要.json").read_text(encoding="utf-8"))
ev = json.loads((MID / "评测汇总.json").read_text(encoding="utf-8"))
first = json.loads((MID / "评测_压力首跑.json").read_text(encoding="utf-8"))
baseline = json.loads((MID / "评测_最新版基线.json").read_text(encoding="utf-8"))
fake = pd.read_csv(MID / "刷单影响.csv", encoding="utf-8-sig")
ext_fake_pct = float(fake[fake["数据集"].astype(str).str.contains("12")]["占五星%"].iloc[0])
reader = PdfReader(str(PDF))
pdf_pages = len(reader.pages)

rows = []

def add(cat, name, actual, expected, tol=0.0):
    if isinstance(expected, (int, float)) and not isinstance(expected, bool):
        ok = abs(float(actual) - float(expected)) <= tol
    else:
        ok = str(actual) == str(expected)
    rows.append([cat, name, actual, expected, "通过" if ok else "不通过"])

# 45 项数字/文件
t, r, e = q["tickets"], q["reviews"], q["reviews_ext"]
add("工单", "原始工单行数", t["raw_rows"], 2734)
add("工单", "去重后工单行数", t["unique_rows"], 2731)
add("工单", "重复工单数", t["duplicate_rows"], 3)
add("工单", "首响超时率-原始%", t["first_breach_pct_raw"], 13.35, 0.01)
add("工单", "首响超时率-清洗%", t["first_breach_pct_clean"], 13.37, 0.01)
add("工单", "解决超时率-原始%", t["resolve_breach_pct_raw"], 71.47, 0.01)
add("工单", "解决超时率-清洗%", t["resolve_breach_pct_clean"], 71.48, 0.01)
add("评价主表", "评价条数", r["rows"], 3590)
add("评价主表", "差评条数", r["negative"], 1466)
add("评价主表", "差评率%", r["negative_pct"], 40.84, 0.01)
add("评价主表", "空文本条数", r["blank"], 287)
add("评价主表", "空文本占比%", r["blank_pct"], 7.99, 0.01)
add("评价主表", "空文本中差评", r["blank_negative"], 118)
add("评价主表", "反讽条数", r["irony"], 624)
add("评价主表", "反讽中差评", r["irony_negative"], 505)
add("评价主表", "刷单强证据", r["fake_cluster"], 8)
add("评价主表", "刷单占五星%", r["fake_cluster_pct_of_five"], 0.75, 0.01)
add("评价主表", "星级均值", r["star_mean"], 3.0786, 0.0001)
add("评价主表", "剔除强证据均值", r["star_mean_without_fake"], 3.0743, 0.0001)
add("12月增量", "增量条数", e["rows"], 500)
add("12月增量", "差评条数", e["negative"], 175)
add("12月增量", "差评率%", e["negative_pct"], 35.0, 0.01)
add("12月增量", "空文本条数", e["blank"], 26)
add("12月增量", "刷单强证据", e["fake_cluster"], 12)
add("12月增量", "刷单占五星%", ext_fake_pct, 7.14, 0.01)
add("归因", "主表服务+履约%", a["service_plus_fulfillment_pct"], 48.09, 0.01)
add("归因", "12月服务+履约%", a["ext_service_plus_fulfillment_pct"], 42.86, 0.01)
add("归因", "主表质量与破损%", next(x["占比%"] for x in a["main_dist"] if x["归因类别"] == "质量与破损"), 19.24, 0.01)
add("归因", "12月质量与破损%", next(x["占比%"] for x in a["ext_dist"] if x["归因类别"] == "质量与破损"), 36.0, 0.01)
add("人工基准", "样本量", m["sample_size"], 30)
add("人工基准", "一致条数", m["agreement"], 28)
add("人工基准", "一致率%", m["agreement_pct"], 93.33, 0.01)
add("知识库", "知识条目总数", kb["entry_count"], 33)
add("知识库", "v1条数", kb["by_version"]["v1"], 8)
add("知识库", "v2条数", kb["by_version"]["v2"], 9)
add("知识库", "v2.1条数", kb["by_version"]["v2.1"], 11)
add("知识库", "FAQ条数", kb["by_version"]["FAQ"], 5)
add("知识库", "政策差异数", kb["diff_count"], 10)
add("知识库", "版本裁定卡", kb["card_count"], 4)
add("评测", "设计集通过", ev["design"]["pass"], 24)
add("评测", "设计集总数", ev["design"]["total"], 24)
add("评测", "压力集首跑通过", sum(1 for x in first if x["pass"]), 8)
add("评测", "压力集修正通过", ev["stress"]["pass"], 10)
add("评测", "盲测通过", ev["blind"]["pass"], 8)
add("评测", "最新版基线通过", sum(1 for x in baseline if x["pass"]), 1)

with (OUT / "最终验收结果.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["类别", "检查项", "实际", "期望", "结果"])
    w.writerows(rows)

# ---------------- 24 项报告版式 ----------------
fmt = []
def fadd(name, actual, expected):
    if isinstance(expected, bool):
        ok = bool(actual) == expected
    elif isinstance(expected, (int, float)):
        ok = abs(float(actual) - float(expected)) < 1e-9
    else:
        ok = str(actual) == str(expected)
    fmt.append([name, actual, expected, "通过" if ok else "不通过"])

doc = Document(str(DOCX))
all_text = "\n".join(p.text for p in doc.paragraphs)
for tb in doc.tables:
    for row in tb.rows:
        for c in row.cells:
            all_text += "\n" + c.text

# 章节起始页
head_map = {
    "一、总体介绍": "一、总体介绍", "二、数据分析": "二、数据分析", "三、数据可视化": "三、数据可视化",
    "四、运行结果及总结分析": "四、运行结果及总结分析", "五、感想及体会": "五、感想及体会",
    "附录 A": "附录 A", "附录 B": "附录 B", "附录 C": "附录 C",
}
starts = {}
for i, page in enumerate(reader.pages, 1):
    if i == 2:
        continue
    txt = page.extract_text() or ""
    for key, needle in head_map.items():
        if needle in txt and key not in starts:
            starts[key] = i
body_pages = starts.get("附录 A", 0) - starts.get("一、总体介绍", 0)

fadd("实训报告 DOCX 存在", DOCX.exists(), True)
fadd("实训报告 PDF 存在", PDF.exists(), True)
fadd("PDF 页数", pdf_pages, 15)
fadd("正文页数", body_pages, 9)
fadd("章节起始页-一", starts.get("一、总体介绍"), 3)
fadd("章节起始页-二", starts.get("二、数据分析"), 4)
fadd("章节起始页-三", starts.get("三、数据可视化"), 7)
fadd("章节起始页-四", starts.get("四、运行结果及总结分析"), 9)
fadd("章节起始页-五", starts.get("五、感想及体会"), 11)
fadd("章节起始页-附录A", starts.get("附录 A"), 12)
fadd("章节起始页-附录B", starts.get("附录 B"), 13)
fadd("章节起始页-附录C", starts.get("附录 C"), 14)

# 标题与正文字体
title_p = next(p for p in doc.paragraphs if p.text.strip() == "题目 H：电商客服智能体与差评归因助手")
title_run = title_p.runs[0]
h1_p = next(p for p in doc.paragraphs if p.text.strip() == "一、总体介绍")
h1_run = h1_p.runs[0]
body_p = next(p for p in doc.paragraphs if p.text.strip().startswith("2026 年，云集市的售后规则在 4 月"))
body_run = body_p.runs[0]

fadd("文章标题字号pt", round(title_run.font.size.pt, 1), 22.0)
fadd("一级标题 14pt/加粗/黑体", f"{round(h1_run.font.size.pt,1)}/{h1_run.bold}/{h1_run._element.get_or_add_rPr().rFonts.get(qn('w:eastAsia'))}", "14.0/True/黑体")
fadd("正文 12pt/宋体", f"{round(body_run.font.size.pt,1)}/{body_run._element.get_or_add_rPr().rFonts.get(qn('w:eastAsia'))}", "12.0/宋体")

# 封面信息
cover_text = "\n".join(c.text for row in doc.tables[0].rows for c in row.cells)
fadd("封面姓名与学号", f"孙慧宇/{'202471022' in cover_text}", "孙慧宇/True")
fadd("封面班级与教师", f"{'24级电商（商务智能方向）班' in cover_text}/{'孙智广' in cover_text}", "True/True")

# 评分表白底黑框
score_tbl = doc.tables[1]
white_ok = True
black_border_ok = True
for row in score_tbl.rows:
    for cell in row.cells:
        tcPr = cell._tc.tcPr
        shd = tcPr.find(qn("w:shd")) if tcPr is not None else None
        if shd is not None and shd.get(qn("w:fill")) not in (None, "FFFFFF", "auto"):
            white_ok = False
        borders = tcPr.find(qn("w:tcBorders")) if tcPr is not None else None
        if borders is None:
            black_border_ok = False
            continue
        for edge in ("top", "left", "bottom", "right"):
            el = borders.find(qn(f"w:{edge}"))
            if el is None or el.get(qn("w:color")) != "000000":
                black_border_ok = False
fadd("评分表白底且黑框", f"{white_ok}/{black_border_ok}", "True/True")

# 目录页码
toc_nums = []
started = False
for p in doc.paragraphs:
    if p.text.strip() == "目  录":
        started = True
        continue
    if started and p.text.strip().startswith("说明："):
        break
    if started:
        mm = re.search(r"(\d+)\s*$", p.text.strip())
        if mm:
            toc_nums.append(mm.group(1))
fadd("目录页码", "/".join(toc_nums), "3/4/7/9/11/12/13/14")

# 感想字数
reflection = ""
flag = False
for p in doc.paragraphs:
    if p.text.strip() == "五、感想及体会":
        flag = True
        continue
    if flag and p.text.strip().startswith("附录 A"):
        break
    if flag:
        reflection += p.text
ref_chars = len(re.findall(r"[\u4e00-\u9fff]", reflection))
fadd("感想汉字数 300-500", f"{ref_chars}/{'OK' if 300 <= ref_chars <= 500 else 'BAD'}", f"{ref_chars}/OK")

# 图与图注
figs = ["图1_分析路线.png", "图2_月度差评率.png", "图3_归因结构.png", "图4_评测通过率.png", "图5_助手界面.png"]
fadd("图1-图5文件齐全", all((ROOT / "04_报告" / "图表" / x).exists() for x in figs), True)
cap_need = ["图1 分析路线", "图2 2025-06", "图3 主表与 12 月增量", "图4 评测通过率", "图5 离线客服助手真实界面"]
fadd("图1-图5图注", all(x in re.sub(r"\s+", " ", all_text) for x in cap_need), True)

# 封面无页眉页脚 / 正文页眉页脚
sec = doc.sections[-1]
cover_no = sec.different_first_page_header_footer and not sec.first_page_header.paragraphs[0].text.strip()
fadd("封面无页眉页脚", cover_no, True)
header_text = sec.header.paragraphs[0].text
footer_xml = sec.footer._element.xml
footer_ok = "PAGE" in footer_xml and "202471022" in header_text and "孙慧宇" in header_text
fadd("页眉页脚与页码字段", footer_ok, True)

with (OUT / "实训报告版式验收.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["检查项", "实际", "期望", "结果"])
    w.writerows(fmt)

summary = {
    "numeric": {"total": len(rows), "passed": sum(1 for x in rows if x[-1] == "通过"), "failed": [x for x in rows if x[-1] != "通过"]},
    "format": {"total": len(fmt), "passed": sum(1 for x in fmt if x[-1] == "通过"), "failed": [x for x in fmt if x[-1] != "通过"]},
    "starts": starts,
    "pdf_pages": pdf_pages,
    "body_pages": body_pages,
    "reflection_chars": ref_chars,
}
(OUT / "最终验收结果.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
(OUT / "实训报告版式验收.json").write_text(json.dumps({"checks": fmt, "starts": starts}, ensure_ascii=False, indent=2), encoding="utf-8")

md = ["# 最终验收（孙慧宇 202471022）", ""]
md.append(f"- 数字/文件检查：{summary['numeric']['passed']}/{len(rows)} 通过")
md.append(f"- 报告版式检查：{summary['format']['passed']}/{len(fmt)} 通过")
md.append(f"- PDF 页数：{pdf_pages}；正文页数：{body_pages}；感想汉字数：{ref_chars}")
md.append(f"- 章节起始页：{starts}")
md.append("")
if summary["numeric"]["failed"] or summary["format"]["failed"]:
    md.append("## 未通过项")
    for x in summary["numeric"]["failed"] + summary["format"]["failed"]:
        md.append(f"- {x}")
else:
    md.append("## 结论")
    md.append("全部通过。")
(OUT / "最终验收报告.md").write_text("\n".join(md), encoding="utf-8")

print(json.dumps(summary, ensure_ascii=False, indent=2))
