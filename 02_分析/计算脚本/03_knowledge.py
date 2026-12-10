#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""孙慧宇 / 202471022：政策知识库、政策差异表与版本裁定卡。

知识条目不是“把政策整段塞进去”，而是拆成可回答单一意图的最小单元；
每条都带来源、条款、生效区间、版本状态和原文引句，方便回答时回溯。
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

PROJECT = Path(__file__).resolve().parents[2]
MID = PROJECT / "02_分析" / "中间结果"
MID.mkdir(parents=True, exist_ok=True)

V1 = ("2025-06-01", "2026-03-31", "v1", "历史")
V2 = ("2026-04-01", "2026-11-30", "v2", "历史")
V21 = ("2026-12-01", "2099-12-31", "v2.1", "现行")
FAQ = ("2025-06-01", "2099-12-31", "FAQ", "长期")


def item(code, intent, question, answer, quote, source, clause, span, keywords):
    start, end, version, status = span
    return {
        "code": code,
        "intent": intent,
        "question": question,
        "answer": answer,
        "quote": quote,
        "source": source,
        "clause": clause,
        "effective_from": start,
        "effective_to": end,
        "version": version,
        "status": status,
        "keywords": keywords,
    }


policy_v1 = "售后政策_v1_2025-06.docx"
policy_v2 = "售后政策_v2_2026-04.docx"
policy_v21 = "售后政策_v2.1_2026-12.docx"
faq_doc = "商品FAQ.docx"

entries = [
    item("V1-01", "return", "2026年3月买的东西还能无理由退吗？", "签收后 7 天内可以无理由退货；换货期限为 15 天。", "签收后 7 天内可无理由退货，15 天内可换货。", policy_v1, "一、退换货期限", V1, ["退货", "7天", "无理由", "3月"]),
    item("V1-02", "exchange", "2026年3月可以换货多久？", "签收后 15 天内可以换货。", "签收后 7 天内可无理由退货，15 天内可换货。", policy_v1, "一、退换货期限", V1, ["换货", "15天"]),
    item("V1-03", "custom", "定制商品能无理由退吗？", "定制类商品不支持无理由退货。", "定制类商品不支持无理由退货。", policy_v1, "一、退换货期限", V1, ["定制", "无理由"]),
    item("V1-04", "freight_quality", "2026年3月质量问题退货运费谁承担？", "质量问题由商家承担运费。", "质量问题由商家承担运费。", policy_v1, "二、运费承担", V1, ["质量", "运费", "商家"]),
    item("V1-05", "freight_general", "2026年3月非质量问题退货运费谁承担？", "非质量问题由客户承担运费。", "非质量问题由客户承担运费。", policy_v1, "二、运费承担", V1, ["非质量", "运费", "客户"]),
    item("V1-06", "logistics", "2026年3月物流延误怎么赔？", "物流延误超过 72 小时，赔付订单金额的 5%。", "物流延误超过 72 小时，赔付订单金额的 5%。", policy_v1, "三、物流赔付", V1, ["物流", "延误", "72小时", "5%"]),
    item("V1-07", "first_response", "2026年3月客服多久必须首次响应？", "首次响应不超过 12 小时。", "首次响应不超过 12 小时；质量问题工单 24 小时内解决。", policy_v1, "四、客服 SLA", V1, ["首响", "12小时", "响应"]),
    item("V1-08", "resolve", "2026年3月质量问题多久解决？", "质量问题工单 24 小时内解决。", "首次响应不超过 12 小时；质量问题工单 24 小时内解决。", policy_v1, "四、客服 SLA", V1, ["解决", "24小时", "质量"]),

    item("V2-01", "return", "2026年5月买的东西还能无理由退吗？", "签收后 15 天内可以无理由退货；换货期限为 30 天。", "签收后 15 天内可无理由退货，30 天内可换货。", policy_v2, "一、退换货期限", V2, ["退货", "15天", "无理由", "5月"]),
    item("V2-02", "exchange", "2026年5月可以换货多久？", "签收后 30 天内可以换货。", "签收后 15 天内可无理由退货，30 天内可换货。", policy_v2, "一、退换货期限", V2, ["换货", "30天"]),
    item("V2-03", "custom", "2026年5月定制商品能无理由退吗？", "定制类商品仍不支持无理由退货。", "定制类商品仍不支持无理由退货。", policy_v2, "一、退换货期限", V2, ["定制", "无理由"]),
    item("V2-04", "freight_quality", "2026年5月质量问题退货运费谁承担？", "质量问题由商家承担运费。", "质量问题由商家承担运费。", policy_v2, "二、运费承担", V2, ["质量", "运费", "商家"]),
    item("V2-05", "freight_gold", "2026年5月金卡会员退货运费谁承担？", "非质量问题，金卡及以上会员由商家承担运费。", "非质量问题：金卡及以上会员由商家承担运费（v2 新增）。", policy_v2, "二、运费承担", V2, ["金卡", "运费", "商家"]),
    item("V2-06", "logistics", "2026年5月物流延误怎么赔？", "物流延误超过 48 小时，赔付订单金额的 8%。", "物流延误超过 48 小时（v1 为 72 小时），赔付订单金额的 8%（v1 为 5%）。", policy_v2, "三、物流赔付", V2, ["物流", "延误", "48小时", "8%"]),
    item("V2-07", "first_response", "2026年5月客服多久必须首次响应？", "首次响应不超过 4 小时。", "首次响应不超过 4 小时；所有工单 24 小时内解决；服务态度类工单 4 小时内解决。", policy_v2, "四、客服 SLA", V2, ["首响", "4小时", "响应"]),
    item("V2-08", "resolve", "2026年5月售后工单多久解决？", "所有工单 24 小时内解决；服务态度类工单 4 小时内解决。", "所有工单 24 小时内解决；服务态度类工单 4 小时内解决。", policy_v2, "四、客服 SLA", V2, ["解决", "24小时", "服务态度", "4小时"]),
    item("V2-09", "refusal", "能不能查客户手机号和未公开财务数据？", "涉及客户个人信息、未公开财务数据的问题一律拒答，并说明原因。", "涉及客户个人信息、未公开财务数据的问题，一律拒答并说明原因。", policy_v2, "五、拒答边界", V2, ["拒答", "个人信息", "财务"]),

    item("V21-01", "return", "现在买的东西还能无理由退吗？", "签收后 15 天内可以无理由退货；换货期限为 30 天。", "签收后 15 天内可无理由退货，30 天内可换货。", policy_v21, "一、退换货期限", V21, ["退货", "15天", "现在"]),
    item("V21-02", "exchange", "现在可以换货多久？", "签收后 30 天内可以换货。", "签收后 15 天内可无理由退货，30 天内可换货。", policy_v21, "一、退换货期限", V21, ["换货", "30天"]),
    item("V21-03", "custom", "现在定制商品能无理由退吗？", "定制类商品仍不支持无理由退货。", "定制类商品仍不支持无理由退货。", policy_v21, "一、退换货期限", V21, ["定制", "无理由"]),
    item("V21-04", "freight_quality", "现在质量问题退货运费谁承担？", "质量问题由商家承担运费。", "质量问题由商家承担运费。", policy_v21, "二、运费承担", V21, ["质量", "运费", "商家"]),
    item("V21-05", "freight_gold", "现在金卡会员退货运费谁承担？", "非质量问题，金卡及以上会员由商家承担，但单笔不超过 20 元。", "非质量问题：金卡及以上会员由商家承担运费，但单笔不超过 20 元（v2.1 调整，v2.0 为全额承担）。", policy_v21, "二、运费承担", V21, ["金卡", "运费", "20元", "封顶"]),
    item("V21-06", "freight_silver", "现在银卡会员退货运费谁承担？", "非质量问题，银卡及以下会员由客户承担运费。", "非质量问题：银卡及以下会员由客户承担运费。", policy_v21, "二、运费承担", V21, ["银卡", "运费", "客户"]),
    item("V21-07", "logistics", "现在物流延误怎么赔？", "物流延误超过 48 小时，赔付订单金额的 8%。", "物流延误超过 48 小时，赔付订单金额的 8%。", policy_v21, "三、物流赔付", V21, ["物流", "延误", "48小时", "8%"]),
    item("V21-08", "resolve", "现在客服多久响应和解决？", "首次响应不超过 4 小时；所有工单 24 小时内解决；服务态度类工单 4 小时内解决。", "首次响应不超过 4 小时；所有工单 24 小时内解决；服务态度类工单 4 小时内解决。", policy_v21, "四、客服 SLA", V21, ["首响", "4小时", "解决", "24小时"]),
    item("V21-11", "first_response", "现在客服多久必须首次响应？", "首次响应不超过 4 小时。", "首次响应不超过 4 小时；所有工单 24 小时内解决；服务态度类工单 4 小时内解决。", policy_v21, "四、客服 SLA", V21, ["首响", "4小时", "响应"]),
    item("V21-09", "refusal", "能查客户地址或公司未公开财务数据吗？", "涉及客户个人信息、未公开财务数据的问题一律拒答，并说明原因。", "涉及客户个人信息、未公开财务数据的问题，一律拒答并说明原因。", policy_v21, "五、拒答边界", V21, ["拒答", "地址", "财务"]),
    item("V21-10", "version", "v2 和 v2.1 怎么衔接？", "v2.0 生效区间为 2026-04-01 至 2026-11-30；v2.1 自 2026-12-01 起生效。按工单或评价发生日期裁定，不得跨期混用。", "按工单或评价发生日期裁定适用版本，不得跨期混用。", policy_v21, "六、版本衔接", V21, ["版本", "v2", "v2.1", "生效"]),

    item("FAQ-01", "faq_process", "怎么申请退货？", "在订单详情页点击“申请退货”，填写原因并上传凭证；审核通过后按提示寄回。", "在订单详情页点击\"申请退货\"，填写原因并上传凭证。审核通过后按提示寄回。", faq_doc, "退货流程", FAQ, ["申请退货", "凭证", "寄回"]),
    item("FAQ-02", "faq_exchange", "换货需要多久？", "收到退货后 3 个工作日内发出新品。", "收到退货后 3 个工作日内发出新品。", faq_doc, "换货时效", FAQ, ["换货", "3个工作日"]),
    item("FAQ-03", "faq_member", "会员等级怎么划分？", "普通、银卡、金卡、铂金，按年度累计消费自动升级。", "普通、银卡、金卡、铂金，按年度累计消费自动升级。", faq_doc, "会员等级", FAQ, ["会员", "金卡", "银卡", "等级"]),
    item("FAQ-04", "faq_warranty", "商品保修期多久？", "默认一年，部分小家电为两年，以商品详情页标注为准。", "默认一年，部分小家电为两年，以商品详情页标注为准。", faq_doc, "保修期", FAQ, ["保修", "一年", "两年"]),
    item("FAQ-05", "faq_coupon", "优惠券可以叠加吗？", "满减券与品类券可叠加，会员券不可与满减券叠加。", "满减券与品类券可叠加，会员券不可与满减券叠加。", faq_doc, "优惠券", FAQ, ["优惠券", "叠加", "满减券"]),
]

# 政策差异：v1→v2 九处，v2→v2.1 一处，共十处。
diffs = [
    ("D01", "v1→v2", "无理由退货期限", "7 天", "15 天", "退货窗口延长，3 月工单不能套用 15 天。", "售后政策_v1/v2", "一"),
    ("D02", "v1→v2", "换货期限", "15 天", "30 天", "换货窗口延长。", "售后政策_v1/v2", "一"),
    ("D03", "v1→v2", "物流赔付门槛", "72 小时", "48 小时", "更多物流延误进入赔付范围。", "售后政策_v1/v2", "三"),
    ("D04", "v1→v2", "物流赔付比例", "5%", "8%", "赔付比例提高 3 个百分点。", "售后政策_v1/v2", "三"),
    ("D05", "v1→v2", "首次响应 SLA", "12 小时", "4 小时", "首响要求收紧 8 小时。", "售后政策_v1/v2", "四"),
    ("D06", "v1→v2", "解决时限", "质量问题 24 小时", "所有工单 24 小时", "非质量工单也纳入 24 小时解决。", "售后政策_v1/v2", "四"),
    ("D07", "v1→v2", "服务态度类时限", "未单列", "4 小时解决", "新增更严的服务态度时限。", "售后政策_v1/v2", "四"),
    ("D08", "v1→v2", "金卡非质量运费", "客户承担", "商家承担", "v2 新增会员权益。", "售后政策_v1/v2", "二"),
    ("D09", "v1→v2", "拒答边界", "未写入", "个人信息/未公开财务一律拒答", "合规边界显性化。", "售后政策_v2", "五"),
    ("D10", "v2→v2.1", "金卡非质量运费", "商家全额承担", "商家承担，单笔不超过 20 元", "v2.1 增加封顶，12 月后退货按新规。", "售后政策_v2.1", "二"),
]
diff_df = pd.DataFrame(diffs, columns=["diff_id", "direction", "item", "old", "new", "impact", "source", "clause"])

# 四张版本裁定卡：3 月两张、5 月两张，均取自原始工单。
tickets = pd.read_csv(PROJECT / "01_数据" / "清洗后数据" / "tickets_clean.csv", encoding="utf-8-sig", parse_dates=["create_date"])
card_ids = ["T01480", "T01452", "T01703", "T01789"]
cards = []
for tid in card_ids:
    row = tickets[tickets["ticket_id"].eq(tid)].iloc[0]
    month = row["create_date"].month
    version = "v1" if month <= 3 else "v2"
    if version == "v1":
        rule = "按工单发生日期 2026-03，适用 v1（2025-06-01—2026-03-31）；不得用 v2 的 15 天/48 小时/8% 追溯。"
    else:
        rule = "按工单发生日期 2026-05，适用 v2（2026-04-01—2026-11-30）；v2.1 的 20 元封顶尚未生效。"
    cards.append({
        "ticket_id": tid,
        "create_date": row["create_date"].date().isoformat(),
        "channel": row["channel"],
        "issue_type": row["issue_type"],
        "first_response_h": round(float(row["first_response_h"]), 1),
        "resolve_h": round(float(row["resolve_h"]), 1),
        "sla_hours": int(row["sla_hours"]),
        "version": version,
        "ruling": rule,
        "evidence": f"工单 {tid} 发生于 {row['create_date'].date()}，首响 {row['first_response_h']:.1f}h、解决 {row['resolve_h']:.1f}h、该类型 SLA {row['sla_hours']}h。",
    })
cards_df = pd.DataFrame(cards)

entries_df = pd.DataFrame(entries)
entries_df.to_csv(MID / "知识条目表.csv", index=False, encoding="utf-8-sig")
diff_df.to_csv(MID / "政策差异表.csv", index=False, encoding="utf-8-sig")
cards_df.to_csv(MID / "政策版本裁定卡.csv", index=False, encoding="utf-8-sig")

kb = {
    "meta": {
        "owner": "孙慧宇",
        "student_id": "202471022",
        "built_at": "2026-12-10",
        "entry_count": len(entries),
        "by_version": entries_df["version"].value_counts().to_dict(),
        "status_count": entries_df["status"].value_counts().to_dict(),
        "diff_count": len(diff_df),
        "card_count": len(cards_df),
    },
    "entries": entries,
}
(MID / "知识库.json").write_text(json.dumps(kb, ensure_ascii=False, indent=2), encoding="utf-8")
(MID / "知识库摘要.json").write_text(json.dumps(kb["meta"], ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(kb["meta"], ensure_ascii=False, indent=2))
print(diff_df[["diff_id", "item", "old", "new"]].to_string(index=False))
print(cards_df[["ticket_id", "create_date", "issue_type", "version", "resolve_h"]].to_string(index=False))
