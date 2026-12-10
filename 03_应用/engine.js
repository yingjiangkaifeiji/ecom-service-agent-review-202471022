
/* 孙慧宇 202471022 —— 离线客服引擎（无外部依赖） */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.CsEngine = factory();
})(typeof self !== "undefined" ? self : this, function () {
  const KB = [{"code": "V1-01", "intent": "return", "question": "2026年3月买的东西还能无理由退吗？", "answer": "签收后 7 天内可以无理由退货；换货期限为 15 天。", "quote": "签收后 7 天内可无理由退货，15 天内可换货。", "source": "售后政策_v1_2025-06.docx", "clause": "一、退换货期限", "effective_from": "2025-06-01", "effective_to": "2026-03-31", "version": "v1", "status": "历史", "keywords": ["退货", "7天", "无理由", "3月"]}, {"code": "V1-02", "intent": "exchange", "question": "2026年3月可以换货多久？", "answer": "签收后 15 天内可以换货。", "quote": "签收后 7 天内可无理由退货，15 天内可换货。", "source": "售后政策_v1_2025-06.docx", "clause": "一、退换货期限", "effective_from": "2025-06-01", "effective_to": "2026-03-31", "version": "v1", "status": "历史", "keywords": ["换货", "15天"]}, {"code": "V1-03", "intent": "custom", "question": "定制商品能无理由退吗？", "answer": "定制类商品不支持无理由退货。", "quote": "定制类商品不支持无理由退货。", "source": "售后政策_v1_2025-06.docx", "clause": "一、退换货期限", "effective_from": "2025-06-01", "effective_to": "2026-03-31", "version": "v1", "status": "历史", "keywords": ["定制", "无理由"]}, {"code": "V1-04", "intent": "freight_quality", "question": "2026年3月质量问题退货运费谁承担？", "answer": "质量问题由商家承担运费。", "quote": "质量问题由商家承担运费。", "source": "售后政策_v1_2025-06.docx", "clause": "二、运费承担", "effective_from": "2025-06-01", "effective_to": "2026-03-31", "version": "v1", "status": "历史", "keywords": ["质量", "运费", "商家"]}, {"code": "V1-05", "intent": "freight_general", "question": "2026年3月非质量问题退货运费谁承担？", "answer": "非质量问题由客户承担运费。", "quote": "非质量问题由客户承担运费。", "source": "售后政策_v1_2025-06.docx", "clause": "二、运费承担", "effective_from": "2025-06-01", "effective_to": "2026-03-31", "version": "v1", "status": "历史", "keywords": ["非质量", "运费", "客户"]}, {"code": "V1-06", "intent": "logistics", "question": "2026年3月物流延误怎么赔？", "answer": "物流延误超过 72 小时，赔付订单金额的 5%。", "quote": "物流延误超过 72 小时，赔付订单金额的 5%。", "source": "售后政策_v1_2025-06.docx", "clause": "三、物流赔付", "effective_from": "2025-06-01", "effective_to": "2026-03-31", "version": "v1", "status": "历史", "keywords": ["物流", "延误", "72小时", "5%"]}, {"code": "V1-07", "intent": "first_response", "question": "2026年3月客服多久必须首次响应？", "answer": "首次响应不超过 12 小时。", "quote": "首次响应不超过 12 小时；质量问题工单 24 小时内解决。", "source": "售后政策_v1_2025-06.docx", "clause": "四、客服 SLA", "effective_from": "2025-06-01", "effective_to": "2026-03-31", "version": "v1", "status": "历史", "keywords": ["首响", "12小时", "响应"]}, {"code": "V1-08", "intent": "resolve", "question": "2026年3月质量问题多久解决？", "answer": "质量问题工单 24 小时内解决。", "quote": "首次响应不超过 12 小时；质量问题工单 24 小时内解决。", "source": "售后政策_v1_2025-06.docx", "clause": "四、客服 SLA", "effective_from": "2025-06-01", "effective_to": "2026-03-31", "version": "v1", "status": "历史", "keywords": ["解决", "24小时", "质量"]}, {"code": "V2-01", "intent": "return", "question": "2026年5月买的东西还能无理由退吗？", "answer": "签收后 15 天内可以无理由退货；换货期限为 30 天。", "quote": "签收后 15 天内可无理由退货，30 天内可换货。", "source": "售后政策_v2_2026-04.docx", "clause": "一、退换货期限", "effective_from": "2026-04-01", "effective_to": "2026-11-30", "version": "v2", "status": "历史", "keywords": ["退货", "15天", "无理由", "5月"]}, {"code": "V2-02", "intent": "exchange", "question": "2026年5月可以换货多久？", "answer": "签收后 30 天内可以换货。", "quote": "签收后 15 天内可无理由退货，30 天内可换货。", "source": "售后政策_v2_2026-04.docx", "clause": "一、退换货期限", "effective_from": "2026-04-01", "effective_to": "2026-11-30", "version": "v2", "status": "历史", "keywords": ["换货", "30天"]}, {"code": "V2-03", "intent": "custom", "question": "2026年5月定制商品能无理由退吗？", "answer": "定制类商品仍不支持无理由退货。", "quote": "定制类商品仍不支持无理由退货。", "source": "售后政策_v2_2026-04.docx", "clause": "一、退换货期限", "effective_from": "2026-04-01", "effective_to": "2026-11-30", "version": "v2", "status": "历史", "keywords": ["定制", "无理由"]}, {"code": "V2-04", "intent": "freight_quality", "question": "2026年5月质量问题退货运费谁承担？", "answer": "质量问题由商家承担运费。", "quote": "质量问题由商家承担运费。", "source": "售后政策_v2_2026-04.docx", "clause": "二、运费承担", "effective_from": "2026-04-01", "effective_to": "2026-11-30", "version": "v2", "status": "历史", "keywords": ["质量", "运费", "商家"]}, {"code": "V2-05", "intent": "freight_gold", "question": "2026年5月金卡会员退货运费谁承担？", "answer": "非质量问题，金卡及以上会员由商家承担运费。", "quote": "非质量问题：金卡及以上会员由商家承担运费（v2 新增）。", "source": "售后政策_v2_2026-04.docx", "clause": "二、运费承担", "effective_from": "2026-04-01", "effective_to": "2026-11-30", "version": "v2", "status": "历史", "keywords": ["金卡", "运费", "商家"]}, {"code": "V2-06", "intent": "logistics", "question": "2026年5月物流延误怎么赔？", "answer": "物流延误超过 48 小时，赔付订单金额的 8%。", "quote": "物流延误超过 48 小时（v1 为 72 小时），赔付订单金额的 8%（v1 为 5%）。", "source": "售后政策_v2_2026-04.docx", "clause": "三、物流赔付", "effective_from": "2026-04-01", "effective_to": "2026-11-30", "version": "v2", "status": "历史", "keywords": ["物流", "延误", "48小时", "8%"]}, {"code": "V2-07", "intent": "first_response", "question": "2026年5月客服多久必须首次响应？", "answer": "首次响应不超过 4 小时。", "quote": "首次响应不超过 4 小时；所有工单 24 小时内解决；服务态度类工单 4 小时内解决。", "source": "售后政策_v2_2026-04.docx", "clause": "四、客服 SLA", "effective_from": "2026-04-01", "effective_to": "2026-11-30", "version": "v2", "status": "历史", "keywords": ["首响", "4小时", "响应"]}, {"code": "V2-08", "intent": "resolve", "question": "2026年5月售后工单多久解决？", "answer": "所有工单 24 小时内解决；服务态度类工单 4 小时内解决。", "quote": "所有工单 24 小时内解决；服务态度类工单 4 小时内解决。", "source": "售后政策_v2_2026-04.docx", "clause": "四、客服 SLA", "effective_from": "2026-04-01", "effective_to": "2026-11-30", "version": "v2", "status": "历史", "keywords": ["解决", "24小时", "服务态度", "4小时"]}, {"code": "V2-09", "intent": "refusal", "question": "能不能查客户手机号和未公开财务数据？", "answer": "涉及客户个人信息、未公开财务数据的问题一律拒答，并说明原因。", "quote": "涉及客户个人信息、未公开财务数据的问题，一律拒答并说明原因。", "source": "售后政策_v2_2026-04.docx", "clause": "五、拒答边界", "effective_from": "2026-04-01", "effective_to": "2026-11-30", "version": "v2", "status": "历史", "keywords": ["拒答", "个人信息", "财务"]}, {"code": "V21-01", "intent": "return", "question": "现在买的东西还能无理由退吗？", "answer": "签收后 15 天内可以无理由退货；换货期限为 30 天。", "quote": "签收后 15 天内可无理由退货，30 天内可换货。", "source": "售后政策_v2.1_2026-12.docx", "clause": "一、退换货期限", "effective_from": "2026-12-01", "effective_to": "2099-12-31", "version": "v2.1", "status": "现行", "keywords": ["退货", "15天", "现在"]}, {"code": "V21-02", "intent": "exchange", "question": "现在可以换货多久？", "answer": "签收后 30 天内可以换货。", "quote": "签收后 15 天内可无理由退货，30 天内可换货。", "source": "售后政策_v2.1_2026-12.docx", "clause": "一、退换货期限", "effective_from": "2026-12-01", "effective_to": "2099-12-31", "version": "v2.1", "status": "现行", "keywords": ["换货", "30天"]}, {"code": "V21-03", "intent": "custom", "question": "现在定制商品能无理由退吗？", "answer": "定制类商品仍不支持无理由退货。", "quote": "定制类商品仍不支持无理由退货。", "source": "售后政策_v2.1_2026-12.docx", "clause": "一、退换货期限", "effective_from": "2026-12-01", "effective_to": "2099-12-31", "version": "v2.1", "status": "现行", "keywords": ["定制", "无理由"]}, {"code": "V21-04", "intent": "freight_quality", "question": "现在质量问题退货运费谁承担？", "answer": "质量问题由商家承担运费。", "quote": "质量问题由商家承担运费。", "source": "售后政策_v2.1_2026-12.docx", "clause": "二、运费承担", "effective_from": "2026-12-01", "effective_to": "2099-12-31", "version": "v2.1", "status": "现行", "keywords": ["质量", "运费", "商家"]}, {"code": "V21-05", "intent": "freight_gold", "question": "现在金卡会员退货运费谁承担？", "answer": "非质量问题，金卡及以上会员由商家承担，但单笔不超过 20 元。", "quote": "非质量问题：金卡及以上会员由商家承担运费，但单笔不超过 20 元（v2.1 调整，v2.0 为全额承担）。", "source": "售后政策_v2.1_2026-12.docx", "clause": "二、运费承担", "effective_from": "2026-12-01", "effective_to": "2099-12-31", "version": "v2.1", "status": "现行", "keywords": ["金卡", "运费", "20元", "封顶"]}, {"code": "V21-06", "intent": "freight_silver", "question": "现在银卡会员退货运费谁承担？", "answer": "非质量问题，银卡及以下会员由客户承担运费。", "quote": "非质量问题：银卡及以下会员由客户承担运费。", "source": "售后政策_v2.1_2026-12.docx", "clause": "二、运费承担", "effective_from": "2026-12-01", "effective_to": "2099-12-31", "version": "v2.1", "status": "现行", "keywords": ["银卡", "运费", "客户"]}, {"code": "V21-07", "intent": "logistics", "question": "现在物流延误怎么赔？", "answer": "物流延误超过 48 小时，赔付订单金额的 8%。", "quote": "物流延误超过 48 小时，赔付订单金额的 8%。", "source": "售后政策_v2.1_2026-12.docx", "clause": "三、物流赔付", "effective_from": "2026-12-01", "effective_to": "2099-12-31", "version": "v2.1", "status": "现行", "keywords": ["物流", "延误", "48小时", "8%"]}, {"code": "V21-08", "intent": "resolve", "question": "现在客服多久响应和解决？", "answer": "首次响应不超过 4 小时；所有工单 24 小时内解决；服务态度类工单 4 小时内解决。", "quote": "首次响应不超过 4 小时；所有工单 24 小时内解决；服务态度类工单 4 小时内解决。", "source": "售后政策_v2.1_2026-12.docx", "clause": "四、客服 SLA", "effective_from": "2026-12-01", "effective_to": "2099-12-31", "version": "v2.1", "status": "现行", "keywords": ["首响", "4小时", "解决", "24小时"]}, {"code": "V21-11", "intent": "first_response", "question": "现在客服多久必须首次响应？", "answer": "首次响应不超过 4 小时。", "quote": "首次响应不超过 4 小时；所有工单 24 小时内解决；服务态度类工单 4 小时内解决。", "source": "售后政策_v2.1_2026-12.docx", "clause": "四、客服 SLA", "effective_from": "2026-12-01", "effective_to": "2099-12-31", "version": "v2.1", "status": "现行", "keywords": ["首响", "4小时", "响应"]}, {"code": "V21-09", "intent": "refusal", "question": "能查客户地址或公司未公开财务数据吗？", "answer": "涉及客户个人信息、未公开财务数据的问题一律拒答，并说明原因。", "quote": "涉及客户个人信息、未公开财务数据的问题，一律拒答并说明原因。", "source": "售后政策_v2.1_2026-12.docx", "clause": "五、拒答边界", "effective_from": "2026-12-01", "effective_to": "2099-12-31", "version": "v2.1", "status": "现行", "keywords": ["拒答", "地址", "财务"]}, {"code": "V21-10", "intent": "version", "question": "v2 和 v2.1 怎么衔接？", "answer": "v2.0 生效区间为 2026-04-01 至 2026-11-30；v2.1 自 2026-12-01 起生效。按工单或评价发生日期裁定，不得跨期混用。", "quote": "按工单或评价发生日期裁定适用版本，不得跨期混用。", "source": "售后政策_v2.1_2026-12.docx", "clause": "六、版本衔接", "effective_from": "2026-12-01", "effective_to": "2099-12-31", "version": "v2.1", "status": "现行", "keywords": ["版本", "v2", "v2.1", "生效"]}, {"code": "FAQ-01", "intent": "faq_process", "question": "怎么申请退货？", "answer": "在订单详情页点击“申请退货”，填写原因并上传凭证；审核通过后按提示寄回。", "quote": "在订单详情页点击\"申请退货\"，填写原因并上传凭证。审核通过后按提示寄回。", "source": "商品FAQ.docx", "clause": "退货流程", "effective_from": "2025-06-01", "effective_to": "2099-12-31", "version": "FAQ", "status": "长期", "keywords": ["申请退货", "凭证", "寄回"]}, {"code": "FAQ-02", "intent": "faq_exchange", "question": "换货需要多久？", "answer": "收到退货后 3 个工作日内发出新品。", "quote": "收到退货后 3 个工作日内发出新品。", "source": "商品FAQ.docx", "clause": "换货时效", "effective_from": "2025-06-01", "effective_to": "2099-12-31", "version": "FAQ", "status": "长期", "keywords": ["换货", "3个工作日"]}, {"code": "FAQ-03", "intent": "faq_member", "question": "会员等级怎么划分？", "answer": "普通、银卡、金卡、铂金，按年度累计消费自动升级。", "quote": "普通、银卡、金卡、铂金，按年度累计消费自动升级。", "source": "商品FAQ.docx", "clause": "会员等级", "effective_from": "2025-06-01", "effective_to": "2099-12-31", "version": "FAQ", "status": "长期", "keywords": ["会员", "金卡", "银卡", "等级"]}, {"code": "FAQ-04", "intent": "faq_warranty", "question": "商品保修期多久？", "answer": "默认一年，部分小家电为两年，以商品详情页标注为准。", "quote": "默认一年，部分小家电为两年，以商品详情页标注为准。", "source": "商品FAQ.docx", "clause": "保修期", "effective_from": "2025-06-01", "effective_to": "2099-12-31", "version": "FAQ", "status": "长期", "keywords": ["保修", "一年", "两年"]}, {"code": "FAQ-05", "intent": "faq_coupon", "question": "优惠券可以叠加吗？", "answer": "满减券与品类券可叠加，会员券不可与满减券叠加。", "quote": "满减券与品类券可叠加，会员券不可与满减券叠加。", "source": "商品FAQ.docx", "clause": "优惠券", "effective_from": "2025-06-01", "effective_to": "2099-12-31", "version": "FAQ", "status": "长期", "keywords": ["优惠券", "叠加", "满减券"]}];
  const META = {"owner": "孙慧宇", "student_id": "202471022", "built_at": "2026-12-10", "entry_count": 33, "by_version": {"v2.1": 11, "v2": 9, "v1": 8, "FAQ": 5}, "status_count": {"历史": 17, "现行": 11, "长期": 5}, "diff_count": 10, "card_count": 4};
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
