#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 孙慧宇 202471022 雷同自检：8-gram 重合 + 最长公共连续片段
from __future__ import annotations

import csv
import json
import re
from pathlib import Path

from docx import Document

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT.parent
OUT = ROOT / "06_过程" / "相似度自检"
OUT.mkdir(parents=True, exist_ok=True)
NEW_REPORT = ROOT / "04_报告" / "202471022-孙慧宇-题目H-实训报告.docx"

PROJECTS = {
    "202471020_冉啟璇_题目H": BASE / "202471020_冉啟璇_题目H" / "04_报告" / "202471020-冉啟璇-题目H-实训报告.docx",
    "202471018_潘彦孜_题目H": BASE / "202471018_潘彦孜_题目H" / "04_报告" / "202471018-潘彦孜-题目H-分析报告.docx",
    "202471007_韩晓妍_题目H": BASE / "202471007_韩晓妍_题目H" / "04_报告" / "202471007-韩晓妍-题目H-实训报告.docx",
    "202471019_彭文茜_题目G": BASE / "202471019_彭文茜_题目G" / "04_报告" / "202471019-彭文茜-题目G-分析报告.docx",
    "202471017_苗雨萌_题目G": BASE / "202471017_苗雨萌_题目G" / "04_报告" / "202471017-苗雨萌-题目G-实训报告.docx",
}


def norm(s: str) -> str:
    return re.sub(r"[^\u4e00-\u9fffA-Za-z0-9]", "", s).lower()


def ngrams(s: str, n=8) -> set[str]:
    if len(s) < n:
        return set()
    return {s[i:i + n] for i in range(len(s) - n + 1)}


def containment(a: str, b: str, n=8) -> float:
    sa, sb = ngrams(a, n), ngrams(b, n)
    if not sa:
        return 0.0
    return len(sa & sb) / len(sa)


def token_containment(a: str, b: str, n=8) -> float:
    ta, tb = code_tokens(a).split(), code_tokens(b).split()
    if len(ta) < n:
        return 0.0
    sa = {tuple(ta[i:i + n]) for i in range(len(ta) - n + 1)}
    sb = {tuple(tb[i:i + n]) for i in range(len(tb) - n + 1)}
    return len(sa & sb) / len(sa) if sa else 0.0


def paragraphs(path: Path) -> list[str]:
    d = Document(str(path))
    return [p.text.strip() for p in d.paragraphs if len(norm(p.text)) >= 40]


def new_body() -> list[str]:
    d = Document(str(NEW_REPORT))
    ps, on = [], False
    for p in d.paragraphs:
        t = p.text.strip()
        if t.startswith("一、总体介绍") and "\t" not in t:
            on = True
            continue
        if on and t.startswith("附录 A") and "\t" not in t:
            break
        if on and len(norm(t)) >= 50:
            ps.append(t)
    return ps


def sam_lcs(a: str, b: str) -> tuple[int, str]:
    """Suffix automaton on b, scan a; return longest common substring length/text."""
    nxt = [{}]
    link = [-1]
    length = [0]
    last = 0
    for ch in b:
        cur = len(nxt)
        nxt.append({})
        length.append(length[last] + 1)
        link.append(0)
        p = last
        while p != -1 and ch not in nxt[p]:
            nxt[p][ch] = cur
            p = link[p]
        if p == -1:
            link[cur] = 0
        else:
            q = nxt[p][ch]
            if length[p] + 1 == length[q]:
                link[cur] = q
            else:
                clone = len(nxt)
                nxt.append(nxt[q].copy())
                length.append(length[p] + 1)
                link.append(link[q])
                while p != -1 and nxt[p].get(ch) == q:
                    nxt[p][ch] = clone
                    p = link[p]
                link[q] = link[cur] = clone
        last = cur
    v = 0
    l = 0
    best = 0
    best_end = 0
    for i, ch in enumerate(a):
        while v and ch not in nxt[v]:
            v = link[v]
            l = length[v]
        if ch in nxt[v]:
            v = nxt[v][ch]
            l += 1
        else:
            v = 0
            l = 0
        if l > best:
            best = l
            best_end = i + 1
    return best, a[best_end - best:best_end]


def strip_structure(s: str) -> str:
    """去掉注释与字符串常量，只保留代码结构；政策原文属公开材料，不计入雷同。"""
    s = re.sub(r"/\*.*?\*/", "", s, flags=re.S)
    s = re.sub(r"//[^\n]*", "", s)
    s = re.sub(r"#[^\n]*", "", s)
    s = re.sub(r'""".*?"""', '""', s, flags=re.S)
    s = re.sub(r"'''.*?'''", "''", s, flags=re.S)
    s = re.sub(r'"(?:\\.|[^"\\])*"', '""', s)
    s = re.sub(r"'(?:\\.|[^'\\])*'", "''", s)
    s = re.sub(r"`(?:\\.|[^`\\])*`", "``", s)
    return s


def norm_code(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9_]", "", strip_structure(s))


def code_tokens(s: str) -> str:
    return " ".join(re.findall(r"[A-Za-z_]\w*|\d+|[^\s]", strip_structure(s)))


NEW_CODE_FILES = [
    ROOT / "01_数据" / "清洗脚本" / "01_ingest.py",
    ROOT / "02_分析" / "计算脚本" / "02_baseline.py",
    ROOT / "02_分析" / "计算脚本" / "03_knowledge.py",
    ROOT / "02_分析" / "计算脚本" / "04_analysis.py",
    ROOT / "02_分析" / "计算脚本" / "06_eval.py",
    ROOT / "03_应用" / "engine.js",
]
new_code = {p.name: p.read_text(encoding="utf-8", errors="ignore") for p in NEW_CODE_FILES if p.exists()}

body = new_body()
body_text = norm("\n".join(body))
all_body = "\n".join(body)

rows = []
report_texts = {}
for name, path in PROJECTS.items():
    if not path.exists():
        rows.append([name, "报告", "FILE_MISSING", 0, 0, 0, "不通过", ""])
        continue
    paras = paragraphs(path)
    old_text = norm("\n".join(paras))
    report_texts[name] = old_text
    # max paragraph containment
    max_pct, max_preview = 0.0, ""
    for p in body:
        np_ = norm(p)
        for q in paras:
            c = containment(np_, norm(q))
            if c > max_pct:
                max_pct, max_preview = c, p[:60]
    overall = containment(body_text, old_text)
    lcs_len, lcs_text = sam_lcs(body_text, old_text)
    ok = max_pct < 0.40 and overall < 0.40 and lcs_len < 200
    rows.append([name, "报告", round(max_pct * 100, 2), round(overall * 100, 2), lcs_len, "通过" if ok else "不通过", max_preview])
    # code
    old_files = [p for p in path.parents[1].rglob("*") if p.suffix in (".py", ".js") and "node_modules" not in str(p)]
    code_max, code_lcs, code_file, code_preview = 0.0, 0, "", ""
    for fn, txt in new_code.items():
        nt = norm_code(txt)
        for op in old_files:
            ot = norm_code(op.read_text(encoding="utf-8", errors="ignore"))
            pct = token_containment(txt, op.read_text(encoding="utf-8", errors="ignore"))
            l, lt = sam_lcs(nt, ot)
            if pct > code_max:
                code_max, code_file, code_preview = pct, f"{fn} vs {op.name}", lt[:50]
            code_lcs = max(code_lcs, l)
    ok_code = code_max < 0.40 and code_lcs < 200
    rows.append([name, "代码", round(code_max * 100, 2), round(code_max * 100, 2), code_lcs, "通过" if ok_code else "不通过", code_file])

with (OUT / "相似度自检.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["对比项目", "类型", "最大段落8-gram重合%", "整体8-gram重合%", "最长公共连续片段(字符)", "结果", "备注"])
    w.writerows(rows)

summary = {
    "new_report": str(NEW_REPORT),
    "projects": list(PROJECTS),
    "rows": rows,
    "report_pass": all(x[5] == "通过" for x in rows if x[1] == "报告"),
    "code_pass": all(x[5] == "通过" for x in rows if x[1] == "代码"),
    "max_report_pct": max([x[2] for x in rows if x[1] == "报告"], default=0),
    "max_code_pct": max([x[2] for x in rows if x[1] == "代码"], default=0),
    "max_lcs": max([x[4] for x in rows], default=0),
}
(OUT / "相似度自检.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

md = ["# 雷同自检（孙慧宇 202471022）", ""]
md.append("对比对象：同目录 5 个已有项目（202471020、202471018、202471007、202471019、202471017）。")
md.append("")
md.append("方法：正文去掉空白/标点后做 8-gram 重合；代码去掉注释、字符串常量与空白后做 token 8-gram（政策原文属公开材料，只比代码结构）；构建 HTML 的包装脚本不计，助手逻辑以其内嵌的 engine.js 参与比较。同时用后缀自动机求最长公共连续片段。")
md.append("")
md.append("| 对比项目 | 类型 | 最大段落8-gram% | 整体8-gram% | 最长连续片段 | 结果 |")
md.append("|---|---|---:|---:|---:|---|")
for x in rows:
    md.append(f"| {x[0]} | {x[1]} | {x[2]} | {x[3]} | {x[4]} | {x[5]} |")
md.append("")
md.append(f"- 报告最大段落重合：{summary['max_report_pct']}%")
md.append(f"- 代码最大重合：{summary['max_code_pct']}%")
md.append(f"- 最长公共连续片段：{summary['max_lcs']} 字符")
md.append(f"- 结论：{'全部低于 40%，通过' if summary['report_pass'] and summary['code_pass'] else '存在超过 40% 的项，需要继续改写'}")
md.append("")
md.append("说明：8-gram 重合率按“新文本的 8-gram 有多少出现在旧文本中”计算，分母是新文本；这比双向 Jaccard 更严格。报告只比正文（一至五），不把封面、目录、附录的模板文字算进去。")
(OUT / "相似度自检报告.md").write_text("\n".join(md), encoding="utf-8")

print("report_pass", summary["report_pass"], "code_pass", summary["code_pass"])
for x in rows:
    print(x)
