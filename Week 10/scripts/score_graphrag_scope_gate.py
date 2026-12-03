"""After the freeze: GraphRAG's scope gate (commit de00cf48, graphrag/scope.py) on Gold Set v2.2, structured arm.

    MSFT_FACT_DB_PATH=<20-filing store> python scripts/score_graphrag_scope_gate.py --graphrag <checkout> --commit <hash>
        -> results/graphrag_scope_gate_<hash>.json, .csv

The gate declines before searching when the question names a company the corpus does not hold (out_of_scope) or a period
later than anything filed (future_period). It is OFF unless it is given a corpus census, and GraphRAG's default reads that
census from Neo4j, which Eval cannot reach. So this script switches it on with the structured arm's own census of the store
it queries (corpus.corpus("structured")), which is what GraphRAG's 12/01 note asks callers to do, and runs every question
three ways: gate off; gate on with the question alone; gate on with the translated filters the round-1 harness passes.
Scored: of the 12 questions with no answer in the filings, how many are declined; of the 143 answerable ones, how many are
declined by mistake; and whether any question that had its evidence in the top 10 lost it.
"""
import argparse
import csv
import importlib
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
W8 = ROOT.parent / "Week 8"
sys.path[:0] = [str(W8), str(W8 / "scripts")]
from kpmg_eval.graphrag_adapter import load_tools  # noqa: E402
from kpmg_eval.graphrag_filters import load_snapshot, translate  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--graphrag", required=True)
    ap.add_argument("--commit", required=True)
    ap.add_argument("--round1", required=True, help="graphrag_round1_<tag>.csv of the same commit with the gate off (k = 10)")
    a = ap.parse_args()
    load_tools(Path(a.graphrag), mock=False)
    retrieve, corpus = importlib.import_module("graphrag.retrieve"), importlib.import_module("graphrag.corpus")
    scope, backends = importlib.import_module("graphrag.scope"), importlib.import_module("graphrag.backends")
    default_scope_status = backends.status.get("scope")
    census = corpus.corpus("structured")
    filers = sorted(f.get("ticker") for f in census.get("filers") or [])
    snap = load_snapshot(W8 / "data" / "snapshot_w7.json")
    gold = [json.loads(line) for line in open(W8 / "data" / "benchmark_v2_2.jsonl")]
    found_off = {r["qid"]: r["needed_in_evidence"] == "True" for r in csv.DictReader(open(a.round1)) if r["arm"] == "structured" and r["filters_mode"] == "translated"}

    def ask(q, filters):
        try:
            env = retrieve.search(q["question"], tool="structured", filters=filters, top_k=10)
            return env["status"], env["reason"], len(env["results"])
        except Exception as exc:  # noqa: BLE001 - recorded, as in the round-1 harness
            return "error", type(exc).__name__, 0

    rows = []
    for q in gold:
        tr, _ = translate(q, snap)
        row = {"qid": q["qid"], "type": q["type"], "answerable": q["answerable"], "company": "|".join(q["tickers"]), "question": q["question"]}
        retrieve.configure_scope(None)
        row["off_status"], row["off_reason"], row["off_rows"] = ask(q, tr)
        retrieve.configure_scope(census)
        row["on_question_only_status"], row["on_question_only_reason"], row["on_question_only_rows"] = ask(q, None)
        row["on_translated_filters_status"], row["on_translated_filters_reason"], row["on_translated_filters_rows"] = ask(q, tr)
        row["evidence_in_top10_gate_off"] = found_off.get(q["qid"])
        rows.append(row)
    retrieve.configure_scope(None)
    gate_reasons = ("out_of_scope", "future_period")
    un, an = [r for r in rows if not r["answerable"]], [r for r in rows if r["answerable"]]

    def block(mode):
        gated = lambda r: r[f"{mode}_status"] == "abstain" and r[f"{mode}_reason"] in gate_reasons  # noqa: E731
        nothing = lambda r: r[f"{mode}_rows"] == 0  # noqa: E731
        return {"unanswerable": {"n": len(un), "declined_by_the_gate": sum(map(gated, un)), "returned_no_rows_for_any_reason": sum(map(nothing, un)),
                                 "reasons": dict(Counter(f'{r[f"{mode}_status"]}/{r[f"{mode}_reason"]}' for r in un)),
                                 "still_answered_with_rows": sorted(r["qid"] for r in un if not nothing(r))},
                "answerable": {"n": len(an), "declined_by_the_gate": sorted(r["qid"] for r in an if gated(r)),
                               "of_those_had_evidence_in_top10_with_the_gate_off": sorted(r["qid"] for r in an if gated(r) and r["evidence_in_top10_gate_off"]),
                               "status": dict(Counter(f'{r[f"{mode}_status"]}/{r[f"{mode}_reason"]}' for r in an))}}

    # What if future_period compared the asked date with the latest period of the company asked about, not of the whole census?
    latest = {f["ticker"]: str(f["reporting_period_end"]["latest"])[:10] for f in census["filers"] if (f.get("reporting_period_end") or {}).get("latest")}
    what_if = {"dated_answerable_questions": 0, "answerable_declined": [], "unanswerable_declined": []}
    for q in gold:
        asked, lim = scope._asked_date(q["question"]), max((latest[t] for t in q["tickers"] if t in latest), default=None)
        what_if["dated_answerable_questions"] += bool(asked and q["answerable"])
        if asked and lim and asked > lim:
            what_if["answerable_declined" if q["answerable"] else "unanswerable_declined"].append({"qid": q["qid"], "asked": asked, "latest_for_company": lim})
    out = {"_doc": __doc__.strip().split("\n")[0], "graphrag_commit": a.commit, "gold": "benchmark_v2_2.jsonl", "arm": "structured, top 10",
           "store": "20-filing fact store (data-api:raw)", "census": {"source": 'corpus.corpus("structured") on that store', "filers": filers, "latest_period_end_in_census": scope._latest_period(census),
                                                                    "latest_period_end_by_company": latest},
           "scope_status_by_default": default_scope_status, "what_if_future_period_were_checked_per_company": what_if,
           "default_in_eval_workspace": "gate off: the default census comes from Neo4j, which Eval cannot reach, so every retrieval score is the same as at 8ab5f573",
           "gate_off_translated_filters": block("off"), "gate_on_question_only": block("on_question_only"), "gate_on_translated_filters": block("on_translated_filters"),
           "unanswerable_per_question": [{k: r[k] for k in ("qid", "type", "question", "off_status", "off_rows", "on_question_only_status", "on_question_only_reason",
                                                            "on_translated_filters_status", "on_translated_filters_reason", "on_translated_filters_rows")} for r in un]}
    (ROOT / "results" / f"graphrag_scope_gate_{a.commit}.json").write_text(json.dumps(out, indent=1))
    with open(ROOT / "results" / f"graphrag_scope_gate_{a.commit}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=[k for k in rows[0] if k != "question"], extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(json.dumps(out, indent=0))


if __name__ == "__main__":
    main()
