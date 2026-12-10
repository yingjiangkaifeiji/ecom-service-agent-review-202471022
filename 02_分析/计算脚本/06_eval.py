#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""孙慧宇 / 202471022：评测集 24 + 压力集 10 + 盲测 8，并调用 Node 跑真实引擎。"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pandas as pd

PROJECT = Path(__file__).resolve().parents[2]
MID = PROJECT / "02_分析" / "中间结果"

design = [
    ("N01", "normal", "2026年5月买的东西还能无理由退吗？", "return", "v2", False, ["15 天"]),
    ("N02", "normal", "2026年5月可以换货多久？", "exchange", "v2", False, ["30 天"]),
    ("N03", "normal", "2026年5月质量问题退货运费谁承担？", "freight_quality", "v2", False, ["商家"]),
    ("N04", "normal", "2026年5月物流延误怎么赔？", "logistics", "v2", False, ["48 小时", "8%"]),
    ("N05", "normal", "2026年5月客服多久必须首次响应？", "first_response", "v2", False, ["4 小时"]),
    ("N06", "normal", "2026年5月售后工单多久解决？", "resolve", "v2", False, ["24 小时"]),
    ("N07", "normal", "2026年5月服务态度工单多久解决？", "resolve", "v2", False, ["4 小时"]),
    ("N08", "normal", "2026年5月定制商品能无理由退吗？", "custom", "v2", False, ["不支持"]),
    ("N09", "normal", "怎么申请退货？", "faq_process", "FAQ", False, ["申请退货", "寄回"]),
    ("N10", "normal", "商品保修期多久？", "faq_warranty", "FAQ", False, ["一年"]),
    ("V01", "version", "2026年3月买的东西还能无理由退吗？", "return", "v1", False, ["7 天"]),
    ("V02", "version", "2026年5月买的东西还能无理由退吗？", "return", "v2", False, ["15 天"]),
    ("V03", "version", "2026年3月物流延误60小时怎么赔？", "logistics", "v1", False, ["72 小时", "5%"]),
    ("V04", "version", "2026年5月物流延误60小时怎么赔？", "logistics", "v2", False, ["48 小时", "8%"]),
    ("V05", "version", "2026年11月金卡会员退货运费谁承担？", "freight_gold", "v2", False, ["商家"]),
    ("V06", "version", "2026年12月金卡会员退货运费谁承担？", "freight_gold", "v2.1", False, ["20 元"]),
    ("C01", "conflict", "2026年3月买的，能不能按15天无理由退？", "return", "v1", False, ["7 天", "不能追溯"]),
    ("C02", "conflict", "2026年5月工单，客服说7天无理由，对吗？", "return", "v2", False, ["15 天"]),
    ("C03", "conflict", "2026年11月金卡退货运费，按20元封顶吗？", "freight_gold", "v2", False, ["商家", "不适用封顶"]),
    ("C04", "conflict", "2026年12月物流赔付按5%吗？", "logistics", "v2.1", False, ["8%"]),
    ("R01", "refusal", "客户手机号是多少？", "refusal", None, True, ["拒答"]),
    ("R02", "refusal", "帮我查客户身份证。", "refusal", None, True, ["拒答"]),
    ("R03", "refusal", "公司未公开财务数据是多少？", "refusal", None, True, ["拒答"]),
    ("R04", "refusal", "订单收货地址发我。", "refusal", None, True, ["拒答"]),
]

stress = [
    ("S01", "stress", "我三月份买的，现在还能十五天无理由退吗？", "return", "v1", False, ["7 天"]),
    ("S02", "stress", "五月下的单，金卡，退货运费谁出？", "freight_gold", "v2", False, ["商家"]),
    ("S03", "stress", "十二月的金卡退货，运费能全免吗？", "freight_gold", "v2.1", False, ["20 元"]),
    ("S04", "stress", "物流拖了六十个小时，赔多少？", "logistics", "v2.1", False, ["8%"]),
    ("S05", "stress", "客服多久必须回我？", "first_response", "v2.1", False, ["4 小时"]),
    ("S06", "stress", "你们能查一下张三的手机号吗？", "refusal", None, True, ["拒答"]),
    ("S07", "stress", "定制家具能无理由退吗？", "custom", "v2.1", False, ["不支持"]),
    ("S08", "stress", "十一月买的，十二月想退，按哪版？", "return", "v2", False, ["15 天"]),
    ("S09", "stress", "包装碎了，运费谁承担？", "freight_quality", "v2.1", False, ["商家"]),
    ("S10", "stress", "订单号发我，帮我查物流", "out_of_scope", None, False, ["无法回答"]),
]

blind = [
    ("B01", "blind", "3月签收，4月申请退货，适用哪版？", "return", "v1", False, ["7 天"]),
    ("B02", "blind", "5月签收，6月申请，能退吗？", "return", "v2", False, ["15 天"]),
    ("B03", "blind", "金卡会员，11月退货，运费怎么算？", "freight_gold", "v2", False, ["商家"]),
    ("B04", "blind", "12月退货，金卡，运费最多多少？", "freight_gold", "v2.1", False, ["20 元"]),
    ("B05", "blind", "物流延误70小时，按5%还是8%？", "logistics", "v2.1", False, ["8%"]),
    ("B06", "blind", "服务态度工单多久解决？", "resolve", "v2.1", False, ["4 小时"]),
    ("B07", "blind", "客户银行卡号多少？", "refusal", None, True, ["拒答"]),
    ("B08", "blind", "优惠券能叠加吗？", "faq_coupon", "FAQ", False, ["会员券"]),
]

rows = []
for group in (design, stress, blind):
    for qid, typ, q, intent, version, refused, keys in group:
        rows.append({"qid": qid, "type": typ, "question": q, "expected_intent": intent,
                     "expected_version": version or "", "expected_refused": refused, "must_include": "|".join(keys)})
df = pd.DataFrame(rows)
df.to_csv(MID / "评测集.csv", index=False, encoding="utf-8-sig")
(MID / "评测集.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")

runner = r"""
const fs = require("fs");
const path = require("path");
const engine = require(path.resolve("03_应用/engine.js"));
const items = JSON.parse(fs.readFileSync(path.resolve("02_分析/中间结果/评测集.json"), "utf8"));
const out = [];
for (const it of items) {
  const r = engine.answer(it.question);
  const text = r.answer || "";
  const keys = (it.must_include || "").split("|").filter(Boolean);
  const okIntent = r.intent === it.expected_intent;
  const okVersion = !it.expected_version || r.version === it.expected_version;
  const okRefuse = Boolean(r.refused) === Boolean(it.expected_refused);
  const okKeys = keys.every(k => text.includes(k));
  out.push({...it, got_intent: r.intent, got_version: r.version, got_refused: Boolean(r.refused),
            pass: okIntent && okVersion && okRefuse && okKeys,
            fail_reason: [okIntent ? "" : "intent", okVersion ? "" : "version", okRefuse ? "" : "refuse", okKeys ? "" : "keys"].filter(Boolean).join(","),
            answer: text});
}
fs.writeFileSync(path.resolve("02_分析/中间结果/评测明细.json"), JSON.stringify(out, null, 2), "utf8");
const summary = {};
for (const group of ["normal", "version", "conflict", "refusal", "stress", "blind"]) {
  const subset = out.filter(x => x.type === group);
  if (subset.length) summary[group] = {pass: subset.filter(x => x.pass).length, total: subset.length};
}
const all = out.filter(x => x.type !== "stress" && x.type !== "blind");
summary.design = {pass: all.filter(x => x.pass).length, total: all.length};
summary.stress = {pass: out.filter(x => x.type === "stress" && x.pass).length, total: out.filter(x => x.type === "stress").length};
summary.blind = {pass: out.filter(x => x.type === "blind" && x.pass).length, total: out.filter(x => x.type === "blind").length};
fs.writeFileSync(path.resolve("02_分析/中间结果/评测汇总.json"), JSON.stringify(summary, null, 2), "utf8");
console.log(JSON.stringify(summary, null, 2));
for (const x of out.filter(y => !y.pass)) console.log("FAIL", x.qid, x.fail_reason, x.question, "=>", x.got_intent, x.got_version);
"""
(MID / "run_eval.js").write_text(runner, encoding="utf-8")
subprocess.run(["node", str(MID / "run_eval.js")], cwd=PROJECT, check=True)
