"""Week 10: checks on the published result files (the private inputs are not in git, so these read results only)."""
import csv
import json
from pathlib import Path

W10 = Path(__file__).resolve().parent.parent
RES = W10 / "results"
FORBIDDEN = {"question", "answer_text", "value_text", "gold", "answer", "required_points", "quote"}


def test_holdout_hash_and_counts():
    d = json.load(open(RES / "holdout_A_final_v1.json"))
    man = json.load(open(W10.parent / "Week 9" / "results" / "holdout_A_manifest.json"))
    assert d["sealed_file_sha256"] == man["sha256"]
    assert d["questions"] == d["answers_received"] == 40
    n = d["numeric"]
    assert n["accuracy"]["n"] == n["normal"]["n"] + n["stress"]["n"] == n["microsoft"]["n"] + n["other_companies"]["n"] == 30
    assert n["accuracy"]["k"] == n["normal"]["k"] + n["stress"]["k"] == 30 - len(n["misses"])
    assert sum(int(v.split("/")[1]) for v in d["narrative"]["per_question"].values()) == d["narrative"]["points_stated"]["n"]


def test_no_question_or_answer_text_is_published():
    for f in RES.glob("*.csv"):
        cols = set(next(csv.reader(open(f))))
        assert not cols & FORBIDDEN, (f.name, cols & FORBIDDEN)
    assert not list(RES.glob("*.jsonl"))


def test_query_rewrite_arms_are_consistent():
    d = json.load(open(RES / "query_rewrite_arms.json"))
    assert set(d["arms"]) == {"none", "precheck", "rag_llm", "agents", "agents_precheck", "gold"}
    for a in d["arms"].values():
        assert a["rewrites"] == 427 and a["missing"] == 0
        na = a["numeric_accuracy"]
        assert na["n"] == d["number_questions"] == sum(v["n"] for v in a["by_perturbation"].values())
        assert na["k"] == sum(v["k"] for v in a["by_perturbation"].values()) == na["n"] - sum(a["numeric_labels_of_misses"].values())
        assert a["numeric_accuracy_incl_out_of_corpus"]["n"] == na["n"] + 3
    g = d["arms"]["gold"]["numeric_accuracy"]["k"]
    for arm, lost in d["right_under_gold_filters_but_wrong_in_arm"].items():
        p = d["pairwise_number_questions"][f"{arm} vs gold"]
        assert p["only_second_right"] == lost and d["arms"][arm]["numeric_accuracy"]["k"] == g - lost + p["only_first_right"]


def test_holdout_B_and_hand_labels():
    d = json.load(open(RES / "holdout_B_final_v2.json"))
    man = json.load(open(W10.parent / "Week 9" / "results" / "holdout_B_manifest.json"))
    assert d["sealed_file_sha256"] == man["sha256"] and d["questions"] == d["answers_received"] == 30
    nar = d["narrative"]
    assert nar["every_point_stated"]["n"] == nar["normal"]["n"] + nar["stress"]["n"] == 18
    assert nar["every_point_stated_excluding_previewed"]["n"] == 18 - len(nar["previewed_before_run"])
    j = json.load(open(RES / "judge_vs_hand_labels.json"))
    assert j["labels"]["points"] == 126 == j["gpt6sol"]["both_runs"]["points"]
    for judge in ("claude", "gpt6sol"):
        for run in ("final_v1", "narr_long"):
            x = j[judge][run]
            assert x["points"] - x["agree"] == len(x["disagreements"])
            assert all(v["human"] != "stated" and v["judge"] == "stated" for v in x["disagreements"])   # judges only ever over-credit
    c = j["eval_pass_counts_with_hand_labels_applied"]
    assert all(v["with_hand_labels"] <= v["judge_only"] for v in c.values())


def test_clean_pairs_add_up():
    d = json.load(open(RES / "query_rewrite_followups.json"))
    arms = json.load(open(RES / "query_rewrite_arms.json"))["arms"]
    for arm, x in d["clean_vs_messy_numbers"]["arms"].items():
        assert x["both_right"] + x["only_clean_right"] + x["only_rewrite_right"] + x["neither"] == x["pairs"] == 264
        assert x["both_right"] + x["only_rewrite_right"] == arms[arm]["numeric_accuracy"]["k"]
    n = d["narrative_rewrites_judged_by_rag"]
    for arm in ("precheck", "agents"):
        a = n["arms"][arm]
        assert a["answers_citing_a_gold_filing"]["n"] + a["answers_citing_only_other_filings"]["n"] == a["answered"]
        assert not a["citation_flag_differs_from_ours"] and not a["answered_flag_differs_from_our_file"]


def test_xbrl_manifests():
    for S, n in (("A", 150), ("C", 100), ("C2", 100)):
        d = json.load(open(RES / f"xbrl_set_{S}_manifest.json"))
        c = d["checks"]
        assert d["questions"] == n and d["builder"]["commit"] == "6b7d53b" and len(d["sha256"]) == 64 and len(d["seed"]["sha256_of_seed"]) == 64
        assert d["metric_rows"]["sha256"].startswith("7c7bb541") and c["rule_a_overlap_by_concept"] == c["rule_a_overlap_by_value"] == c["duplicates_within_set"] == 0
        for k in ("rule_d_precision_floor_equals_printed_digits", "rule_d_asked_unit_equals_table_scale", "gold_value_equals_printed_figure", "questions_well_formed"):
            assert c[k] == f"{n}/{n}", k
        g = c["grader_dry_run"]
        assert g["perfect_answer_in_the_asked_unit"]["passed"] == n and g["sign_flipped"]["passed"] == 0 and g["value_off_by_1_percent_or_5_cents_per_share"]["passed"] == 0
        assert "seed.txt" not in json.dumps(d) and "question" not in {k for k in d if k != "questions"}
    assert "by_company" not in json.load(open(RES / "xbrl_set_C_manifest.json"))
    c, c2 = (json.load(open(RES / f"xbrl_set_{S}_manifest.json")) for S in ("C", "C2"))
    assert c["status"].startswith("RETIRED") and c2["replaces"]["sha256"] == c["sha256"] != c2["sha256"]
    assert c2["seed"]["sha256_of_seed"] != c["seed"]["sha256_of_seed"] and "by_company" not in c2


def test_xbrl_B_score():
    d = json.load(open(RES / "xbrl_B_final_v1.json"))
    assert d["question_file_sha256"] == json.load(open(RES / "xbrl_set_A_manifest.json"))["sha256"] and d["questions"] == 150
    p = d["gold_vs_precheck_filters"]
    assert p["both_right"] + p["only_gold_filters_right"] + p["only_precheck_right"] + p["neither"] == 150
    for cfg, x in d["configs"].items():
        s = x["numeric_accuracy_strict"]
        assert s["n"] == 150 == sum(x["labels"].values()) and x["declined"] + x["answered"]["k"] == 150
        assert s["k"] == sum(v["k"] for v in x["by_company"].values()) == x["answered"]["k"] - x["wrong_answers_given"]
        assert x["numeric_accuracy_sign_insensitive_on_cash_outflow"]["k"] == s["k"] + x["cash_outflow_questions"]["wrong_sign"]
        assert not x["differs_from_rags_own_grader"]
    assert d["configs"]["gold"]["numeric_accuracy_strict"]["k"] == p["both_right"] + p["only_gold_filters_right"]


def test_holdout_hand_labels():
    d = json.load(open(RES / "holdout_narrative_hand_labels.json"))
    assert d["between_the_two_raters"]["points"] == 75 and d["between_the_two_raters"]["agree"] == 75 - len(d["points_the_raters_split_on"])
    assert d["judge_vs_consensus"]["all"]["agree"] == d["judge_vs_consensus"]["batch_A_final_v1"]["agree"] + d["judge_vs_consensus"]["batch_B_final_v2"]["agree"]
    a, b = (json.load(open(RES / f)) for f in ("holdout_A_final_v1.json", "holdout_B_final_v2.json"))
    assert d["answers_with_every_point"]["A"]["judge"] == a["narrative"]["every_point_stated"]["k"] and d["points_stated"]["A"]["judge"] == a["narrative"]["points_stated"]["k"]
    assert d["answers_with_every_point"]["B"]["judge"] == b["narrative"]["every_point_stated"]["k"] and d["points_stated"]["B"]["judge"] == b["narrative"]["points_stated"]["k"]


def test_xbrl_C2_score():
    d = json.load(open(RES / "xbrl_C2_final_v1.json"))
    assert d["question_file_sha256"] == json.load(open(RES / "xbrl_set_C2_manifest.json"))["sha256"] and d["questions"] == 100
    for x in d["configs"].values():
        assert x["numeric_accuracy_strict"]["n"] == 100 == sum(x["labels"].values()) and not x["differs_from_rags_own_grader"]
    w = json.load(open(RES / "xbrl_wrong_value_review.json"))
    for name in ("B", "C2"):
        sc = json.load(open(RES / f"xbrl_{name}_final_v1.json"))
        for cfg, x in w["sets"][name]["configs"].items():
            assert x["strict_right"] == sc["configs"][cfg]["numeric_accuracy_strict"]["k"]
            assert x["wrong_value_or_imprecise"] == sum(x["by_kind"].values()) == sc["configs"][cfg]["labels"].get("wrong_value", 0) + sc["configs"][cfg]["labels"].get("too_imprecise", 0)
            assert "other" not in x["by_kind"]


def test_frozen_vs_full():
    d = json.load(open(RES / "xbrl_A_vs_B.json"))
    a, b = (json.load(open(RES / f"xbrl_{S}_final_v1.json")) for S in "AB")
    assert a["question_file_sha256"] == b["question_file_sha256"]
    for cfg, x in d["configs"].items():
        assert x["both_right"] + x["only_frozen_right"] + x["only_full_right"] + x["neither"] == 150
        assert x["frozen"]["k"] == a["configs"][cfg]["numeric_accuracy_strict"]["k"] == x["both_right"] + x["only_frozen_right"]
        assert x["full"]["k"] == b["configs"][cfg]["numeric_accuracy_strict"]["k"] == x["both_right"] + x["only_full_right"]
        assert sum(v["frozen"] for v in x["by_company"].values()) == x["frozen"]["k"]
        assert not a["configs"][cfg]["differs_from_rags_own_grader"]


def test_suites_DE():
    d = json.load(open(RES / "suites_DE_1117.json"))
    for run, x in d["D_messy_wording"]["runs"].items():
        n = x["numeric_accuracy"]
        assert x["rewrites"] == 427 and x["missing"] == 0 and n["n"] == 264 == sum(v["n"] for v in x["by_perturbation"].values())
        assert n["k"] == 264 - sum(x["numeric_labels_of_misses"].values())
        s = d["D_messy_wording"]["same_label_as_the_1122_rerun"][run]
        assert n["k"] - s["right_only_1117"] + s["right_only_1122"] == x["same_arm_on_fixed_index_1122"]["k"]
    for x in d["E_abstention"]["runs"].values():
        assert x["items"] == 56 and x["must_decline"]["n"] == 51 and x["false_premise_answered"]["n"] == 5


def test_bare_section_id_citation_counts_when_that_section_was_retrieved():
    """12/03: GraphRAG's Exhibit 21 rows carry a minted section_id "<accession>:ex-21". Cited without the "section:" prefix
    it used to be read as a RAG chunk id and marked as not retrieved."""
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "Week 8"))
    from kpmg_eval.keys import provenance_key
    from kpmg_eval.metrics.citation import score_citations
    row = {"chunk_id": None, "section_id": "0000000000-26-000001:ex-21", "metadata": {}}
    retrieved = {provenance_key(row): "Example Ireland Unlimited Company is a subsidiary."}
    for cite in ("0000000000-26-000001:ex-21", "section:0000000000-26-000001:ex-21"):
        assert score_citations([{"text": "It is a subsidiary.", "cites": [cite]}], retrieved)["citation_validity"] == 1.0
    assert score_citations([{"text": "It is a subsidiary.", "cites": ["0000000000-26-000009:ex-21"]}], retrieved)["citation_validity"] == 0.0
    chunk = {"chunk:c1": "Revenue was 70,066."}                      # RAG's bare chunk ids are read as before
    assert score_citations([{"text": "Revenue was 70,066.", "cites": ["c1"]}], chunk) == {"citation_validity": 1.0, "numeric_support": 1.0, "unsupported_claims": []}
