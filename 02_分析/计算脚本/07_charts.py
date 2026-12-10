#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""孙慧宇 / 202471022：报告图表（图1—图4；图5为助手截图）。"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib import font_manager

PROJECT = Path(__file__).resolve().parents[2]
MID = PROJECT / "02_分析" / "中间结果"
FIG = PROJECT / "04_报告" / "图表"
FIG.mkdir(parents=True, exist_ok=True)

font_path = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
font_manager.fontManager.addfont(font_path)
plt.rcParams["font.family"] = "Noto Sans CJK SC"
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.dpi"] = 200

INK = "#1f2937"
MUTED = "#667085"
TEAL = "#0b6b5b"
TEAL2 = "#5aa99a"
ORANGE = "#c26a2e"
GRID = "#e5eaf0"


def save(fig, name):
    fig.savefig(FIG / name, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(name)


# 图1：五步分析路线
fig, ax = plt.subplots(figsize=(8.6, 2.8))
ax.set_xlim(0, 10); ax.set_ylim(0, 3); ax.axis("off")
steps = [
    ("① 数据体检", "2,734 工单 / 3,590 评价\n重复、空文本、反讽、刷单"),
    ("② 人工基准", "2026-05 抽 30 条差评\n六类归因 + 证据"),
    ("③ 规则与知识库", "6 张口径卡 / 33 条知识\n10 处政策差异"),
    ("④ 助手与评测", "24 题设计集 + 10 压力\n8 题盲测"),
    ("⑤ 变更响应", "v2.1 / 12 月增量\n结论稳定性"),
]
for i, (title, body) in enumerate(steps):
    x = 0.35 + i * 1.92
    box = FancyBboxPatch((x, 0.65), 1.62, 1.62, boxstyle="round,pad=0.05,rounding_size=0.08",
                         linewidth=1.1, edgecolor=TEAL if i < 4 else ORANGE,
                         facecolor="#eef7f4" if i < 4 else "#fdf1e8")
    ax.add_patch(box)
    ax.text(x + 0.81, 1.94, title, ha="center", va="center", fontsize=10.5, weight="bold", color=INK)
    ax.text(x + 0.81, 1.22, body, ha="center", va="center", fontsize=7.2, color=MUTED, linespacing=1.5)
    if i < 4:
        ax.add_patch(FancyArrowPatch((x + 1.66, 1.45), (x + 1.90, 1.45), arrowstyle="-|>", mutation_scale=9, color="#98a2b3", linewidth=1))
ax.text(0.05, 0.18, "图1  分析路线：先定数据质量，再定人工基准，最后才做助手与评测", fontsize=8, color=MUTED)
save(fig, "图1_分析路线.png")

# 图2：月度差评率与政策窗口
monthly = pd.read_csv(MID / "月度差评率.csv", encoding="utf-8-sig")
fig, ax = plt.subplots(figsize=(8.6, 3.1))
x = range(len(monthly))
ax.axvspan(-0.5, 9.5, color="#eef4fb", zorder=0)
ax.axvspan(9.5, 17.5, color="#eef7f4", zorder=0)
ax.plot(x, monthly["差评率%"], marker="o", markersize=4, color=TEAL, linewidth=2, zorder=3)
ax.axhline(monthly["差评率%"].mean(), color=ORANGE, linewidth=1, linestyle="--", label=f"均值 {monthly['差评率%'].mean():.2f}%")
ax.set_xticks(list(x))
ax.set_xticklabels(monthly["月份"], rotation=45, ha="right", fontsize=8)
ax.set_ylabel("差评率（%）")
ax.set_ylim(30, 50)
ax.grid(axis="y", color=GRID)
ax.legend(frameon=False, fontsize=8, loc="upper right")
ax.text(4.5, 47.8, "v1 政策", ha="center", fontsize=8, color="#3b6ea8")
ax.text(13.5, 47.8, "v2 政策", ha="center", fontsize=8, color=TEAL)
ax.set_title("2025-06—2026-11 月度差评率：政策切换前后没有出现断崖", fontsize=11, loc="left")
save(fig, "图2_月度差评率.png")

# 图3：主表 vs 12月归因结构
main_dist = pd.read_csv(MID / "归因_主表.csv", encoding="utf-8-sig")
ext_dist = pd.read_csv(MID / "归因_12月.csv", encoding="utf-8-sig")
labels = main_dist["归因类别"].tolist()
main_vals = main_dist["占比%"].tolist()
ext_vals = ext_dist.set_index("归因类别").reindex(labels)["占比%"].fillna(0).tolist()
fig, ax = plt.subplots(figsize=(8.6, 3.5))
y = range(len(labels))
h = 0.36
ax.barh([i + h/2 for i in y], main_vals, height=h, color=TEAL, label="主表 1,466 条差评")
ax.barh([i - h/2 for i in y], ext_vals, height=h, color=ORANGE, label="12 月增量 175 条差评")
for i, v in enumerate(main_vals):
    ax.text(v + 0.4, i + h/2, f"{v:.2f}%", va="center", fontsize=8, color=TEAL)
for i, v in enumerate(ext_vals):
    ax.text(v + 0.4, i - h/2, f"{v:.2f}%", va="center", fontsize=8, color=ORANGE)
ax.set_yticks(list(y)); ax.set_yticklabels(labels, fontsize=9)
ax.set_xlabel("占该数据集差评的百分比（%）")
ax.set_xlim(0, 42)
ax.grid(axis="x", color=GRID)
ax.legend(frameon=False, fontsize=8, loc="lower right")
ax.set_title("差评真实归因：12 月质量与破损反转为第一", fontsize=11, loc="left")
save(fig, "图3_归因结构.png")

# 图4：评测通过率
summary = json.loads((MID / "评测汇总.json").read_text(encoding="utf-8"))
first = json.loads((MID / "评测_压力首跑.json").read_text(encoding="utf-8"))
first_pass = sum(1 for x in first if x["pass"])
groups = ["设计集\n24题", "压力集首跑\n10题", "压力集修正\n10题", "盲测\n8题"]
vals = [summary["design"]["pass"] / summary["design"]["total"] * 100,
        first_pass / 10 * 100,
        summary["stress"]["pass"] / summary["stress"]["total"] * 100,
        summary["blind"]["pass"] / summary["blind"]["total"] * 100]
colors = [TEAL, "#b9c3cf", TEAL2, "#7c5cbf"]
fig, ax = plt.subplots(figsize=(8.6, 3.2))
bars = ax.bar(groups, vals, color=colors, width=0.55)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width()/2, v + 1.5, f"{v:.1f}%", ha="center", fontsize=10, weight="bold", color=INK)
ax.set_ylim(0, 120); ax.set_ylabel("通过率（%）")
ax.grid(axis="y", color=GRID)
ax.set_title("评测通过率：设计集是上限，压力集首跑暴露 2 个边界问题", fontsize=11, loc="left")
save(fig, "图4_评测通过率.png")
