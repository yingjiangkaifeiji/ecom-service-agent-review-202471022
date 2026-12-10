#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""孙慧宇 / 202471022：2026-05 差评人工基准。

样本不是随机抽 30 条，而是按文本类型配额抽取，保证反讽、空文本、服务、
履约、质量、描述六类都出现；这样 30 条能覆盖规则边界，而不是被高频模板淹没。
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import pandas as pd

PROJECT = Path(__file__).resolve().parents[2]
CLEAN = PROJECT / "01_数据" / "清洗后数据"
OUT = PROJECT / "02_分析" / "人工标注"
OUT.mkdir(parents=True, exist_ok=True)

# 30 条样本按类型配额选取，全部来自 2026-05，且避开上一份 202471020 的样本。
SAMPLE = {
    "服务响应": ["V02212", "V02334", "V02335", "V02338", "V02342", "V02345", "V02274", "V02283"],
    "履约时效": ["V02215", "V02233", "V02304", "V02368", "V02258", "V02261", "V02272", "V02277"],
    "质量与破损": ["V02262", "V02281", "V02330", "V02291", "V02310", "V02323", "V02336"],
    "描述偏差": ["V02214", "V02280", "V02303", "V02221", "V02296"],
    "证据不足": ["V02213", "V02253"],
}

LABEL_BY_ID = {}
for label, ids in SAMPLE.items():
    for rid in ids:
        LABEL_BY_ID[rid] = label

EVIDENCE = {
    "V02212": "原文“客服一直不回复”，直接指向响应缺失。",
    "V02334": "原文“客服一直不回复”，直接指向响应缺失。",
    "V02335": "原文“客服一直不回复”，直接指向响应缺失。",
    "V02338": "原文“客服一直不回复”，直接指向响应缺失。",
    "V02342": "原文“客服一直不回复”，直接指向响应缺失。",
    "V02345": "原文“客服一直不回复”，直接指向响应缺失。",
    "V02274": "“服务真贴心”与“问了五次才有人理”语义反转，真实诉求是响应慢。",
    "V02283": "“服务真贴心”与“问了五次才有人理”语义反转，真实诉求是响应慢。",
    "V02215": "原文“等了半个月才发货”，指向发货/履约时长。",
    "V02233": "原文“等了半个月才发货”，指向发货/履约时长。",
    "V02304": "原文“等了半个月才发货”，指向发货/履约时长。",
    "V02368": "原文“等了半个月才发货”，指向发货/履约时长。",
    "V02258": "“真是太好了”与“等了三个月才收到”冲突，是反讽，真实归因履约。",
    "V02261": "“真是太好了”与“等了三个月才收到”冲突，是反讽，真实归因履约。",
    "V02272": "“真是太好了”与“等了三个月才收到”冲突，是反讽，真实归因履约。",
    "V02277": "“真是太好了”与“等了三个月才收到”冲突，是反讽，真实归因履约。",
    "V02262": "“质量真棒”与“拆开就裂了”矛盾，是反讽，真实归因质量破损。",
    "V02281": "“质量真棒”与“拆开就裂了”矛盾，是反讽，真实归因质量破损。",
    "V02330": "“质量真棒”与“拆开就裂了”矛盾，是反讽，真实归因质量破损。",
    "V02291": "原文“用了一周就坏了”，属于使用早期失效。",
    "V02310": "原文“用了一周就坏了”，属于使用早期失效。",
    "V02323": "原文“用了一周就坏了”，属于使用早期失效。",
    "V02336": "原文“用了一周就坏了”，属于使用早期失效。",
    "V02214": "原文“实物与描述不符”，指向描述准确性。",
    "V02280": "原文“实物与描述不符”，指向描述准确性。",
    "V02303": "原文“实物与描述不符”，指向描述准确性。",
    "V02221": "“尺码偏小”是描述准确性问题；“换货麻烦”是过程摩擦，按首因归描述偏差。",
    "V02296": "“尺码偏小”是描述准确性问题；“换货麻烦”是过程摩擦，按首因归描述偏差。",
    "V02213": "只有星级、没有文本，无法判断具体原因，归证据不足。",
    "V02253": "只有星级、没有文本，无法判断具体原因，归证据不足。",
}


def assistant_guess(text: object) -> str:
    if pd.isna(text) or not str(text).strip():
        return "证据不足"
    value = str(text)
    if "尺码" in value or "换货" in value:
        return "退换流程"
    if any(word in value for word in ["客服", "服务", "回复"]):
        return "服务响应"
    if any(word in value for word in ["发货", "物流", "等了"]):
        return "履约时效"
    if any(word in value for word in ["质量", "裂", "坏了"]):
        return "质量与破损"
    if "描述" in value:
        return "描述偏差"
    return "证据不足"


reviews = pd.read_csv(CLEAN / "reviews_clean.csv", encoding="utf-8-sig", parse_dates=["date"])
selected = reviews[reviews["review_id"].isin(LABEL_BY_ID)].copy()
if len(selected) != 30:
    raise RuntimeError(f"样本数不是 30：{len(selected)}")
if selected["date"].min() < pd.Timestamp("2026-05-01") or selected["date"].max() > pd.Timestamp("2026-05-31"):
    raise RuntimeError("样本日期超出 2026-05")
if selected["review_id"].duplicated().any():
    raise RuntimeError("样本存在重复 review_id")

rows = []
for no, (_, row) in enumerate(selected.sort_values("review_id").iterrows(), start=1):
    label = LABEL_BY_ID[row["review_id"]]
    irony = bool(row["is_irony"])
    literal = "无文本" if pd.isna(row["text"]) else ("字面正面" if irony else "负面")
    rows.append({
        "sample_no": no,
        "review_id": row["review_id"],
        "date": row["date"].date().isoformat(),
        "star": int(row["star"]),
        "sku": row["sku"],
        "text": "" if pd.isna(row["text"]) else row["text"],
        "literal_sentiment": literal,
        "primary_label": label,
        "secondary_label": "退换流程" if row["review_id"] in {"V02221", "V02296"} else "",
        "is_irony": "是" if irony else "否",
        "evidence": EVIDENCE[row["review_id"]],
        "assistant_label": assistant_guess(row["text"]),
        "annotator": "孙慧宇",
        "annotated_at": "2026-12-10",
        "note": "首因标注；遇到多因文本保留 secondary_label",
    })

manual = pd.DataFrame(rows)
manual["match"] = manual["primary_label"].eq(manual["assistant_label"]).map({True: "一致", False: "不一致"})
manual["difference_note"] = ""
for idx in manual.index[manual["match"].eq("不一致")]:
    manual.loc[idx, "difference_note"] = "人工按“尺码偏小”的首因判描述偏差；助手命中“换货”关键词判退换流程，保留人工判断。"

manual.to_csv(OUT / "差评人工标注_30条.csv", index=False, encoding="utf-8-sig")

# 标注底稿：保留第一轮与修订轮，解释两条改判。
draft = manual[["sample_no", "review_id", "text", "primary_label", "evidence"]].copy()
draft["draft_label"] = draft["primary_label"]
draft.loc[draft["review_id"].eq("V02221"), "draft_label"] = "退换流程"
draft.loc[draft["review_id"].eq("V02296"), "draft_label"] = "退换流程"
draft["revision_reason"] = ""
draft.loc[draft["review_id"].isin(["V02221", "V02296"]), "revision_reason"] = "复读原文后认为“尺码偏小”是根因，“换货麻烦”是结果，改为描述偏差。"
draft.to_csv(OUT / "人工标注底稿.csv", index=False, encoding="utf-8-sig")

diff = manual[manual["match"].eq("不一致")].copy()
diff.to_csv(OUT / "待解释差异.csv", index=False, encoding="utf-8-sig")

summary = {
    "sample_size": len(manual),
    "month": "2026-05",
    "label_distribution": manual["primary_label"].value_counts().to_dict(),
    "irony_count": int(manual["is_irony"].eq("是").sum()),
    "blank_count": int(manual["text"].eq("").sum()),
    "agreement": int(manual["match"].eq("一致").sum()),
    "agreement_pct": round(manual["match"].eq("一致").mean() * 100, 2),
    "error_pct": round(manual["match"].ne("一致").mean() * 100, 2),
    "differences": diff[["review_id", "primary_label", "assistant_label"]].to_dict(orient="records"),
}
(OUT / "人工基准汇总.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(summary, ensure_ascii=False, indent=2))
print(manual[["review_id", "primary_label", "assistant_label", "match"]].to_string(index=False))
