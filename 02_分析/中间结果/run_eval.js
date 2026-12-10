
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
