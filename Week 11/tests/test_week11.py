"""Week 11: the run kit's question file, the flatten step and the saved result files."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GOLD = ROOT.parent / "Week 8" / "data" / "benchmark_v2_2.jsonl"


def test_question_file_is_the_gold_set_plus_the_wording_test():
    rows = [json.loads(line) for line in open(ROOT / "run_kit" / "eval_questions.jsonl")]
    gold = [json.loads(line) for line in open(GOLD)]
    assert len(rows) == 197 and len({r["qid"] for r in rows}) == 197
    assert [(r["qid"], r["question"]) for r in rows[:155]] == [(q["qid"], q["question"]) for q in gold]
    assert sum(r["qid"].startswith("W") for r in rows) == 42 and set(rows[0]) == {"qid", "question"}   # no gold answers in the kit


def test_flatten_splits_gold_and_wording_and_lists_failures(tmp_path):
    run = tmp_path / "x.jsonl"
    run.write_text("\n".join(json.dumps(r) for r in [
        {"qid": "EV1-001", "question": "q", "http": 200, "seconds": 1.0, "response": {"status": "SUCCESS", "evidence": []}},
        {"qid": "W1-r1", "question": "q", "http": 200, "seconds": 1.0, "response": {"status": "NO_EVIDENCE"}},
        {"qid": "EV1-002", "question": "q", "http": None, "seconds": 90.0, "error": "TimeoutError"}]))
    out = subprocess.run([sys.executable, str(ROOT / "scripts" / "flatten_agent_run.py"), "--run", str(run)], capture_output=True, text=True, check=True)
    info = json.loads(out.stdout)
    assert (info["gold"], info["wording"], [f["qid"] for f in info["no_response"]]) == (1, 1, ["EV1-002"])
    assert json.loads((tmp_path / "x.gold.jsonl").read_text())["qid"] == "EV1-001"


def test_saved_results_are_consistent_and_hold_no_evidence_text():
    for name in ("baseline", "candidate"):
        d = json.load(open(ROOT / "results" / f"agents_offline_{name}.json"))
        w, g = d["use_case_wording"], d["gold_set_v2_2_routing"]
        assert w["rewordings"] == 30 and w["rewordings_recognized"] == sum(x["rewordings_recognized"] for x in w["per_use_case"])
        assert g["questions"] == 155 and g["answerable"] == 143 and sum(g["first_tool_and_intent_answerable"].values()) == 143
    rec = json.load(open(ROOT / "results" / "agents_package_records.json"))
    assert rec["free_text_generalization"]["questions"] == 12 and "text" not in json.dumps(rec["free_text_generalization"]["per_question"])
    assert rec["presets_full_mode_latest_batch"]["cloud_growth_repeats"] == {"requests": 3, "llm_answer_passed_validation": 1, "evidence_only": 2}


def test_gold_scoring_adds_up():
    d = json.load(open(ROOT / "results" / "agents_runs_1207.json"))
    for name, run in d["runs"].items():
        a, u = run["gold"]["answerable"], run["gold"]["unanswerable"]
        assert a["n"] == 143 and sum(a["outcome"].values()) == 143 and u["n"] + len(u["left_out_stale_gold_label"]) == 12
        assert sum(run["api_status_all_197"].values()) == 197 and sum(run["api_status_gold_155"].values()) == 155
        assert run["wording_test"]["reworded"]["n"] == 30
    g = d["runs"]["candidate-full"]["gold"]["answerable"]["answers_graded"]
    assert g["answered"] == g["correct_on_what_was_asked"] + len(g["wrong"]) + len(g["half_right"]) == 15
    assert g["every_gold_point"] <= g["correct_on_what_was_asked"]


def test_every_grade_has_a_reason_and_per_question_file_has_no_text():
    grades = json.load(open(ROOT / "data" / "answer_grades_candidate_full.json"))["grades"]
    assert all(len(v["note"]) > 10 and v["writer"] in ("llm", "rule") for v in grades.values())
    header = open(ROOT / "results" / "agents_runs_1207_per_question.csv").readline()
    assert "answer_text" not in header and "evidence_text" not in header and ",text" not in header
