"""Week 11: what can be checked on the Agents' builds without their index, fact store, graph or an LLM key.

    PYTHONPATH=<agent checkout>:<RAG checkout>:<GraphRAG checkout> python scripts/agents_offline_checks.py --name candidate --commit 2f0b72f
        -> results/agents_offline_<name>.json

Two rule-level checks, both on the Agents' own functions with no backend:
1. Use-case wording. The four GraphRAG use cases are dispatched by agent.graphrag_usecases.plan(question). For each
   demo question: is the exact preset recognized, the same sentence with other companies, and five natural rewordings?
2. Gold Set v2.2 routing. For each of the 155 questions: the filters the rule parser extracts and the tool the routing rule
   (agent.tool_selection.select_tool) picks first, against the route the gold set expects.
Neither is an accuracy score: no retrieval and no answer is produced here.
"""
import argparse
import importlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GOLD = ROOT.parent / "Week 8" / "data" / "benchmark_v2_2.jsonl"
EXPECT = {"sql": "structured", "text": "vector", "graph": "graph", "none": "none", "multi": "multi"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--commit", required=True)
    a = ap.parse_args()
    uc = importlib.import_module("agent.graphrag_usecases")
    qp = importlib.import_module("agent.query_parser")
    ts = importlib.import_module("agent.tool_selection")

    def planned(q):
        try:
            p = uc.plan(q)
        except Exception as exc:  # noqa: BLE001
            return f"error:{type(exc).__name__}"
        return None if p is None else ("declined" if p == [] else "+".join(t for t, _ in p))

    cases = json.load(open(ROOT / "data" / "usecase_paraphrases.json"))["cases"]
    wording = []
    for c in cases:
        r = [{"question": q, "dispatched_to": planned(q)} for q in c["rewordings"]]
        wording.append({"use_case": c["use_case"], "exact_preset": planned(c["exact"]), "same_template_other_companies": planned(c["same_template_other_companies"]),
                        "rewordings_recognized": sum(bool(x["dispatched_to"]) and x["dispatched_to"] != "declined" for x in r), "rewordings": r})
    ok = lambda v: bool(v) and v != "declined" and not str(v).startswith("error")  # noqa: E731

    rows = []
    for q in map(json.loads, open(GOLD)):
        parsed = qp.understand_query(q["question"])
        filters = {k: parsed[k] for k in ("ticker", "fiscal_year", "fiscal_period") if parsed.get(k) is not None}
        if end := qp.explicit_period_end(q["question"]):
            filters["reporting_period_end"] = end
        if len(parsed.get("tickers") or []) > 1:
            filters["ticker"] = parsed["tickers"]
        if ts.needs_fiscal_year(filters):
            tool, intent = "clarification", "needs_fiscal_year"
        else:
            tool, intent = ts.select_tool(q["question"], None, filters)
        tick = filters.get("ticker")
        tick = set(tick if isinstance(tick, list) else [tick] if tick else [])
        rows.append({"qid": q["qid"], "type": q["type"], "answerable": q["answerable"], "expected_route": EXPECT.get(q.get("route_expected"), q.get("route_expected")),
                     "first_tool": tool, "intent": intent, "use_case_dispatch": planned(q["question"]),
                     "company_recognized": bool(tick) and set(q["tickers"]) <= tick if q["tickers"] else None, "has_period_filter": bool(filters.get("fiscal_year") or filters.get("reporting_period_end"))})
    ans = [r for r in rows if r["answerable"]]
    by = lambda rs, key: dict(sorted(Counter(key(r) for r in rs).items(), key=lambda kv: -kv[1]))  # noqa: E731
    declined_by_rule = [r for r in ans if r["intent"] in ("unsupported_calculation", "unsupported_relationship")]
    out = {"_doc": __doc__.strip().split("\n")[0], "build": a.name, "agent_commit": a.commit,
           "use_case_wording": {"use_cases": len(cases), "exact_presets_recognized": sum(ok(w["exact_preset"]) for w in wording),
                                "same_template_other_companies_recognized": sum(ok(w["same_template_other_companies"]) for w in wording),
                                "rewordings_recognized": sum(w["rewordings_recognized"] for w in wording), "rewordings": sum(len(w["rewordings"]) for w in wording), "per_use_case": wording},
           "gold_set_v2_2_routing": {"questions": len(rows), "answerable": len(ans),
                                     "first_tool_and_intent_answerable": by(ans, lambda r: f'{r["first_tool"]} / {r["intent"]}'),
                                     "expected_route_vs_first_tool_answerable": by(ans, lambda r: f'{r["expected_route"]} -> {r["first_tool"]}'),
                                     "first_tool_matches_expected_route": sum(r["first_tool"] == r["expected_route"] for r in ans),
                                     "marked_unsupported_by_the_rule": {"n": len(declined_by_rule), "by_type": by(declined_by_rule, lambda r: r["type"]), "by_intent": by(declined_by_rule, lambda r: r["intent"])},
                                     "all_companies_recognized": sum(bool(r["company_recognized"]) for r in ans),
                                     "graph_route_questions_dispatched_to_a_use_case": sum(ok(r["use_case_dispatch"]) for r in rows if r["expected_route"] == "graph"),
                                     "graph_route_questions": sum(r["expected_route"] == "graph" for r in rows)},
           "per_question": rows}
    (ROOT / "results" / f"agents_offline_{a.name}.json").write_text(json.dumps(out, indent=1))
    out.pop("per_question")
    for w in out["use_case_wording"]["per_use_case"]:
        w["rewordings"] = [x["dispatched_to"] for x in w["rewordings"]]
    print(json.dumps(out, indent=0))


if __name__ == "__main__":
    main()
