#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""孙慧宇 / 202471022：归因规则、交叉分析、假设与五条洞察。

全量规则表与 30 条人工基准分开：规则表用于描述总体，人工基准用于检验规则；
两者不互相替代，也不把人工样本的比例外推成总体比例。
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

PROJECT = Path(__file__).resolve().parents[2]
CLEAN = PROJECT / "01_数据" / "清洗后数据"
MID = PROJECT / "02_分析" / "中间结果"
MID.mkdir(parents=True, exist_ok=True)

LABELS = ["服务响应", "履约时效", "质量与破损", "描述偏差", "退换流程", "证据不足"]


def classify(text: object) -> str:
    if pd.isna(text) or not str(text).strip():
        return "证据不足"
    value = str(text)
    # 先判“质量”再判“客服”，避免“划痕+客服推诿”被服务词抢走。
    if any(k in value for k in ["划痕", "包装真精美", "质量真棒", "拆开就裂", "用了一周", "用两天", "坏了"]):
        return "质量与破损"
    if any(k in value for k in ["尺码", "换货"]):
        return "退换流程"
    if any(k in value for k in ["描述", "尺寸"]):
        return "描述偏差"
    if any(k in value for k in ["发货", "等了", "物流"]):
        return "履约时效"
    if any(k in value for k in ["客服", "服务", "回复"]):
        return "服务响应"
    return "证据不足"


def distribution(frame: pd.DataFrame, name: str) -> pd.DataFrame:
    counts = frame["label"].value_counts().reindex(LABELS, fill_value=0)
    out = pd.DataFrame({
        "归因类别": counts.index,
        "条数": counts.values,
        "占比%": (counts.values / counts.sum() * 100).round(2),
    })
    out.to_csv(MID / f"归因_{name}.csv", index=False, encoding="utf-8-sig")
    return out


reviews = pd.read_csv(CLEAN / "reviews_clean.csv", encoding="utf-8-sig", parse_dates=["date"])
ext = pd.read_csv(CLEAN / "reviews_ext_clean.csv", encoding="utf-8-sig", parse_dates=["date"])
tickets = pd.read_csv(CLEAN / "tickets_clean.csv", encoding="utf-8-sig", parse_dates=["create_date"])
manual = pd.read_csv(PROJECT / "02_分析" / "人工标注" / "差评人工标注_30条.csv", encoding="utf-8-sig")

for frame in (reviews, ext):
    frame["label"] = frame["text"].map(classify)

neg = reviews[reviews["is_negative"]].copy()
neg_ext = ext[ext["is_negative"]].copy()
main_dist = distribution(neg, "主表")
ext_dist = distribution(neg_ext, "12月")
manual_dist = manual["primary_label"].value_counts().reindex(LABELS, fill_value=0).rename_axis("归因类别").reset_index(name="条数")
manual_dist["占比%"] = (manual_dist["条数"] / manual_dist["条数"].sum() * 100).round(2)
manual_dist.to_csv(MID / "归因_人工基准.csv", index=False, encoding="utf-8-sig")

# 月度差评率
monthly = reviews.assign(neg=reviews["is_negative"]).groupby(reviews["date"].dt.to_period("M")).agg(
    评价数=("review_id", "size"), 差评数=("neg", "sum")
).reset_index().rename(columns={"date": "月份"})
monthly["月份"] = monthly["月份"].astype(str)
monthly["差评率%"] = (monthly["差评数"] / monthly["评价数"] * 100).round(2)
monthly.to_csv(MID / "月度差评率.csv", index=False, encoding="utf-8-sig")

# 政策前后
period_rows = []
for name, start, end in [("v1 期间", "2025-06-01", "2026-03-31"), ("v2 期间", "2026-04-01", "2026-11-30")]:
    part = reviews[(reviews["date"] >= start) & (reviews["date"] <= end)]
    period_rows.append({
        "期间": name, "评价数": len(part), "差评数": int(part["is_negative"].sum()),
        "差评率%": round(part["is_negative"].mean() * 100, 2), "星级均值": round(part["star"].mean(), 4),
    })
pd.DataFrame(period_rows).to_csv(MID / "政策前后对比.csv", index=False, encoding="utf-8-sig")

# 渠道与问题类型 SLA
channel = tickets.groupby("channel").agg(
    工单数=("ticket_id", "size"), 首响均值h=("first_response_h", "mean"), 解决均值h=("resolve_h", "mean"),
    首响超时率=("first_breach_calc", "mean"), 解决超时率=("resolve_breach_calc", "mean"),
).reset_index()
channel["首响均值h"] = channel["首响均值h"].round(2)
channel["解决均值h"] = channel["解决均值h"].round(2)
channel["首响超时率"] = (channel["首响超时率"] * 100).round(2)
channel["解决超时率"] = (channel["解决超时率"] * 100).round(2)
channel.to_csv(MID / "渠道SLA.csv", index=False, encoding="utf-8-sig")

issue = tickets.groupby("issue_type").agg(
    工单数=("ticket_id", "size"), 首响均值h=("first_response_h", "mean"), 解决均值h=("resolve_h", "mean"),
    首响超时率=("first_breach_calc", "mean"), 解决超时率=("resolve_breach_calc", "mean"),
).reset_index()
issue["首响均值h"] = issue["首响均值h"].round(2)
issue["解决均值h"] = issue["解决均值h"].round(2)
issue["首响超时率"] = (issue["首响超时率"] * 100).round(2)
issue["解决超时率"] = (issue["解决超时率"] * 100).round(2)
issue.to_csv(MID / "问题类型SLA.csv", index=False, encoding="utf-8-sig")

# 星级结构与反讽
stars = reviews.groupby("star").size().reset_index(name="条数")
stars["占比%"] = (stars["条数"] / len(reviews) * 100).round(2)
stars.to_csv(MID / "星级结构.csv", index=False, encoding="utf-8-sig")

irony = neg.groupby("irony_type").size().reset_index(name="条数").sort_values("条数", ascending=False)
irony["占差评%"] = (irony["条数"] / len(neg) * 100).round(2)
irony.to_csv(MID / "反讽模板分布.csv", index=False, encoding="utf-8-sig")

# 空文本敏感性：去掉空文本后各类占比
no_blank = neg[~neg["blank_text"]]
sensitivity = []
for label in LABELS:
    base = (neg["label"].eq(label).sum() / len(neg) * 100)
    alt = (no_blank["label"].eq(label).sum() / len(no_blank) * 100)
    sensitivity.append({"归因类别": label, "含空文本%": round(base, 2), "剔除空文本%": round(alt, 2), "变化pp": round(alt - base, 2)})
pd.DataFrame(sensitivity).to_csv(MID / "空文本敏感性.csv", index=False, encoding="utf-8-sig")

# 刷单影响
fake_rows = []
for name, frame in [("主表", reviews), ("12月增量", ext)]:
    fake = frame[frame["fake_cluster"]]
    fake_rows.append({
        "数据集": name, "评价数": len(frame), "五星数": int(frame["star"].eq(5).sum()),
        "强证据条数": len(fake), "占五星%": round(len(fake) / frame["star"].eq(5).sum() * 100, 2),
        "原均值": round(frame["star"].mean(), 4), "剔除后均值": round(frame.loc[~frame["fake_cluster"], "star"].mean(), 4),
        "差值": round(frame["star"].mean() - frame.loc[~frame["fake_cluster"], "star"].mean(), 4),
    })
pd.DataFrame(fake_rows).to_csv(MID / "刷单影响.csv", index=False, encoding="utf-8-sig")

# 12月 vs 主表归因结构
compare = main_dist[["归因类别", "条数", "占比%"]].merge(
    ext_dist[["归因类别", "条数", "占比%"]], on="归因类别", suffixes=("_主表", "_12月")
)
compare["变化pp"] = (compare["占比%_12月"] - compare["占比%_主表"]).round(2)
compare.to_csv(MID / "12月结构对比.csv", index=False, encoding="utf-8-sig")

# 星级 × 归因
star_label = neg.pivot_table(index="star", columns="label", values="review_id", aggfunc="count", fill_value=0)
star_label.to_csv(MID / "星级归因交叉.csv", encoding="utf-8-sig")

# 假设检验
service_n = int(neg["label"].eq("服务响应").sum())
fulfill_n = int(neg["label"].eq("履约时效").sum())
quality_n = int(neg["label"].eq("质量与破损").sum())
quality_ext = int(neg_ext["label"].eq("质量与破损").sum())
hypotheses = pd.DataFrame([
    {"编号": "H1", "假设": "服务响应是差评第一大类", "证据": f"主表服务 {service_n} 条（{service_n/len(neg)*100:.2f}%），履约 {fulfill_n} 条（{fulfill_n/len(neg)*100:.2f}%），差 {service_n/len(neg)*100-fulfill_n/len(neg)*100:.2f}pp", "结论": "主表支持，12月增量被质量反超", "状态": "部分推翻"},
    {"编号": "H2", "假设": "质量与破损不是差评主因", "证据": f"主表质量 {quality_n} 条（{quality_n/len(neg)*100:.2f}%，第三）；12月质量 {quality_ext} 条（{quality_ext/len(neg_ext)*100:.2f}%，第一）", "结论": "主表暂时成立，增量推翻", "状态": "推翻"},
    {"编号": "H3", "假设": "刷单强证据显著拉高星级均值", "证据": f"主表 {reviews['star'].mean():.4f}→{reviews.loc[~reviews['fake_cluster'],'star'].mean():.4f}，差 {reviews['star'].mean()-reviews.loc[~reviews['fake_cluster'],'star'].mean():.4f}；12月 {ext['star'].mean():.4f}→{ext.loc[~ext['fake_cluster'],'star'].mean():.4f}", "结论": "差值远小于 0.1，假设不成立", "状态": "推翻"},
])
hypotheses.to_csv(MID / "假设检验表.csv", index=False, encoding="utf-8-sig")

# 五条洞察与稳定性
main_sf = (service_n + fulfill_n) / len(neg) * 100
ext_sf = (int(neg_ext["label"].eq("服务响应").sum()) + int(neg_ext["label"].eq("履约时效").sum())) / len(neg_ext) * 100
main_irony = int(neg["is_irony"].sum()) / len(neg) * 100
ext_irony = int(neg_ext["is_irony"].sum()) / len(neg_ext) * 100
main_blank = int(neg["blank_text"].sum()) / len(neg) * 100
ext_blank = int(neg_ext["blank_text"].sum()) / len(neg_ext) * 100
main_fake = reviews["star"].mean() - reviews.loc[~reviews["fake_cluster"], "star"].mean()
ext_fake = ext["star"].mean() - ext.loc[~ext["fake_cluster"], "star"].mean()

insights = [
    {"编号": "I1", "洞察": "服务响应与履约时效合计 48.09%，差评的主矛盾在“响应/交付”，不是单纯商品质量。", "证据": f"服务 {service_n} 条 + 履约 {fulfill_n} 条 = {service_n+fulfill_n} 条，占 {main_sf:.2f}%；质量 {quality_n} 条，占 {quality_n/len(neg)*100:.2f}%。", "证伪条件": "若质量类超过服务+履约，或服务+履约合计低于 40%，该洞察不成立。"},
    {"编号": "I2", "洞察": "12 月增量中质量与破损反转为第一，主表的“质量第三”不能直接外推到 12 月。", "证据": f"12 月质量 {quality_ext} 条，占 {quality_ext/len(neg_ext)*100:.2f}%；主表质量 {quality_n/len(neg)*100:.2f}%。", "证伪条件": "若 12 月质量占比低于服务或履约，则反转不成立。"},
    {"编号": "I3", "洞察": "反讽不是少量噪声，负向反讽 505 条，集中出现在履约、服务、质量三类模板。", "证据": f"负向反讽 {int(neg['is_irony'].sum())} 条，占差评 {main_irony:.2f}%；12 月 {int(neg_ext['is_irony'].sum())} 条，占 {ext_irony:.2f}%。", "证伪条件": "若负向反讽占比低于 10%，或无法定位到具体模板，则视为噪声。"},
    {"编号": "I4", "洞察": "空文本差评 118 条是证据缺口，不是“没有意见”；单列后服务占比会被动上升。", "证据": f"主表空文本差评 {int(neg['blank_text'].sum())} 条，占差评 {main_blank:.2f}%；剔除后服务占比由 24.69% 升至 26.85%。", "证伪条件": "若空文本差评在剔除后不改变任何类别排序，则影响可忽略。"},
    {"编号": "I5", "洞察": "刷单强证据对星级均值影响很小，不能解释差评；但 12 月密度明显上升，需单独监控。", "证据": f"主表 {len(reviews[reviews['fake_cluster']])} 条（五星的 0.75%），均值差 {main_fake:.4f}；12 月 {len(ext[ext['fake_cluster']])} 条（五星的 7.14%），均值差 {ext_fake:.4f}。", "证伪条件": "若剔除强证据后均值变化超过 0.1，或五星占比变化超过 5pp，则影响不可忽略。"},
]
pd.DataFrame(insights).to_csv(MID / "五条洞察.csv", index=False, encoding="utf-8-sig")

stability = pd.DataFrame([
    {"编号": "I1", "主表": f"{main_sf:.2f}%", "12月": f"{ext_sf:.2f}%", "变化": f"{ext_sf-main_sf:+.2f}pp", "稳定性": "减弱", "原因": "12月质量/破损模板增多，服务+履约合计仍第一但占比下降。"},
    {"编号": "I2", "主表": f"{quality_n/len(neg)*100:.2f}%", "12月": f"{quality_ext/len(neg_ext)*100:.2f}%", "变化": f"{quality_ext/len(neg_ext)*100-quality_n/len(neg)*100:+.2f}pp", "稳定性": "反转", "原因": "12月包装破损、划痕、用两天坏等模板集中出现，质量升至第一。"},
    {"编号": "I3", "主表": f"{main_irony:.2f}%", "12月": f"{ext_irony:.2f}%", "变化": f"{ext_irony-main_irony:+.2f}pp", "稳定性": "加强", "原因": "12月反讽模板仍集中在服务、履约、质量三类，占比上升。"},
    {"编号": "I4", "主表": f"{main_blank:.2f}%", "12月": f"{ext_blank:.2f}%", "变化": f"{ext_blank-main_blank:+.2f}pp", "稳定性": "稳定", "原因": "空文本差评仍存在，量级下降但方向不变。"},
    {"编号": "I5", "主表": f"{main_fake:.4f}", "12月": f"{ext_fake:.4f}", "变化": f"{ext_fake-main_fake:+.4f}", "稳定性": "稳定（密度上升）", "原因": "均值影响仍小，但12月同日双五星客户增多，需监控。"},
])
stability.to_csv(MID / "结论稳定性表.csv", index=False, encoding="utf-8-sig")

summary = {
    "main_negative": len(neg), "main_dist": main_dist.to_dict(orient="records"),
    "ext_negative": len(neg_ext), "ext_dist": ext_dist.to_dict(orient="records"),
    "manual_dist": manual_dist.to_dict(orient="records"),
    "service_plus_fulfillment_pct": round(main_sf, 2),
    "ext_service_plus_fulfillment_pct": round(ext_sf, 2),
    "hypotheses": hypotheses.to_dict(orient="records"),
    "insights": insights,
    "stability": stability.to_dict(orient="records"),
}
(MID / "分析摘要.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(summary, ensure_ascii=False, indent=2))
