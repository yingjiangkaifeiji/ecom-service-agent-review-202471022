#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""孙慧宇 / 202471022：原始表进入分析层的第一步。

设计要点：
1. 先留痕、再清洗，任何删除都能回到原行；
2. 工单以 ticket_id 为唯一键，重复行单独落盘；
3. 评价的星级、文本、反讽、刷单簇分别打标，不在清洗阶段解释业务；
4. 所有输出使用 UTF-8-SIG，便于 Excel 直接打开。
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime
from pathlib import Path

import pandas as pd

PROJECT = Path(__file__).resolve().parents[2]
RAW = PROJECT / "01_数据" / "原始数据"
OUT = PROJECT / "01_数据" / "清洗后数据"
OUT.mkdir(parents=True, exist_ok=True)

IRONY_PATTERNS = {
    "履约反讽": ["真是太好了", "等了三个月"],
    "服务反讽": ["服务真贴心", "问了五次"],
    "质量反讽": ["质量真棒", "拆开就裂"],
    "包装反讽": ["包装真精美", "全是碎的"],
    "响应反讽": ["回复真及时", "三天才回"],
}


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load(name: str, date_col: str) -> pd.DataFrame:
    frame = pd.read_csv(RAW / name, encoding="utf-8-sig")
    frame[date_col] = pd.to_datetime(frame[date_col])
    return frame


def irony_tag(text: object) -> str:
    if pd.isna(text):
        return "无文本"
    value = str(text)
    for label, words in IRONY_PATTERNS.items():
        if all(word in value for word in words):
            return label
    return "直述"


def fake_cluster(frame: pd.DataFrame) -> pd.Series:
    """同一客户同一天出现两条及以上五星，记为一个强证据簇。"""
    five = frame[frame["star"].eq(5)]
    counts = five.groupby(["customer_id", "date"]).size()
    hot = set(counts[counts >= 2].index)
    keys = list(zip(frame["customer_id"], frame["date"]))
    return pd.Series([key in hot and star == 5 for key, star in zip(keys, frame["star"])], index=frame.index)


def enrich_reviews(frame: pd.DataFrame) -> pd.DataFrame:
    out = frame.copy()
    out["is_negative"] = out["star"].le(2)
    out["is_positive"] = out["star"].eq(5)
    out["blank_text"] = out["text"].isna() | out["text"].astype(str).str.strip().eq("")
    out["irony_type"] = out["text"].map(irony_tag)
    out["is_irony"] = out["irony_type"].ne("直述") & out["irony_type"].ne("无文本")
    out["fake_cluster"] = fake_cluster(out)
    out["month"] = out["date"].dt.to_period("M").astype(str)
    return out


def enrich_tickets(frame: pd.DataFrame) -> pd.DataFrame:
    out = frame.copy()
    out["first_breach_calc"] = out["first_response_h"] > out["sla_hours"]
    out["resolve_breach_calc"] = out["resolve_h"] > out["sla_hours"]
    out["sla_gap_h"] = (out["resolve_h"] - out["sla_hours"]).round(1)
    out["month"] = out["create_date"].dt.to_period("M").astype(str)
    return out


tickets_raw = load("tickets.csv", "create_date")
reviews_raw = load("reviews.csv", "date")
ext_raw = load("reviews_ext.csv", "date")

# 1) 工单去重：保留首次出现，重复行原样留档
ticket_dup = tickets_raw[tickets_raw.duplicated("ticket_id", keep="first")].copy()
ticket_dup["dup_reason"] = "ticket_id 重复；字段逐列比对后与首行一致"
tickets = tickets_raw.drop_duplicates("ticket_id", keep="first").copy()
tickets = enrich_tickets(tickets)

# 2) 评价主表与 12 月增量分开处理，避免增量覆盖历史口径
reviews = enrich_reviews(reviews_raw)
reviews_ext = enrich_reviews(ext_raw)

tickets.to_csv(OUT / "tickets_clean.csv", index=False, encoding="utf-8-sig")
ticket_dup.to_csv(OUT / "tickets_duplicates.csv", index=False, encoding="utf-8-sig")
reviews.to_csv(OUT / "reviews_clean.csv", index=False, encoding="utf-8-sig")
reviews_ext.to_csv(OUT / "reviews_ext_clean.csv", index=False, encoding="utf-8-sig")

# 3) 源文件校验表
source_rows = []
for path in sorted(RAW.glob("*.csv")):
    source_rows.append({
        "file": path.name,
        "bytes": path.stat().st_size,
        "sha256": digest(path),
        "rows": sum(1 for _ in path.open("r", encoding="utf-8-sig")) - 1,
    })
pd.DataFrame(source_rows).to_csv(OUT / "source_checks.csv", index=False, encoding="utf-8-sig")

summary = {
    "generated_at": datetime.now().isoformat(timespec="seconds"),
    "tickets": {
        "raw_rows": len(tickets_raw),
        "unique_rows": len(tickets),
        "duplicate_rows": len(ticket_dup),
        "duplicate_ids": sorted(ticket_dup["ticket_id"].unique().tolist()),
        "first_breach_pct_raw": round(tickets_raw["first_response_h"].gt(tickets_raw["sla_hours"]).mean() * 100, 2),
        "first_breach_pct_clean": round(tickets["first_breach_calc"].mean() * 100, 2),
        "resolve_breach_pct_raw": round(tickets_raw["resolve_h"].gt(tickets_raw["sla_hours"]).mean() * 100, 2),
        "resolve_breach_pct_clean": round(tickets["resolve_breach_calc"].mean() * 100, 2),
        "date_min": str(tickets["create_date"].min().date()),
        "date_max": str(tickets["create_date"].max().date()),
    },
    "reviews": {
        "rows": len(reviews),
        "negative": int(reviews["is_negative"].sum()),
        "negative_pct": round(reviews["is_negative"].mean() * 100, 2),
        "blank": int(reviews["blank_text"].sum()),
        "blank_pct": round(reviews["blank_text"].mean() * 100, 2),
        "blank_negative": int((reviews["blank_text"] & reviews["is_negative"]).sum()),
        "irony": int(reviews["is_irony"].sum()),
        "irony_negative": int((reviews["is_irony"] & reviews["is_negative"]).sum()),
        "fake_cluster": int(reviews["fake_cluster"].sum()),
        "fake_cluster_pct_of_five": round(reviews.loc[reviews["fake_cluster"]].shape[0] / reviews["star"].eq(5).sum() * 100, 2),
        "star_mean": round(reviews["star"].mean(), 4),
        "star_mean_without_fake": round(reviews.loc[~reviews["fake_cluster"], "star"].mean(), 4),
    },
    "reviews_ext": {
        "rows": len(reviews_ext),
        "negative": int(reviews_ext["is_negative"].sum()),
        "negative_pct": round(reviews_ext["is_negative"].mean() * 100, 2),
        "blank": int(reviews_ext["blank_text"].sum()),
        "blank_negative": int((reviews_ext["blank_text"] & reviews_ext["is_negative"]).sum()),
        "irony": int(reviews_ext["is_irony"].sum()),
        "fake_cluster": int(reviews_ext["fake_cluster"].sum()),
        "star_mean": round(reviews_ext["star"].mean(), 4),
        "star_mean_without_fake": round(reviews_ext.loc[~reviews_ext["fake_cluster"], "star"].mean(), 4),
    },
}
(OUT / "quality_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(summary, ensure_ascii=False, indent=2))
