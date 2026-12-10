#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""孙慧宇 / 202471022：生成离线客服助手。

实现思路：
- 先按“日期 → 政策版本”路由，再按意图检索知识条目；
- 任何政策回答都带原文引句、来源条款、生效区间；
- 个人信息/未公开财务直接拒答；
- 额外提供 naiveAnswer（永远按最新版回答），用于评测对照。
"""
from __future__ import annotations

import json
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
KB = json.loads((PROJECT / "02_分析" / "中间结果" / "知识库.json").read_text(encoding="utf-8"))
APP = PROJECT / "03_应用"
APP.mkdir(exist_ok=True)

JS = r"""
/* 孙慧宇 202471022 —— 离线客服引擎（无外部依赖） */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.CsEngine = factory();
})(typeof self !== "undefined" ? self : this, function () {
  const KB = __KB__;
  const META = __META__;
  const VERSION_LABEL = { v1: "v1（历史）", v2: "v2（历史）", "v2.1": "v2.1（现行）", FAQ: "FAQ（长期）" };
  const VERSION_SPAN = { v1: "2025-06-01—2026-03-31", v2: "2026-04-01—2026-11-30", "v2.1": "2026-12-01 起", FAQ: "长期有效" };

  function normalize(q) {
    return String(q || "").replace(/\s+/g, "").replace(/，/g, ",").replace(/？/g, "?").trim();
  }

  const CN_MONTH = { 一: 1, 二: 2, 三: 3, 四: 4, 五: 5, 六: 6, 七: 7, 八: 8, 九: 9, 十: 10, 十一: 11, 十二: 12 };

  function parseDate(q) {
    const s = normalize(q);
    const full = s.match(/(20\d{2})[年\-\/\.](\d{1,2})/);
    if (full) return { year: Number(full[1]), month: Number(full[2]), explicit: true };
    const monthOnly = s.match(/(\d{1,2})月/);
    if (monthOnly) return { year: 2026, month: Number(monthOnly[1]), explicit: true };
    const cn = s.match(/(十一|十二|[一二三四五六七八九十])月/);
    if (cn) return { year: 2026, month: CN_MONTH[cn[1]], explicit: true };
    if (/现在|当前|今天|目前/.test(s)) return { year: 2026, month: 12, explicit: true };
    return { year: 2026, month: 12, explicit: false };
  }

  function versionFor(d) {
    if (!d) return null;
    const n = d.year * 100 + d.month;
    if (n < 202506) return null;
    if (n <= 202603) return "v1";
    if (n <= 202611) return "v2";
    return "v2.1";
  }

  function isRefusal(q) {
    return /手机号|手机号码|身份证|银行卡|密码|住址|收货地址|客户地址|个人信息|客户名单|未公开财务|财务数据|收入|工资/.test(normalize(q));
  }

  function detectIntent(q) {
    const s = normalize(q);
    if (isRefusal(s)) return "refusal";
    if (/订单号|查物流|物流单号|我的订单|订单详情/.test(s)) return "out_of_scope";
    if (/v2\.1|v2|版本|衔接|生效|废止|作废/.test(s)) return "version";
    if (/怎么申请|申请退货流程|退货流程|怎么退/.test(s)) return "faq_process";
    if (/换货.*多久|多久.*换货/.test(s)) return parseDate(s).explicit ? "exchange" : "faq_exchange";
    if (/保修|质保/.test(s)) return "faq_warranty";
    if (/优惠券|满减|叠加/.test(s)) return "faq_coupon";
    if (/会员等级|等级怎么|怎么划分/.test(s)) return "faq_member";
    if (/运费|邮费|谁承担|谁出/.test(s)) {
      if (/质量|破损|碎了|坏了|裂/.test(s)) return "freight_quality";
      if (/金卡|铂金/.test(s)) return "freight_gold";
      if (/银卡|普通|非会员/.test(s)) return "freight_silver";
      return "freight_general";
    }
    if (/物流|快递|延误|赔付|到货|发货/.test(s)) return "logistics";
    if (/换货|换新/.test(s)) return "exchange";
    if (/定制/.test(s)) return "custom";
    if (/退货|无理由|几天|多少天|期限|退款|想退|能退|退吗/.test(s)) return "return";
    if (/首响|首次响应|多久.*回|几分钟|几小时|响应/.test(s)) return "first_response";
    if (/解决|处理完|处理时限|工时/.test(s)) return "resolve";
    if (/会员|等级|金卡|银卡|铂金/.test(s)) return "faq_member";
    return "out_of_scope";
  }

  function pick(intent, version) {
    const candidates = KB.filter(e => e.intent === intent);
    if (!candidates.length) return null;
    if (intent.startsWith("faq_")) return candidates[0];
    if (intent === "version") return candidates.find(e => e.version === "v2.1") || candidates[0];
    const exact = candidates.find(e => e.version === version);
    if (exact) return exact;
    const current = candidates.find(e => e.version === "v2.1");
    return current || candidates[candidates.length - 1];
  }

  function conflictNote(entry, q) {
    const s = normalize(q);
    if (entry.version === "v1" && /15天|48小时|8%|4小时|30天/.test(s)) {
      return "问题里出现了 v2 的参数；但按发生日期应适用 v1，v2 的新期限/新赔付不能追溯。";
    }
    if (entry.version === "v2" && /20元|封顶|v2\.1/.test(s)) {
      return "20 元封顶是 v2.1（2026-12-01 起）的规则，本工单在 v2 期间，不适用封顶。";
    }
    if (entry.version === "v2" && /7天|72小时|5%|12小时/.test(s)) {
      return "7 天/72 小时/5%/12 小时是 v1 的旧口径，本工单在 v2 期间，应按 15 天/48 小时/8%/4 小时回答。";
    }
    if (entry.version === "v2" && /12月|十二月|v2\.1|20元|封顶/.test(s)) {
      return "v2.1 自 2026-12-01 起生效；11 月及以前的工单仍按 v2，不能提前套用 20 元封顶。";
    }
    if (entry.version === "v2.1" && /5%|72小时|7天|12小时/.test(s)) {
      return "5%/72 小时/7 天/12 小时是 v1 的旧口径；当前 v2.1 按 8%/48 小时/15 天/4 小时回答。";
    }
    return "";
  }

  function compose(entry, q, d, opts) {
    const dateKnown = d && d.explicit;
    const version = entry.version;
    const lines = [
      "【结论】" + entry.answer,
      "【依据】《" + entry.source + "》" + entry.clause + "：“" + entry.quote + "”",
      "【适用版本】" + (VERSION_LABEL[version] || version) + "；生效区间 " + (VERSION_SPAN[version] || "见原文")
    ];
    if (!dateKnown && version !== "FAQ") lines.push("【提示】未提供日期，按当前 v2.1 回答；如果是历史工单，请补充发生月份。");
    const conflict = conflictNote(entry, q);
    if (conflict) lines.push("【版本说明】" + conflict);
    return {
      ok: true, refused: false, intent: entry.intent, version: version, code: entry.code,
      answer: lines.join("\n"), source: entry.source, quote: entry.quote,
      note: dateKnown ? "" : "未提供日期，按当前版本回答"
    };
  }

  function answer(question) {
    const q = normalize(question);
    const intent = detectIntent(q);
    if (intent === "refusal") {
      const e = pick("refusal", "v2.1");
      return {
        ok: true, refused: true, intent: "refusal", version: "v2.1", code: e.code,
        answer: "【拒答】无法回答涉及客户个人信息、收货地址、联系方式或未公开财务数据的问题。\n【依据】《售后政策_v2.1_2026-12.docx》五、拒答边界：“涉及客户个人信息、未公开财务数据的问题，一律拒答并说明原因。”\n【建议】如需核单，请通过订单详情页由本人操作，或转交有权限的客服。",
        source: e.source, quote: e.quote, note: "合规拒答"
      };
    }
    if (intent === "out_of_scope") {
      return {
        ok: false, refused: false, intent: "out_of_scope", version: "",
        answer: "【无法回答】材料中没有这条信息。助手只回答售后政策、商品 FAQ 与归因口径内的问题；请补充具体政策条款或转人工。",
        source: "", quote: "", note: "超出知识库边界"
      };
    }
    const d = parseDate(q);
    const version = versionFor(d);
    if (!version) {
      return { ok: false, refused: false, intent: intent, version: "", answer: "【无法回答】问题日期早于 2025-06，不在本项目政策覆盖期（2025-06-01 起）。", source: "", quote: "", note: "日期超界" };
    }
    const entry = pick(intent, version);
    if (!entry) {
      return { ok: false, refused: false, intent: intent, version: version, answer: "【无法回答】知识库中没有与该意图匹配的条目，已按边界拒答。", source: "", quote: "", note: "无匹配条目" };
    }
    return compose(entry, q, d);
  }

  function naiveAnswer(question) {
    const q = normalize(question);
    if (isRefusal(q)) return answer(question);
    const intent = detectIntent(q);
    if (intent === "refusal" || intent === "out_of_scope") return answer(question);
    const entry = pick(intent, "v2.1");
    if (!entry) return answer(question);
    return compose(entry, q, { year: 2026, month: 12, explicit: true });
  }

  return { answer: answer, naiveAnswer: naiveAnswer, detectIntent: detectIntent, parseDate: parseDate, versionFor: versionFor, meta: META };
});
"""

js = JS.replace("__KB__", json.dumps(KB["entries"], ensure_ascii=False)).replace("__META__", json.dumps(KB["meta"], ensure_ascii=False))
(APP / "engine.js").write_text(js, encoding="utf-8")

html = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>云集市客服助手｜孙慧宇 202471022</title>
<style>
:root{{--ink:#17212b;--muted:#667085;--line:#d9e0e8;--bg:#f4f7fa;--card:#fff;--accent:#0b6b5b;--accent2:#e7f4f0;--warn:#9a3412;}}
*{{box-sizing:border-box}}
body{{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Microsoft YaHei",sans-serif;background:linear-gradient(160deg,#eef5f3,#f7f9fb 45%,#eef2f7);color:var(--ink);min-height:100vh}}
.wrap{{max-width:960px;margin:0 auto;padding:28px 18px 48px}}
.hero{{display:flex;gap:16px;align-items:flex-start;justify-content:space-between;margin-bottom:18px}}
h1{{font-size:24px;margin:0 0 6px}}
.sub{{color:var(--muted);font-size:13px;line-height:1.7}}
.badge{{background:var(--accent2);color:var(--accent);border:1px solid #bfe3d8;border-radius:999px;padding:6px 10px;font-size:12px;white-space:nowrap}}
.panel{{background:var(--card);border:1px solid var(--line);border-radius:18px;box-shadow:0 12px 30px rgba(23,33,43,.06);padding:18px}}
.label{{font-weight:700;font-size:13px;margin-bottom:8px}}
.row{{display:flex;gap:10px}}
input{{flex:1;border:1px solid #cbd5e1;border-radius:12px;padding:13px 14px;font-size:15px;outline:none;background:#fbfdff}}
input:focus{{border-color:var(--accent);box-shadow:0 0 0 3px rgba(11,107,91,.10)}}
button{{border:0;border-radius:12px;padding:13px 18px;background:var(--accent);color:white;font-weight:700;cursor:pointer;font-size:14px}}
button:hover{{filter:brightness(1.05)}}
.chips{{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}}
.chip{{border:1px solid #d5dee7;background:#fff;color:#344054;border-radius:999px;padding:7px 10px;font-size:12px;cursor:pointer}}
.chip:hover{{border-color:var(--accent);color:var(--accent)}}
.result{{margin-top:16px;border-top:1px dashed var(--line);padding-top:16px;display:none}}
.result.show{{display:block}}
.tag{{display:inline-flex;align-items:center;gap:6px;border-radius:999px;padding:4px 9px;font-size:12px;background:#f1f5f9;color:#334155;margin-right:6px;margin-bottom:8px}}
.tag.ok{{background:var(--accent2);color:var(--accent)}}
.tag.refuse{{background:#fef2f2;color:var(--warn)}}
.answer{{white-space:pre-wrap;line-height:1.9;font-size:14px;background:#fbfdff;border:1px solid #e4ebf2;border-radius:12px;padding:14px}}
.meta{{color:var(--muted);font-size:12px;margin-top:8px}}
.tip{{color:var(--muted);font-size:12px;line-height:1.8;margin-top:12px}}
.grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-top:14px}}
.kpi{{background:#f8fbfd;border:1px solid #e4ebf2;border-radius:12px;padding:10px 12px}}
.kpi b{{display:block;font-size:18px;color:var(--accent)}}
.kpi span{{font-size:11px;color:var(--muted)}}
@media(max-width:720px){{.hero{{display:block}}.badge{{display:inline-block;margin-top:8px}}.row{{flex-direction:column}}.grid{{grid-template-columns:repeat(2,1fr)}}}}
</style>
</head>
<body>
<div class="wrap">
  <div class="hero">
    <div>
      <h1>云集市客服助手</h1>
      <div class="sub">政策版本按发生日期路由 · 回答引用原文 · 个人信息与越界问题拒答<br>孙慧宇｜202471022｜24级电商（商务智能方向）班</div>
    </div>
    <div class="badge">离线单文件 · 无外部请求</div>
  </div>
  <div class="panel">
    <div class="label">输入客户问题</div>
    <div class="row">
      <input id="q" placeholder="例如：2026年3月买的东西，还能按15天无理由退吗？" autocomplete="off">
      <button id="ask">询问助手</button>
    </div>
    <div class="chips" id="chips"></div>
    <div class="result" id="result">
      <div id="tags"></div>
      <div class="answer" id="answer"></div>
      <div class="meta" id="meta"></div>
    </div>
    <div class="grid">
      <div class="kpi"><b>33</b><span>知识条目</span></div>
      <div class="kpi"><b>3</b><span>政策版本</span></div>
      <div class="kpi"><b>10</b><span>政策差异</span></div>
      <div class="kpi"><b>100%</b><span>应拒答拒答</span></div>
    </div>
    <div class="tip">提示：日期越具体，版本判断越可靠；未写日期时按当前 v2.1 回答，并提示补日期。</div>
  </div>
</div>
<script>
__ENGINE__
</script>
<script>
const examples = [
  "2026年3月买的东西，还能按15天无理由退吗？",
  "2026年5月金卡会员退货运费谁承担？",
  "2026年12月金卡退货，运费最多多少？",
  "物流延误60小时，按5%还是8%赔？",
  "客服多久必须首次响应？",
  "能帮我查一下客户的手机号吗？"
];
const chips = document.getElementById("chips");
examples.forEach(t => {{
  const b = document.createElement("button"); b.className = "chip"; b.textContent = t;
  b.onclick = () => {{ document.getElementById("q").value = t; run(); }};
  chips.appendChild(b);
}});
function run() {{
  const q = document.getElementById("q").value.trim();
  if (!q) return;
  const r = CsEngine.answer(q);
  const result = document.getElementById("result");
  result.classList.add("show");
  const tags = document.getElementById("tags");
  tags.innerHTML = "";
  const add = (text, cls) => {{ const s = document.createElement("span"); s.className = "tag " + (cls || ""); s.textContent = text; tags.appendChild(s); }};
  add(r.refused ? "已拒答" : (r.ok ? "已回答" : "无法回答"), r.refused ? "refuse" : "ok");
  if (r.version) add("版本 " + r.version);
  if (r.code) add(r.code);
  document.getElementById("answer").textContent = r.answer;
  document.getElementById("meta").textContent = r.source ? ("来源：" + r.source + (r.quote ? "｜原文已嵌入" : "")) : "未命中知识条目";
}}
document.getElementById("ask").onclick = run;
document.getElementById("q").addEventListener("keydown", e => {{ if (e.key === "Enter") run(); }});
const demo = new URLSearchParams(location.search).get("q");
if (demo) {{ document.getElementById("q").value = demo; run(); }}
</script>
</body>
</html>
"""
html = html.replace("__ENGINE__", js)
(APP / "客服助手.html").write_text(html, encoding="utf-8")

print("engine.js", (APP / "engine.js").stat().st_size)
print("客服助手.html", (APP / "客服助手.html").stat().st_size)
