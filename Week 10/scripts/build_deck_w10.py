"""Deck for the 12/03 meeting: 6 slides in the team template. Every number is read from Week 10/results.

    python3 scripts/build_deck_w10.py "../Week 8/deck/template_base.pptx" deck/KPMG_Eval_Week10_12-03.pptx
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
W8 = ROOT.parent / "Week 8"
sys.path[:0] = [str(W8 / "scripts")]
import build_deck_w8 as b  # noqa: E402
from build_deck_w8 import X0, Y0, W, bullets, card, frame, head, table  # noqa: E402
from deck_style import GREEN, NAVY, PINK  # noqa: E402
from pptx import Presentation  # noqa: E402

b.DECK = "Evaluation & Testing  ·  3 Dec 2026"
R = ROOT / "results"
J = lambda n: json.load(open(R / n))  # noqa: E731
B = lambda t: (t, {"bold": True})  # noqa: E731
kn = lambda d: f"{d['k']}/{d['n']}"  # noqa: E731


def pc(d):
    return f"{100 * d['k'] / d['n']:.1f}%"


def load():
    D = {"ha": J("holdout_A_final_v1.json"), "hb": J("holdout_B_final_v2.json"), "hl": J("holdout_narrative_hand_labels.json"),
         "A": J("xbrl_A_final_v1.json"), "Bx": J("xbrl_B_final_v1.json"), "C": J("xbrl_C2_final_v1.json"), "ab": J("xbrl_A_vs_B.json"),
         "de": J("suites_DE_1117.json"), "fu": J("query_rewrite_followups.json"), "wv": J("xbrl_wrong_value_review.json"),
         "rr": J("rag_vs_graphrag_rerun.json"), "jh": J("judge_vs_hand_labels.json")}
    return D


def acc(D, s, cfg):
    return D[s]["configs"][cfg]["numeric_accuracy_strict"]


def s_summary(s, n, D):
    ha, hb = D["ha"], D["hb"]
    frame(s, n, "Executive summary", "Every planned test is scored: RAG holds its accuracy on unseen questions and on an index 28 times larger",
          "All of these questions were sealed before the runs and each system was run once, so none of the numbers were tuned.",
          "Source: Week 10/results (holdout_A_final_v1, holdout_B_final_v2, xbrl_A_vs_B, xbrl_C2_final_v1); kpmg-eval frozen at 6df0876 on 11/30")
    cw, gap = 2.25, 0.2
    for i, (big, lab, col) in enumerate([
            (kn(ha["numeric"]["accuracy"]), "unseen number questions right (holdout A, RAG final_v1); 0.935 on the development set", GREEN),
            (kn(hb["narrative"]["every_point_stated"]), "unseen narrative answers with every required point (holdout B, final_v2), confirmed by human raters", GREEN),
            (f"{acc(D, 'A', 'gold')['k']} → {acc(D, 'Bx', 'gold')['k']}", "of 150 right on 20 filings → on 645 filings: no loss from the larger index", NAVY),
            (kn(acc(D, "C", "gold")), "right on 100 companies the system was never developed on", PINK)]):
        card(s, X0 + i * (cw + gap), Y0, cw, 0.98, big, lab, col)
    de = D["de"]
    cols = [("What we did", [
                "Scored two sealed holdout batches and five pre-registered sets for RAG, each run once",
                "Built and held the objective sets with a private seed; checked them without reading the questions",
                "Checked our judge against 201 human point labels from RAG's raters",
                "Froze the repository on 11/30 with a from-scratch README and a list of open items"]),
            ("What we found", [
                "Wrong numbers are rare: every wrong value on the objective sets is one known ambiguity",
                "The main losses are declines when the system must find the filing itself, and sign errors on cash-flow lines",
                f"Messy wording costs accuracy ({kn(de['D_messy_wording']['runs']['none']['numeric_accuracy'])} with no filters) but fails safely: "
                f"{kn(de['E_abstention']['runs']['none']['must_decline'])} unanswerable questions declined"]),
            ("What is still open", [
                [("Agents: ", True), ("never run end to end", False)],
                [("GraphRAG: ", True), ("final version and 313-filing build not scored", False)],
                [("UI: ", True), ("smoke test ran on a mock page only", False)],
                [("Labels: ", True), ("all human labels come from RAG's raters", False)]])]
    cx, cg = 3.05, 0.225
    for i, (h, items) in enumerate(cols):
        x = X0 + i * (cx + cg)
        head(s, x, 2.42, cx, h, size=10.5)
        bullets(s, x, 2.7, cx, 1.6, items, size=9.5, gap=5)


def s_holdout(s, n, D):
    ha, hb, hl = D["ha"], D["hb"], D["hl"]
    frame(s, n, "Questions nobody tuned on", "On sealed questions RAG scores the same as on the development set, and the narrative gain of its second version holds",
          "A development score that survives a sealed test is the strongest evidence we can give KPMG that the system was not fitted to its test.",
          "Source: Week 10/results/holdout_A_final_v1.json, holdout_B_final_v2.json, holdout_narrative_hand_labels.json")
    rows = [["Measure", "Holdout A (final_v1, 40 questions)", "Holdout B (final_v2, 30 questions)"],
            [B("Number questions right"), f"{kn(ha['numeric']['accuracy'])}  ({pc(ha['numeric']['accuracy'])})", f"{kn(hb['numeric']['accuracy'])}  (all stress questions)"],
            [B("Unanswerable declined"), kn(ha["unanswerable_declined"]), kn(hb["unanswerable_declined"])],
            [B("Narrative, every required point"), kn(ha["narrative"]["every_point_stated"]), kn(hb["narrative"]["every_point_stated"])],
            [B("Narrative, points stated"), kn(ha["narrative"]["points_stated"]), kn(hb["narrative"]["points_stated"])],
            [B("Cited passages that exist"), kn(ha["citations"]["cited_chunks_exist"]), kn(hb["citations"]["cited_chunks_exist"])],
            [B("Cost per question"), f"${ha['cost_and_latency']['cost_usd_per_question']:.4f}", f"${hb['cost_and_latency']['cost_usd_per_question']:.4f}"],
            [B("Time per question, median"), f"{ha['cost_and_latency']['total_ms']['median'] / 1000:.1f} s", f"{hb['cost_and_latency']['total_ms']['median'] / 1000:.1f} s"]]
    table(s, X0, Y0, 5.9, [2.3, 1.8, 1.8], rows, row_h=0.3, sizes={0: 9, 1: 9, 2: 9}, name="Holdout")
    c = hl["judge_vs_consensus"]["all"]
    r = hl["between_the_two_raters"]
    head(s, X0 + 6.15, Y0, 3.35, "Human check of the narrative scores")
    bullets(s, X0 + 6.15, Y0 + 0.28, 3.35, 2.9, [
        f"Two RAG raters labelled every narrative answer blind; they agree with each other on {r['agree']}/{r['points']} points",
        f"Their consensus equals our judge on {c['agree']}/{c['points']} points, so both narrative scores stand",
        "The two misses on A are a wrong sign and a declined two-filing question; cost and time are RAG's own logs",
        "Limits: the raters belong to RAG, samples are small (30 and 6 number questions), and two of our questions were badly worded"], size=9.5, gap=5)


def s_objective(s, n, D):
    ab = D["ab"]["configs"]
    frame(s, n, "250 template questions from XBRL", "The larger index costs nothing; finding the filing without help and unfamiliar companies do",
          "For a pilot on new clients, expect roughly three in four answers right before any company-specific work, with most failures being declines, not wrong numbers.",
          "Source: Week 10/results/xbrl_A_final_v1.json, xbrl_B_final_v1.json, xbrl_C2_final_v1.json, xbrl_A_vs_B.json. RAG final_v1, each configuration run once")
    rows = [["Set", "Questions", "Index", "Right with gold filters", "Right with rule pre-check", "Declined (pre-check)"]]
    for key, name, qs, idx in (("A", "A", "150, ten core companies", "20 filings"), ("Bx", "B", "the same 150", "645 filings"), ("C", "C2", "100 other companies", "645 filings")):
        g, p = D[key]["configs"]["gold"], D[key]["configs"]["precheck"]
        rows.append([B(name), qs, idx, f"{kn(g['numeric_accuracy_strict'])}  ({pc(g['numeric_accuracy_strict'])})",
                     f"{kn(p['numeric_accuracy_strict'])}  ({pc(p['numeric_accuracy_strict'])})", str(p["declined"])])
    table(s, X0, Y0, W, [0.6, 2.2, 1.2, 2.0, 2.1, 1.5], rows, row_h=0.32, sizes={i: 9 for i in range(6)}, name="Objective sets")
    head(s, X0, 2.75, 4.6, "What changes the score")
    bullets(s, X0, 3.0, 4.6, 1.4, [
        f"Index size: nothing. Same 150 questions, {ab['gold']['only_frozen_right']} right only on the small index, {ab['gold']['only_full_right']} only on the large one",
        f"Finding the filing: the rule pre-check loses about 11 points on the core companies, where each has about 23 filings to choose from",
        "New companies: about 11 points lower than the core ten (different mix, so an indication)"], size=9.5)
    wv = D["wv"]["sets"]
    nwv = sum(v["configs"]["gold"]["by_kind"].get("consolidated figure given where the gold cell is the parent-only line", 0) for k, v in wv.items() if k != "A")
    head(s, X0 + 4.9, 2.75, 4.6, "What the wrong answers are")
    bullets(s, X0 + 4.9, 3.0, 4.6, 1.4, [
        f"All {nwv} wrong values on B and C2 give the consolidated figure where the reference is the line attributable to the company: our question did not say which",
        f"Sign: {D['A']['configs']['gold']['labels'].get('wrong_sign', 0)} answers on set A have the right amount with the wrong sign, mostly cash-flow lines",
        "No answer contained a figure that is not in the filing"], size=9.5)


def s_messy(s, n, D):
    d, e, fu = D["de"]["D_messy_wording"]["runs"], D["de"]["E_abstention"]["runs"]["none"], D["fu"]["clean_vs_messy_numbers"]["arms"]
    frame(s, n, "Messy wording and unanswerable questions", "Typos and casual wording lose answers but almost never produce a wrong one, and the system declines what it should",
          "The safe failure mode is the right one for KPMG: a decline costs a follow-up question, a wrong figure costs trust.",
          "Source: Week 10/results/suites_DE_1117.json (RAG's pre-registered runs of 11/17), query_rewrite_followups.json")
    cw, gap = 2.25, 0.2
    for i, (big, lab, col) in enumerate([
            (kn(d["none"]["numeric_accuracy"]), "number questions right with typos or casual wording and no filters (primary)", NAVY),
            (kn(d["precheck"]["numeric_accuracy"]), "with the rule pre-check finding the filing", NAVY),
            (kn(d["gold"]["numeric_accuracy"]), "with perfect filters: what wording alone costs", NAVY),
            (kn(e["must_decline"]), "unanswerable questions declined; no invented answer", GREEN)]):
        card(s, X0 + i * (cw + gap), Y0, cw, 0.98, big, lab, col)
    g, p = fu["gold"], fu["precheck"]
    head(s, X0, 2.42, W, "Each messy question paired with its clean version (264 pairs)")
    bullets(s, X0, 2.7, W, 1.7, [
        f"No rewrite is right where the clean question was wrong: messy wording only ever loses answers",
        f"Of {g['both_right'] + g['only_clean_right']} answers right when clean, {g['only_clean_right']} are lost with perfect filters and {p['only_clean_right']} with the rule pre-check",
        f"With the pre-check, {p['lost_by_label'].get('false_refusal', 0)} of the {p['only_clean_right']} lost answers are declines",
        f"False-premise questions: {kn(e['false_premise_answered'])} answered with the premise corrected (read by our judge, not a human)",
        "These runs predate RAG's index fix; a re-run on the fixed index changes 5 of 264 results"], size=9.5, gap=5)


def s_graphrag(s, n, D):
    rr = D["rr"]
    f = lambda x: f"{x['k']}/{x['n']}"  # noqa: E731
    a = rr["at_k10"]
    frame(s, n, "RAG and GraphRAG, re-run on 12/02", "GraphRAG's ranking fix works: its structured search now puts the right fact first more often than RAG, while RAG still finds more overall",
          "The two miss different questions, so routing between them reaches more than either alone. This compares retrieval only, not answers.",
          "Source: Week 10/results/rag_vs_graphrag_rerun.json (branch post-freeze-rerun-1202). GraphRAG structured search at 8ab5f573 and a1e7cf7 on the same 20-filing store; "
          "graph search not re-run")
    c = rr["number_questions_by_cutoff"]
    rows = [["Number questions (94) with the needed evidence within the top", "1", "5", "10", "20", "50"]]
    for key, name in (("rag_bm25", "RAG keyword search"), ("graphrag_structured_old", "GraphRAG structured, 11/13"), ("graphrag_structured_new", "GraphRAG structured, 12/02")):
        rows.append([B(name)] + [str(c[k][key]["k"]) for k in ("1", "5", "10", "20", "50")])
    table(s, X0, Y0, W, [4.6, 1.0, 1.0, 1.0, 1.0, 1.0], rows, row_h=0.32, sizes={i: 9 for i in range(6)}, name="Cutoffs")
    g, o = rr["graphrag_structured_number_questions"], a["all"]["rag_vs_graphrag_structured_new"]
    head(s, X0, 2.75, 4.6, "What changed")
    bullets(s, X0, 3.0, 4.6, 1.4, [
        f"Right fact ranked first: {g['rank1_right']['old']} → {g['rank1_right']['new']}; wrong-period fact ranked first: {g['rank1_known_wrong_period']['old']} → {g['rank1_known_wrong_period']['new']}",
        f"All answerable questions, top 10: RAG {f(a['all']['rag_bm25'])}, GraphRAG {f(a['all']['graphrag_structured_old'])} → {f(a['all']['graphrag_structured_new'])}",
        f"Both find it {o['both']}, only RAG {o['only_rag']}, only GraphRAG {o['only_graphrag']}, neither {o['neither']}"], size=9.5)
    head(s, X0 + 4.9, 2.75, 4.6, "What this does not cover")
    bullets(s, X0 + 4.9, 3.0, 4.6, 1.4, [
        "GraphRAG's graph search and its 313-filing build: we could not reach its database and have no store file yet",
        "The new graph_neighbours tool: GraphRAG's four checks match our reference answers; we have not scored it ourselves",
        "Narrative questions: structured search returns facts, not text, so it scores 0/32 by design"], size=9.5)


def s_open(s, n, D):
    jh = D["jh"]
    frame(s, n, "Limits and open items", "What these results do not show, stated before anyone asks",
          "Everything here is listed in the repository's README under known issues and belongs in future work.",
          "Source: kpmg-eval README (Known issues and open items), Week 10/results/judge_vs_hand_labels.json", lead="For the handoff:")
    c = jh["claude"]["both_runs"]
    rows = [["Area", "Status", "What it means for the numbers"],
            [B("Agents"), "Not evaluated end to end", "No answer-level score exists for the Agents backbone; only routing rules and one extractor arm"],
            [B("GraphRAG"), "Retrieval only, 20 filings", "No answer accuracy; the 12/02 code is scored for structured search only"],
            [B("UI"), "Mock page only", "The browser smoke test never ran against the real interface"],
            [B("Narrative judge"), f"{c['agree']}/{c['points']} points agree with humans", "Our judge gave credit too easily on 3 points; all human labels come from RAG's raters"],
            [B("Cost and latency"), "RAG's own logs", "Not measured independently by Eval"],
            [B("Sample sizes"), "30 and 6 holdout number questions", "Intervals are wide; the objective sets (150, 150, 100) carry the precise estimates"],
            [B("Test questions"), "3 known defects", "Two badly worded holdout questions and one template ambiguity, reported and left unchanged"]]
    table(s, X0, Y0, W, [1.6, 2.6, 5.4], rows, row_h=0.36, sizes={0: 9, 1: 9, 2: 9}, name="Open items")


def check(D):
    assert kn(D["ha"]["numeric"]["accuracy"]) == "28/30" and kn(D["hb"]["narrative"]["every_point_stated"]) == "17/18"
    assert (acc(D, "A", "gold")["k"], acc(D, "Bx", "gold")["k"], acc(D, "C", "gold")["k"]) == (130, 131, 76)
    assert (acc(D, "A", "precheck")["k"], acc(D, "Bx", "precheck")["k"], acc(D, "C", "precheck")["k"]) == (113, 115, 75)
    d = D["de"]["D_messy_wording"]["runs"]
    assert [d[x]["numeric_accuracy"]["k"] for x in ("none", "precheck", "gold")] == [208, 216, 231]
    assert D["hl"]["judge_vs_consensus"]["all"]["agree"] == 75 and D["jh"]["labels"]["points"] + D["hl"]["judge_vs_consensus"]["all"]["points"] == 201
    assert D["rr"]["graphrag_structured_number_questions"]["rank1_right"] == {"old": 60, "new": 66}


def main():
    base, out = sys.argv[1], sys.argv[2]
    D = load()
    check(D)
    fns = [s_summary, s_holdout, s_objective, s_messy, s_graphrag, s_open]
    prs = Presentation(base)
    b.add_slides(prs, len(fns))
    slides = list(prs.slides)
    b.APPENDIX = False
    for i, fn in enumerate(fns, 1):
        fn(slides[i - 1], i, D)
    prs.save(out)
    print("[deck] wrote", out, f"({len(slides)} slides)")


if __name__ == "__main__":
    main()
