"""Final presentation, Evaluation & Testing (12/14): 10 slides (one is the 63-second demo video) + 6 backup; no text under 16 pt.
The talk is timed in the notes: the build fails if the script plus the video would run past 9:30.

    python3 build_final_deck.py   -> KPMG_Eval_Final_Presentation.pptx

Every number is read from the result files in Week 10/results and Week 11/results; the script is in the speaker notes.
"""
import json
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
J = lambda p: json.load(open(HERE.parent / p))  # noqa: E731
NAVY, PINK, INK, GREY, PALE, GREEN, AMBER, WHITE = "2F3A8F", "C83C6E", "1F2430", "6B7280", "E9ECF7", "2E8B57", "C98A1B", "FFFFFF"
FONT = "Calibri"
rgb = RGBColor.from_string
TEAM = "Thomas Song · Binyu Wang · Shenyi Feng · Fei Huang · Shuhan Bian · Yupin Wang · Ruofei Duan · Bo Yuan"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]


def text(s, x, y, w, h, t, size, color=INK, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    tf = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame
    tf.word_wrap, tf.vertical_anchor = True, anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, line in enumerate(t if isinstance(t, list) else [t]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment, p.space_after = align, Pt(size * 0.5)
        r = p.add_run()
        r.text = line
        f = r.font
        f.size, f.bold, f.name, f.color.rgb = Pt(size), bold, FONT, rgb(color)


def box(s, x, y, w, h, fill=PALE):
    b = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    b.adjustments[0] = 0.06
    b.fill.solid()
    b.fill.fore_color.rgb = rgb(fill)
    b.line.fill.background()
    b.shadow.inherit = False


def slide(kicker, headline, notes):
    s = prs.slides.add_slide(BLANK)
    text(s, 0.7, 0.4, 12, 0.4, kicker.upper(), 16, PINK, bold=True)
    text(s, 0.7, 0.8, 12, 1.2, headline, 30, NAVY, bold=True)
    s.notes_slide.notes_text_frame.text = notes
    return s


def stat(s, x, y, w, h, big, label, color=NAVY, size=40):
    """Callout: big number on the left, label beside it."""
    box(s, x, y, w, h)
    text(s, x + 0.25, y, 1.9, h, big, size, color, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    text(s, x + 2.2, y, w - 2.4, h, label, 18, INK, anchor=MSO_ANCHOR.MIDDLE)


def chart(s, kind, x, y, w, h, cats, series, colors, maxv=None, fmt="0", legend=True, labels=True, label_pos=XL_LABEL_POSITION.OUTSIDE_END, label_color=None):
    cd = CategoryChartData()
    cd.categories = cats
    for name, vals in series:
        cd.add_series(name, vals)
    ch = s.shapes.add_chart(kind, Inches(x), Inches(y), Inches(w), Inches(h), cd).chart
    ch.font.size, ch.font.name, ch.has_title = Pt(16), FONT, False
    ch.has_legend = legend and len(series) > 1
    if ch.has_legend:
        ch.legend.position, ch.legend.include_in_layout, ch.legend.font.size = XL_LEGEND_POSITION.TOP, False, Pt(16)
    va = ch.value_axis
    va.visible, va.has_major_gridlines, va.minimum_scale = False, False, 0
    if maxv:
        va.maximum_scale = maxv
    ch.category_axis.format.line.color.rgb = rgb("BBBBBB")
    ch.category_axis.tick_labels.font.size = Pt(16)
    plot = ch.plots[0]
    line = kind == XL_CHART_TYPE.LINE_MARKERS
    stacked = kind in (XL_CHART_TYPE.COLUMN_STACKED, XL_CHART_TYPE.BAR_STACKED)
    if not line:
        plot.gap_width, plot.overlap = 50, (100 if stacked else -5)
    if kind == XL_CHART_TYPE.BAR_CLUSTERED:
        ch.category_axis.reverse_order = True   # first category on top
    if labels:
        plot.has_data_labels = True
        dl = plot.data_labels
        dl.font.size, dl.font.bold, dl.number_format, dl.number_format_is_linked = Pt(18), True, fmt, False
        if not line:
            dl.position = label_pos
        if label_color:
            dl.font.color.rgb = rgb(label_color)
    for ser, col in zip(plot.series, colors):
        if isinstance(col, list):
            for i, c in enumerate(col):
                ser.points[i].format.fill.solid()
                ser.points[i].format.fill.fore_color.rgb = rgb(c)
        elif line:
            ser.smooth = False
            ser.format.line.color.rgb, ser.format.line.width = rgb(col), Pt(3)
            ser.marker.format.fill.solid()
            ser.marker.format.fill.fore_color.rgb = rgb(col)
            ser.marker.format.line.color.rgb = rgb(col)
        else:
            ser.format.fill.solid()
            ser.format.fill.fore_color.rgb = rgb(col)
    return ch


def error_bars(ch, plus, minus):
    """95% intervals as custom error bars on the first series (python-pptx has no API for them)."""
    from lxml import etree
    C, A = "http://schemas.openxmlformats.org/drawingml/2006/chart", "http://schemas.openxmlformats.org/drawingml/2006/main"
    lit = lambda vals: f'<c:numLit><c:ptCount val="{len(vals)}"/>' + "".join(f'<c:pt idx="{i}"><c:v>{v:.4f}</c:v></c:pt>' for i, v in enumerate(vals)) + "</c:numLit>"  # noqa: E731
    xml = (f'<c:errBars xmlns:c="{C}" xmlns:a="{A}"><c:errDir val="y"/><c:errBarType val="both"/><c:errValType val="cust"/><c:noEndCap val="0"/>'
           f'<c:plus>{lit(plus)}</c:plus><c:minus>{lit(minus)}</c:minus><c:spPr><a:ln w="28575"><a:solidFill><a:srgbClr val="{INK}"/></a:solidFill></a:ln></c:spPr></c:errBars>')
    ser = ch.plots[0].series[0]._element
    ser.insert(list(ser).index(ser.find(f"{{{C}}}cat")), etree.fromstring(xml))


def funnel(s, x, y, w, rows, total, row_h=0.62, gap=0.28, label_w=2.9):
    """Left-aligned funnel drawn with shapes, so every bar and note sits exactly where intended. rows: (label, value, colour)."""
    for i, (lab, val, col) in enumerate(rows):
        yy = y + i * (row_h + gap)
        text(s, x, yy, label_w - 0.15, row_h, lab, 18, INK, align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)
        bw = max(0.12, (w - label_w - 0.7) * val / total)
        b = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x + label_w), Inches(yy), Inches(bw), Inches(row_h))
        b.fill.solid()
        b.fill.fore_color.rgb = rgb(col)
        b.line.fill.background()
        b.shadow.inherit = False
        text(s, x + label_w + bw + 0.1, yy, 0.7, row_h, str(val), 22, INK, bold=True, anchor=MSO_ANCHOR.MIDDLE)


def table(s, x, y, widths, rows, size=18, row_h=0.62):
    t = s.shapes.add_table(len(rows), len(widths), Inches(x), Inches(y), Inches(sum(widths)), Inches(row_h * len(rows))).table
    for j, w in enumerate(widths):
        t.columns[j].width = Inches(w)
    for i, row in enumerate(rows):
        t.rows[i].height = Inches(row_h)
        for j, val in enumerate(row):
            c = t.cell(i, j)
            c.fill.solid()
            c.fill.fore_color.rgb = rgb(NAVY if i == 0 else (PALE if i % 2 else WHITE))
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.margin_left = c.margin_right = Inches(0.15)
            p = c.text_frame.paragraphs[0]
            r = p.add_run()
            r.text = str(val)
            f = r.font
            f.size, f.name, f.bold, f.color.rgb = Pt(size), FONT, i == 0 or j == 0, rgb(WHITE if i == 0 else INK)



# ---- numbers, all from result files ----
W10, W11 = "Week 10/results/", "Week 11/results/"
ha, hb = J(W10 + "holdout_A_final_v1.json"), J(W10 + "holdout_B_final_v2.json")
xb, xc, xab = J(W10 + "xbrl_B_final_v1.json"), J(W10 + "xbrl_C2_final_v1.json"), J(W10 + "xbrl_A_vs_B.json")
de, jh, rr = J(W10 + "suites_DE_1117.json"), J(W10 + "judge_vs_hand_labels.json"), J(W10 + "rag_vs_graphrag_rerun.json")
ag = J(W11 + "agents_runs_1207.json")
gold = [json.loads(line) for line in open(HERE.parent / "Week 8/data/benchmark_v2_2.jsonl")]
n_q, n_ans = len(gold), sum(q["answerable"] for q in gold)
n_co = len({t for q in gold for t in q["tickers"]})
add = lambda a, b: {"k": a["k"] + b["k"], "n": a["n"] + b["n"]}  # noqa: E731
kn = lambda d: f'{d["k"]}/{d["n"]}'  # noqa: E731
frac = lambda d: d["k"] / d["n"]  # noqa: E731

types = rr["at_k10"]["by_question_type"]
h_num = add(ha["numeric"]["accuracy"], hb["numeric"]["accuracy"])
h_nar = add(ha["narrative"]["every_point_stated"], hb["narrative"]["every_point_stated"])
h_dec = add(ha["unanswerable_declined"], hb["unanswerable_declined"])
xbg, xcg = xb["configs"]["gold"], xc["configs"]["gold"]
d_runs, e_dec = de["D_messy_wording"]["runs"], de["E_abstention"]["runs"]["none"]["must_decline"]
d_none = d_runs["none"]["numeric_accuracy"]
n_d, n_e = d_runs["none"]["rewrites"], de["E_abstention"]["runs"]["none"]["items"]
n_hold, n_xbrl = ha["questions"] + hb["questions"], xb["questions"] + xc["questions"]
n_extra = n_hold + n_xbrl + n_d + n_e
all_dec = add(h_dec, e_dec)
cite = xbg["citations"]["answers_citing_the_gold_filing"]
scale = xab["configs"]["gold"]
k10, cut = rr["at_k10"]["all"], rr["number_questions_by_cutoff"]
ov = k10["rag_vs_graphrag_structured_new"]
R, G, E_ = "rag_bm25", "graphrag_structured_new", "either_new"
full, retr = ag["runs"]["candidate-full"], ag["runs"]["candidate-retrieval"]
fa = full["gold"]["answerable"]
out, gr, ev, fil = fa["outcome"], fa["answers_graded"], fa["needed_evidence_returned"], fa["gold_filing_among_returned_evidence"]
und, und_r = full["gold"]["unanswerable"]["declined"], retr["gold"]["unanswerable"]["declined"]
rew, ok_status = full["wording_test"]["reworded"], full["api_status_gold_155"]["SUCCESS"]
import re
nar_dev = re.search(r"final_v1 (\d+/\d+), final_v2 candidate (\d+/\d+)", ha["development_set_for_comparison"]["narrative_every_point_gpt6sol_judge_scored_by_eval"]).groups()
base_w = ag["runs"]["baseline-retrieval"]["wording_test"]["exact_preset"]
cand_w = full["wording_test"]["exact_preset"]
EX = "EV1-030"   # one of the five wrong answers; the sentence is quoted in Week 11/README.md
ex_q = next(q for q in gold if q["qid"] == EX)
assert EX in gr["wrong"]
import sys
sys.path.insert(0, str(HERE.parent / "Week 8"))
from kpmg_eval.metrics.numeric import LABELS, score_numeric  # noqa: E402
ex_label = score_numeric(ex_q, "MSFT revenue grew 18.3% year over year").label   # the sentence quoted in Week 11/README.md
assert ex_label == "wrong_period", ex_label


def wilson_lohi(d, z=1.96):
    k, n = d["k"], d["n"]
    c, h = (k + z * z / 2) / (n + z * z), z * ((k * (n - k) / n + z * z / 4) ** 0.5) / (n + z * z)
    return c - h, c + h


def wilson(d):
    lo, hi = wilson_lohi(d)
    return f"{round(100 * lo)}–{round(100 * hi)}%"


jg = jh["gpt6sol"]["both_runs"]
judge = f'{jg["agree"]} of {jg["points"]}'
no_diff = not (ha["eval_vs_rags_own_grader"]["disagreements"] or hb["eval_vs_rags_own_grader"]["disagreements"] or xbg["differs_from_rags_own_grader"])

# work totals: every scored response, counted from the run files (questions x runs)
xa = J(W10 + "xbrl_A_final_v1.json")
scored = {"agent, three runs": sum(r["requests"] for r in ag["runs"].values()),
          "messy wording, three filter settings": sum(r["rewrites"] for r in d_runs.values()),
          "abstention": sum(r["items"] for r in de["E_abstention"]["runs"].values()),
          "XBRL sets": sum(x["questions"] * len(x["configs"]) for x in (xa, xb, xc)),
          "sealed holdout": n_hold,
          "RAG and GraphRAG retrieval": rr["answerable_questions"] * 3}
n_scored = sum(scored.values())
builds = {ha["system"].split(" (")[0], hb["system"].split(" (")[0], rr["graphrag_structured_old_commit"], rr["graphrag_structured_new_commit"]} | {r["agent_commit"] for r in ag["runs"].values()}
n_weeks = len([d for d in HERE.parent.iterdir() if d.is_dir() and d.name.startswith("Week ")])

# 1 title
s = prs.slides.add_slide(BLANK)
bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
bg.fill.solid()
bg.fill.fore_color.rgb = rgb(NAVY)
bg.line.fill.background()
text(s, 0.9, 1.9, 11.5, 1.2, "Evaluation & Testing", 60, WHITE, bold=True)
text(s, 0.9, 3.2, 11.5, 0.9, "Benchmark design, performance comparisons and evaluation findings", 28, "DCE1F7")
text(s, 0.9, 5.2, 11.5, 0.5, "KPMG × Columbia QMSS Practicum · Final Presentation · December 14, 2026", 20, WHITE)
text(s, 0.9, 5.8, 11.5, 0.9, TEAM, 20, "DCE1F7")
s.notes_slide.notes_text_frame.text = ("Good afternoon. We are the Evaluation and Testing team. Our job was one question: can the assistant's answers be trusted? "
                                       "We will cover three things: how we designed the benchmark, how the systems compare, and what we found.")

# 2 objectives
s = slide("Objectives and contribution", "Every other team builds the assistant. We measure whether it is right.",
          "An analyst acts on these answers, so a wrong number is worse than no answer. The other workstreams each build a part of the system. We are the independent check. "
          "We had three objectives: build an answer key from the SEC's own data, score every system with the same rules, and tell each team what to fix. "
          f"The scale: we built {n_q + n_extra} test questions, {n_q} gold and {n_extra} in five holdout and stress sets. Across {len(builds)} builds of three systems, RAG, GraphRAG and the full agent, we scored {n_scored:,} responses, "
          f"and we sent findings back to the teams in {n_weeks} weekly rounds. "
          f"And the scores were used: each time a team shipped an update we scored it again. RAG's complete text answers went from {nar_dev[0]} to {nar_dev[1]}, and GraphRAG ranked the right fact first more often.")
for i, (h, big, lab) in enumerate([("Build the answer key", str(n_q + n_extra), "test questions built"), ("Score every system", f"{n_scored:,}", f"responses scored, {len(builds)} builds"), ("Say what to fix", str(n_weeks), "weekly rounds of findings")]):
    x = 0.7 + i * 4.05
    box(s, x, 2.1, 3.8, 2.1)
    text(s, x + 0.3, 2.2, 3.3, 0.5, f"{i + 1}  {h}", 22, NAVY, bold=True)
    text(s, x + 0.3, 2.9, 1.9, 1.1, big, 44, PINK, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    text(s, x + 0.5 + 0.36 * len(big), 2.9, 3.2 - 0.36 * len(big), 1.1, lab, 18, INK, anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.7, 4.55, 12, 0.4, "Re-scored after each team's update", 18, GREY)
for i, (big, lab) in enumerate([(f"{nar_dev[0]} → {nar_dev[1]}", "RAG complete text answers"), (f"{cut['1']['graphrag_structured_old']['k']} → {cut['1'][G]['k']}", "GraphRAG right fact ranked first"),
                                (f"{base_w['reached_the_use_case']}/{base_w['n']} → {cand_w['reached_the_use_case']}/{cand_w['n']}", "agent demo questions routed")]):
    x = 0.7 + i * 4.05
    text(s, x, 5.0, 3.8, 0.8, big, 36, GREEN, bold=True)
    text(s, x, 5.85, 3.8, 0.5, lab, 18, INK)

# 3 gold set
names = list(types) + ["Unanswerable"]
counts = [types[t]["questions"] for t in types] + [n_q - n_ans]
s = slide("Benchmark design · gold set", f"The gold set: {n_q} questions of seven kinds, with numeric answers computed from SEC data",
          f"This is the gold set. {n_q} questions across {n_co} companies and 21 filings. The mix is deliberate. Lookups and calculations test whether a number is right. "
          "Narrative questions test whether every required point is stated. Relationship and cross-company questions are there for the graph. "
          f"And {n_q - n_ans} questions have no answer in the filings, plus six with a false premise, because a trustworthy system must know when to decline. "
          "Every numeric answer is computed from the SEC's XBRL data, not typed by hand.")
chart(s, XL_CHART_TYPE.BAR_CLUSTERED, 0.5, 2.0, 7.6, 4.9, [n.replace(" (Exhibit 21)", "") for n in names], [("Questions", counts)],
      [[NAVY, NAVY, NAVY, PINK, PINK, AMBER, AMBER]], max(counts) * 1.15)
text(s, 8.5, 6.5, 3.5, 0.4, "Pink: graph · Amber: must decline", 16, GREY)
stat(s, 8.5, 2.2, 4.2, 1.3, str(n_co), "companies, 21 filings")
stat(s, 8.5, 3.65, 4.2, 1.3, str(n_q - n_ans), "have no answer, to test refusal", AMBER)
stat(s, 8.5, 5.1, 4.2, 1.3, "XBRL", "source of every numeric answer", GREEN)

# 4 test sets and scoring
idx = xb["index"]
s = slide("Benchmark design · test sets and scoring", "Five test sets, each built to break the system in a different way",
          "One set is not enough, because a system can be tuned to it. So we built a ladder. The gold set is for development. Two sealed holdout batches are questions no team had seen. "
          "The XBRL sets are generated from SEC data and run on a 645-filing index to test scale. Messy wording adds typos and casual phrasing. Abstention is questions the system must decline. "
          "For sealed sets we published the file hash before the run, and each system ran once. On the right is how one question is scored: the system's answer goes through a Python grader, which is itself covered by automated tests, and comes out as a score and a cause that we send to the owning team. "
          "We score four metrics, narrowed from eighteen candidates: numeric accuracy, evidence found, correct refusals and citation support.")
table(s, 0.7, 2.05, [3.1, 1.3, 3.5], [("Test set", "Size", "What it tests"), ("Gold set", n_q, "Development, diagnosis"), ("Sealed holdout", n_hold, "Unseen questions"),
                                      ("XBRL sets", n_xbrl, "Scale: 645 filings"), ("Messy wording", n_d, "Typos, casual phrasing"), ("Abstention", n_e, "Must decline")], row_h=0.68)
text(s, 9.0, 2.05, 3.7, 0.4, "How one question is scored", 18, GREY)
for i, (h, b) in enumerate([("Question", "from a test set"), ("System answer", "RAG, GraphRAG or agent"), ("Python grader", "checked by automated tests"), ("Score + cause", "sent to the owning team")]):
    y = 2.5 + i * 0.95
    box(s, 9.0, y, 3.7, 0.8, NAVY if i == 2 else PALE)
    text(s, 9.2, y, 1.9, 0.8, h, 18, WHITE if i == 2 else NAVY, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 11.0, y, 1.65, 0.8, b, 16, WHITE if i == 2 else INK, anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.7, 6.3, 12, 0.5, "4 metrics, chosen from 18 candidates · sealed files hashed before each run · one run per system", 18, GREY)
assert "645 filings" in idx

# 5 RAG across sets
sets = [("Sealed holdout", h_num), ("645-filing index", xbg["numeric_accuracy_strict"]), ("100 other companies", xcg["numeric_accuracy_strict"]), ("Messy wording", d_none)]
s = slide("Performance · RAG across test sets", "RAG holds up on unseen questions; accuracy drops on unfamiliar companies and messy wording",
          f"First comparison: the same RAG system across the ladder. On sealed questions it got {kn(h_num)} numbers right; that set is small, so the honest range is {wilson(h_num)}. On the 645-filing index, {kn(xbg['numeric_accuracy_strict'])}. "
          f"It drops to {kn(xcg['numeric_accuracy_strict'])} on one hundred companies outside our gold set, mostly quarterly filings, and to {kn(d_none)} when questions have typos or casual wording. "
          f"Three things stayed strong everywhere. Text answers were complete on {kn(h_nar)}, and 17 of 18 with RAG's final version. It declined every question that has no answer, {kn(all_dec)}. "
          f"And every answer on the large index cited the right filing.")
ch = chart(s, XL_CHART_TYPE.COLUMN_CLUSTERED, 0.5, 2.3, 7.9, 4.5, [f"{n}\n{kn(d)}" for n, d in sets], [("Numeric accuracy", [frac(d) for _, d in sets])],
           [[GREEN, GREEN, AMBER, AMBER]], 1.05, fmt="0%", label_pos=XL_LABEL_POSITION.INSIDE_BASE, label_color=WHITE)
ch.plots[0].data_labels.font.size = Pt(24)
ivs = [wilson_lohi(d) for _, d in sets]
error_bars(ch, [hi - frac(d) for (_, d), (lo, hi) in zip(sets, ivs)], [frac(d) - lo for (_, d), (lo, hi) in zip(sets, ivs)])
text(s, 0.7, 2.05, 7.9, 0.4, "Numeric accuracy; black lines are 95% intervals", 18, GREY)
stat(s, 8.7, 2.3, 4.0, 1.3, kn(h_nar), "text answers with every point", GREEN, 34)
stat(s, 8.7, 3.8, 4.0, 1.3, kn(all_dec), "declined when no answer exists", GREEN, 34)
stat(s, 8.7, 5.3, 4.0, 1.3, f"{scale['frozen']['k']}→{scale['full']['k']}", "right when 20 filings became 645", GREEN, 28)

# 6 error anatomy + scale
labs = [("false_refusal", "Declined"), ("wrong_sign", "Wrong sign"), ("wrong_value", "Wrong value"), ("too_imprecise", "Too imprecise")]
s = slide("Backup · why RAG misses", "When RAG misses, it mostly declines or flips a sign. It rarely states a wrong value.",
          f"Accuracy alone does not tell a team what to fix, so every miss gets a cause. On the 645-filing set, of {xbg['numeric_accuracy_strict']['n'] - xbg['numeric_accuracy_strict']['k']} misses, "
          f"{xbg['labels']['false_refusal']} were refusals and {xbg['labels']['wrong_sign']} were sign errors, mostly cash paid shown as negative. Only {xbg['labels']['wrong_value']} were a wrong value. "
          "For an analyst that is the safer way to fail: a refusal costs time, a wrong number costs trust. "
          f"We also tested scale. The same {scale['frozen']['n']} questions went from a 20-filing index to 645 filings, and the score moved from {scale['frozen']['k']} to {scale['full']['k']}. "
          "A corpus thirty times larger did not hurt accuracy.")
chart(s, XL_CHART_TYPE.COLUMN_CLUSTERED, 0.5, 2.3, 7.6, 4.5, [b for _, b in labs],
      [(f"645-filing index ({xb['questions']} questions)", [xbg["labels"].get(a, 0) for a, _ in labs]), (f"Other companies ({xc['questions']} questions)", [xcg["labels"].get(a, 0) for a, _ in labs])],
      [NAVY, PINK], 18)
text(s, 0.7, 2.05, 7.5, 0.4, "Misses by cause", 18, GREY)
box(s, 8.5, 2.3, 4.2, 4.2)
text(s, 8.75, 2.45, 3.7, 0.5, "Scale test", 22, NAVY, bold=True)
text(s, 8.75, 3.0, 3.7, 0.9, f"Same {scale['frozen']['n']} questions, 20 filings, then 645", 18, INK)
text(s, 8.75, 4.0, 3.7, 0.9, f"{scale['frozen']['k']} → {scale['full']['k']}", 48, GREEN, bold=True)
text(s, 8.75, 5.2, 3.7, 1.1, "right answers: a 30× larger corpus did not hurt", 18, INK)

# 7 RAG vs GraphRAG
tsel = ["Lookup", "Calculation", "Narrative"]
ks = ["1", "5", "10", "20", "50"]
s = slide("Performance · RAG and GraphRAG", f"GraphRAG is sharper on lookups, RAG reaches further; together they cover {k10[E_]['k']} of {k10[E_]['n']}",
          f"Second comparison: RAG and GraphRAG on the same questions, same rules. On the left, by question type. On lookups GraphRAG's structured search finds {types['Lookup'][G]['k']} of {types['Lookup'][G]['n']} "
          f"and RAG {types['Lookup'][R]['k']}. On calculations and narrative questions RAG is ahead, and structured search has no text to return for narrative questions. "
          f"On the right, how many number questions each finds as we allow more results. With one result GraphRAG leads, {cut['1'][G]['k']} to {cut['1'][R]['k']}: it ranks the right fact first. "
          f"From five results on, RAG leads. They are complementary: {ov['only_rag']} questions only RAG finds, {ov['only_graphrag']} only GraphRAG. This is the case for an agent that routes between them.")
who = [("both", "Both", "8E97C9"), ("only_rag", "Only RAG", NAVY), ("only_graphrag", "Only GraphRAG", PINK), ("neither", "Neither", "D5D8E0")]
tov = {t: types[t]["rag_vs_graphrag_structured_new"] for t in tsel}
# stacked columns drawn with shapes: thin segments stay unlabelled, which a native chart cannot do reliably across viewers
base_y, unit, col_w = 6.15, 3.05 / 60, 1.45
for j, (k, lab, c) in enumerate(who):
    lx = (0.7, 1.75, 3.15, 5.35)[j]
    sq = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(lx), Inches(2.52), Inches(0.2), Inches(0.2))
    sq.fill.solid()
    sq.fill.fore_color.rgb = rgb(c)
    sq.line.fill.background()
    sq.shadow.inherit = False
    text(s, lx + 0.27, 2.45, 1.95, 0.35, lab, 16, INK)
for i, t in enumerate(tsel):
    cx, top = 0.9 + i * 2.05, base_y
    for k, lab, c in who:
        v = tov[t][k]
        if not v:
            continue
        hgt = v * unit
        top -= hgt
        seg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(cx), Inches(top), Inches(col_w), Inches(hgt))
        seg.fill.solid()
        seg.fill.fore_color.rgb = rgb(c)
        seg.line.color.rgb = rgb(WHITE)
        seg.shadow.inherit = False
        if v >= 6:
            text(s, cx, top, col_w, hgt, str(v), 18, WHITE if c in (NAVY, PINK) else INK, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(s, cx - 0.3, base_y + 0.08, col_w + 0.6, 0.4, f"{t} ({tov[t]['scored_by_both']})", 16, INK, align=PP_ALIGN.CENTER)
text(s, 0.7, 2.0, 6.2, 0.4, "Who finds the needed evidence, by question type", 18, GREY)
ch = chart(s, XL_CHART_TYPE.LINE_MARKERS, 7.1, 2.35, 5.8, 4.3, ks, [("RAG", [cut[k][R]["k"] for k in ks]), ("GraphRAG", [cut[k][G]["k"] for k in ks])], [NAVY, PINK], 98)
for si, key in enumerate((R, G)):   # higher point labelled above, lower below, so labels never collide
    for i, k in enumerate(ks):
        other = cut[k][G if key == R else R]["k"]
        ch.plots[0].series[si].points[i].data_label.position = XL_LABEL_POSITION.ABOVE if cut[k][key]["k"] >= other else XL_LABEL_POSITION.BELOW
text(s, 7.3, 2.0, 5.5, 0.4, f"Number questions found (of {cut['1'][R]['n']}), by results allowed", 18, GREY)
text(s, 9.0, 4.95, 3.8, 0.4, f"1 result: GraphRAG leads, {cut['1'][G]['k']} to {cut['1'][R]['k']}", 16, PINK, bold=True)
text(s, 9.0, 5.4, 3.8, 0.4, "5 or more: RAG leads", 16, NAVY, bold=True)
text(s, 0.7, 6.65, 11, 0.4, "GraphRAG = structured search, re-run 12/02; graph search not re-run.", 16, GREY)

# 8 full system
steps = [("Answerable questions", fa["n"]), ("Right filing retrieved", fil["k"]), ("Needed evidence returned", ev["k"]), ("Answer written", out["answered"]), ("Answer correct", gr["correct_on_what_was_asked"])]
s = slide("Performance · full system", f"Full system: the evidence is found, but only {gr['correct_on_what_was_asked']} of {fa['n']} questions end in a correct written answer",
          f"Third comparison: the full agent, scored last week. Read the chart as a funnel. Of {fa['n']} answerable questions, the right filing is retrieved for {fil['k']} and the needed evidence for {ev['k']}. "
          f"But an answer is written for only {out['answered']}, and {gr['correct_on_what_was_asked']} are correct. The system's own status said success on {ok_status} of {n_q}, so status is not a score. "
          f"The gap is deliberate: the validator rejects answers it cannot verify and shows evidence instead. And it works: of {gr['by_writer']['llm']['answered']} model-written answers that passed, "
          f"{gr['by_writer']['llm']['correct_on_what_was_asked']} were correct. All {len(gr['wrong'])} wrong answers came from one fixed-sentence calculator. Here is one, on the right. We asked for nine-month revenue growth. The agent answered 18.3 percent, which is the quarter. "
          f"The gold answer from SEC data is {ex_q['answer']['display']}. Our grader labels it wrong period, and I can run that live in one command. That label tells the Agents team exactly where to look. "
          f"Full mode also declined all {und['n']} unanswerable questions, against {und_r['k']} in retrieval-only mode.")
funnel(s, 0.3, 2.25, 6.7, [(a, b, c) for (a, b), c in zip(steps, ("C9CDD6", "B9C0E0", "B9C0E0", AMBER, GREEN))], fa["n"])
text(s, 4.35, 4.95, 2.7, 0.9, f"{out['evidence_only']} show evidence but no written answer", 16, PINK, bold=True)
box(s, 7.2, 2.2, 5.5, 3.0)
text(s, 7.45, 2.3, 5.0, 0.4, "One graded answer", 20, NAVY, bold=True)
for i, (lab, val, col) in enumerate([("Asked", "Nine-month revenue growth", INK), ("Agent", "“18.3%” (the quarter's growth)", PINK),
                                     ("Gold", ex_q["answer"]["display"] + ", from SEC XBRL", GREEN), ("Grader", f"{ex_label} · all {len(gr['wrong'])} misses alike", INK)]):
    text(s, 7.45, 2.85 + i * 0.58, 1.0, 0.5, lab, 18, GREY, bold=True)
    text(s, 8.45, 2.85 + i * 0.58, 4.2, 0.5, val, 18, col, bold=col != INK)
for i, (big, lab, col) in enumerate([(kn(und), "unanswerable declined", GREEN), (f"{rew['reached_the_use_case']}/{rew['n']}", "rewordings reach graph tools", PINK)]):
    x = 7.2 + i * 2.85
    box(s, x, 5.4, 2.65, 1.35)
    text(s, x + 0.2, 5.45, 2.3, 0.6, big, 30, col, bold=True)
    text(s, x + 0.2, 6.05, 2.35, 0.6, lab, 16, INK)

# 9 validity and limits
assert no_diff
s = slide("Evaluation and limitations", "We tested our own scoring too, and we know where it stops",
          f"Why trust our scores? Three checks. Our automatic judge for text answers agreed with two human raters on {judge} points, a kappa of {jg['kappa']:.2f}. "
          "Our numeric grader and RAG's own grader, written separately, disagreed on zero questions. And when GraphRAG challenged one of our findings, we checked, they were right, and we withdrew it. "
          "Now the limits. Each final run happened once, so we report intervals, not certainties. Our gold set was written for twenty-one filings and the final system searches two hundred thirty-three. "
          "And we could not score the graph search or the interface ourselves. "
          "Three lessons we would carry to the next project. Seal the test questions before anyone tunes on them. Score the answer itself, not the status code. And build the gold set on the final corpus from the start, because ours was built before the corpus grew.")
cols = [("Our checks", GREEN, f"{jg['agree']}/{jg['points']}", "judge matched human raters", [f"κ = {jg['kappa']:.2f}; zero disagreements with RAG's own grader", "Withdrew a finding when GraphRAG was right"]),
        ("Limits", PINK, "21 → 233", "filings: gold set vs final system", ["Each final system was run once", "Graph search and interface not scored by us"]),
        ("Lessons", NAVY, "3", "we would carry forward", ["Seal the test before anyone tunes", "Score the answer, not the status code", "Build the gold set on the final corpus"])]
for i, (h1, col, big, lab, items) in enumerate(cols):
    x = 0.7 + i * 4.05
    box(s, x, 2.1, 3.8, 4.5)
    text(s, x + 0.3, 2.2, 3.3, 0.5, h1, 22, col, bold=True)
    text(s, x + 0.3, 2.75, 3.3, 0.8, big, 40, col, bold=True)
    text(s, x + 0.3, 3.55, 3.3, 0.4, lab, 18, GREY)
    text(s, x + 0.3, 4.2, 3.3, 2.3, ["•  " + t for t in items], 18, INK)

# 10 takeaways
s = slide("Takeaways and recommendations", "Retrieval is ready. Answer writing is the next thing to fix.",
          "Three takeaways. Retrieval works, at scale, and the system declines when it should. Writing a correct answer is the weak step. And a status code is not a score: you have to check the answer. "
          "Three recommendations, in order. Fix the revenue calculator, since it caused every wrong answer we saw. Handle reworded questions, so the graph tools are used outside the demo sentences. "
          "And rebuild the gold set on all 233 filings. What is finished: the benchmark, the graders, and three systems scored. What is in progress: answer writing and rewordings. "
          "For KPMG: an analyst can trust the evidence the assistant shows today, and should still review any written answer. Thank you. We are happy to take questions.")
for i, (h, b) in enumerate([("Fix the calculator", f"Agents · caused all {len(gr['wrong'])} wrong answers"), ("Handle rewordings", f"Agents · {rew['reached_the_use_case']} of {rew['n']} reach graph tools"),
                            ("Rebuild the gold set", "Evaluation with Data · all 233 filings")]):
    x = 0.7 + i * 4.05
    box(s, x, 2.1, 3.8, 2.2)
    text(s, x + 0.3, 2.2, 3.2, 0.6, str(i + 1), 36, PINK, bold=True)
    text(s, x + 0.3, 2.9, 3.2, 0.5, h, 24, NAVY, bold=True)
    text(s, x + 0.3, 3.5, 3.3, 0.7, b, 18, INK)
for x, h1, col, t in [(0.7, "Completed", GREEN, "Benchmark, graders, three systems scored"), (6.85, "In progress", AMBER, "Written answers, rewordings, new gold set")]:
    box(s, x, 4.5, 5.8, 1.15)
    text(s, x + 0.3, 4.5, 1.9, 1.15, h1, 20, col, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    text(s, x + 2.15, 4.5, 3.5, 1.15, t, 18, INK, anchor=MSO_ANCHOR.MIDDLE)
box(s, 0.7, 5.85, 11.95, 0.9, NAVY)
text(s, 0.7, 5.85, 11.95, 0.9, "For KPMG: trust the evidence shown today; keep an analyst reviewing written answers.", 22, WHITE, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

# ---- backup ----
from demo_grade_one import lines as demo_lines  # noqa: E402
s = slide("Backup · live demo", "Demo: the grader scoring one question, a miss and a pass",
          "This is the live demonstration. One command runs our real grader on one gold question: first the agent's answer, which gets the label wrong period, then a correct answer, which passes.")
box(s, 0.7, 2.2, 11.95, 3.9, INK)
dl = demo_lines()
show = ['$ python3 "Final Presentation/demo_grade_one.py"', "Question  Microsoft nine-month revenue growth, YoY?", dl[1].replace("  (computed from SEC XBRL)", "   (from SEC XBRL)")] + [x.replace("MSFT revenue grew ", "…grew ").replace("Revenue grew ", "…grew ") for x in dl[2:]]
tf = s.shapes.add_textbox(Inches(1.0), Inches(2.4), Inches(11.4), Inches(3.5)).text_frame
tf.word_wrap = True
for i, line in enumerate(show):
    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
    p.space_after = Pt(10)
    r = p.add_run()
    r.text = line
    r.font.size, r.font.name, r.font.color.rgb = Pt(20), "Courier New", rgb("7CE0A3" if line.endswith(" correct") else ("FF9DBB" if line.endswith("wrong_period") else WHITE))

co = rr["at_k10"]["by_company"]
s = slide("Backup · RAG and GraphRAG", "Backup: the two systems overlap on fewer than half the questions",
          f"Of {ov['scored_by_both']} questions, both find the evidence for {ov['both']}, only RAG for {ov['only_rag']}, only GraphRAG for {ov['only_graphrag']}, neither for {ov['neither']}. "
          "By company, RAG is stronger on Microsoft, where most text questions are; GraphRAG is stronger on the other nine companies.")
chart(s, XL_CHART_TYPE.COLUMN_CLUSTERED, 0.4, 2.3, 6.2, 4.4, ["Both", "Only RAG", "Only GraphRAG", "Neither"], [("Questions", [ov["both"], ov["only_rag"], ov["only_graphrag"], ov["neither"]])],
      [[GREEN, NAVY, PINK, GREY]], 60)
text(s, 0.7, 2.0, 6, 0.4, f"Who finds the evidence (of {ov['scored_by_both']})", 18, GREY)
chart(s, XL_CHART_TYPE.COLUMN_CLUSTERED, 6.9, 2.3, 6.0, 4.4, [f"Microsoft ({co['Microsoft'][R]['n']})", f"Other nine ({co['other'][R]['n']})"],
      [("RAG", [co[c][R]["k"] for c in co]), ("GraphRAG", [co[c][G]["k"] for c in co])], [NAVY, PINK], 85)
text(s, 7.1, 2.0, 5.6, 0.4, "Evidence in top 10, by company", 18, GREY)

pert = [("typo_company", "Company typo"), ("typo_terms", "Term typo"), ("casual", "Casual wording")]
s = slide("Backup · messy wording", "Backup: knowing the right filing is worth more than fixing the wording",
          f"On {d_none['n']} messy number questions, RAG with no filters got {d_none['k']}. With the correct filing filters it got {d_runs['gold']['numeric_accuracy']['k']}. "
          "So most of the loss from messy wording is picking the wrong filing, not reading it.")
chart(s, XL_CHART_TYPE.COLUMN_CLUSTERED, 0.5, 2.3, 12.2, 4.4, [b for _, b in pert],
      [(lab, [frac(d_runs[r]["by_perturbation"][a]) for a, _ in pert]) for r, lab in (("none", "No filters"), ("precheck", "Agent pre-check"), ("gold", "Correct filters"))],
      [GREY, NAVY, GREEN], 1.12, fmt="0%")
text(s, 0.7, 2.0, 12, 0.4, f"Numeric accuracy on {n_d} rewritten questions, by kind of rewrite and filter source", 18, GREY)

lat = ha["cost_and_latency"]
s = slide("Backup · cost and speed", "Backup: cost and response time",
          "RAG's cost and latency come from its own logs on sealed batch A. The agent's time is the median over our 197-question run in full mode.")
table(s, 0.7, 2.3, [5.2, 3.4, 3.4], [("", "RAG", "Full agent"), ("Median time per question", f"{lat['total_ms']['median'] / 1000:.1f} s", f"{full['median_seconds']:.1f} s"),
                                     ("95th-percentile time", f"{lat['total_ms']['p95'] / 1000:.1f} s", "not measured"), ("Cost per question", f"${lat['cost_usd_per_question']:.3f}", "not measured")], size=20, row_h=0.8)

s = slide("Backup · sources", "Backup: where each number comes from", "Every number in this deck is read by a script from these result files in our repository.")
table(s, 0.7, 2.2, [3.6, 8.4], [("Result", "Source"), ("Sealed holdout", "Week 10: holdout A (RAG v1) and B (RAG v2)"), ("XBRL, messy, abstention", "Week 10: sets B, C2, D, E"),
                                ("RAG and GraphRAG", "Week 10: re-run of 12/02, 20-filing store"), ("Full system", "Week 11: 197 questions, three runs, 12/07"),
                                ("Repository", "github.com/thomassong0604-oss/kpmg-eval")], row_h=0.66)

# ---- demo video slide, final order, timed script ----
VIDEO_S = 63
s = slide("Demonstration", "Demo: our grader on one question, one run, three systems", "")
s.shapes.add_movie(str(HERE / "Eval_Grader_Demo.mp4"), Inches(2.05), Inches(1.75), Inches(9.24), Inches(5.2), poster_frame_image=str(HERE / "demo_poster.png"), mime_type="video/mp4")


def move(i, j):
    lst = prs.slides._sldIdLst
    el = lst[i]
    lst.remove(el)
    lst.insert(j, el)


move(len(prs.slides) - 1, 5)   # video after "RAG across test sets"
move(6, 10)                    # "why RAG misses" becomes the first backup slide: the video shows the same tally
SCRIPT = [
    "Good afternoon. We are the Evaluation and Testing team. I am Binyu, and this is Thomas. Our question all semester was simple: can the assistant's answers be trusted?",
    f"Every other team builds a part of the assistant. We check it. We had three goals. First, build an answer key from the SEC's own data. Second, score every system with the same rules. Third, tell each team what to fix. "
    f"In total we built {n_q + n_extra} test questions and scored {n_scored:,} responses. And the teams used our scores: after RAG's update, its complete text answers went from {nar_dev[0].split('/')[0]} to {nar_dev[1].split('/')[0]} out of {nar_dev[1].split('/')[1]}.",
    f"We start with the gold set. It has {n_q} questions about {n_co} companies. Some ask for one number. Some need a calculation. Some need a written explanation. "
    f"And {n_q - n_ans} questions have no answer in the filings, because a good system must know when to say: I don't know. Every number in our answer key comes from SEC data, not typed by hand.",
    "One test is not enough, because a system can be tuned to it. So we built five. The gold set is for development. The sealed holdout is questions no team saw before the test. The XBRL sets check a much larger library of 645 filings. "
    "Messy wording adds typos. And the last set is questions the system must decline. On the right you can see how one question is scored: the answer goes into our grader, and comes out with a score and a reason.",
    f"Here is our first result, for RAG. On sealed questions it got {h_num['k']} of {h_num['n']} numbers right. On the large library, {round(100 * frac(xbg['numeric_accuracy_strict']))} percent. "
    f"It is weaker on companies it had not seen, {round(100 * frac(xcg['numeric_accuracy_strict']))} percent, and with messy wording, {round(100 * frac(d_none))}. The black lines show how sure we are: a small test gives a wide range. "
    f"Three things stayed strong: complete text answers, declining all {all_dec['n']} questions with no answer, and scale. Now Thomas will show the grader at work.",
    "[Click to play; talk over it.] Thank you, Binyu. Here is the grader at work. One gold question: the right answer is 17.80 percent. A correct answer passes. The agent's actual answer, 18.3, is the quarter, so it is labelled wrong period. "
    "A flipped sign, a wrong number and a refusal each get their own label. Every miss gets a cause, not just a zero. "
    f"[Part 2] Now a whole run: {xb['questions']} questions on the 645-filing index. {xbg['labels']['correct']} correct. Of the misses, {xbg['labels']['false_refusal']} are refusals and {xbg['labels']['wrong_sign']} are sign errors; "
    f"only {xbg['labels']['wrong_value']} are a wrong value. And every answer cites the right filing. "
    f"[Part 3] Same rules for all three systems. RAG finds the evidence for {k10[R]['k']} questions, GraphRAG for {k10[G]['k']}, together {k10[E_]['k']}. For the full agent, the right filing comes back {fil['k']} times and the evidence {ev['k']}, "
    f"but only {out['answered']} answers are written and {gr['correct_on_what_was_asked']} are correct.",
    f"You just saw the headline; here is why. The left chart splits each question type by who finds the evidence. On lookups both find it for {tov['Lookup']['both']}, and GraphRAG alone adds {tov['Lookup']['only_graphrag']}. "
    f"On calculations RAG alone adds {tov['Calculation']['only_rag']}, and on narrative questions only RAG finds anything, because structured search has no text to return. On the right: allowed one result, GraphRAG leads {cut['1'][G]['k']} to {cut['1'][R]['k']}, because it ranks the right fact first. From five results on, RAG leads. "
    f"{ov['only_rag']} questions only RAG finds, {ov['only_graphrag']} only GraphRAG, and {ov['neither']} neither finds. The pattern also splits by company. On Microsoft, where most of our text questions are, RAG finds the evidence for {co['Microsoft'][R]['k']} of {co['Microsoft'][R]['n']} "
    f"and GraphRAG for {co['Microsoft'][G]['k']}. On the other nine companies it reverses: GraphRAG {co['other'][G]['k']} of {co['other'][G]['n']}, RAG {co['other'][R]['k']}. Neither system replaces the other. That is the case for an agent that routes between them.",
    f"And the full agent, as a funnel. Evidence is found for {ev['k']} questions, but only {out['answered']} answers are written and {gr['correct_on_what_was_asked']} are correct: {out['evidence_only']} show evidence with no written answer. The system's own status said success on {ok_status} of {n_q}, "
    f"so status is not a score. The gap is deliberate: the validator shows evidence when it cannot verify an answer, and it works. {gr['by_writer']['llm']['correct_on_what_was_asked']} of {gr['by_writer']['llm']['answered']} model-written answers that passed were correct. "
    f"All {len(gr['wrong'])} wrong answers came from one calculator, the 18.3 percent sentence you saw. It declined all {und['n']} unanswerable questions. In retrieval-only mode it declined only {und_r['k']}. We also compared the baseline build with the final candidate: on every gold question they behave the same. "
    f"The candidate's gain is routing: all {cand_w['n']} demo questions now reach their graph tool, up from {base_w['reached_the_use_case']}. But when we reworded those same questions, {rew['reached_the_use_case']} of {rew['n']} got there.",
    f"Why trust our scores? Our judge for text answers matched two human raters on {judge} points, a kappa of {jg['kappa']:.2f}. Our numeric grader and RAG's own grader, written separately, disagreed on zero questions. "
    "And when GraphRAG challenged one of our findings, they were right, and we withdrew it. We hold our own answer key to the same standard: we found one stale label in the gold set, left that question out of the scores, and said so. The limits: each final run happened once. The gold set covers 21 filings and the final system searches 233. "
    "We could not score graph search or the interface. Three lessons we would carry to the next project: seal the test before anyone tunes, score the answer and not the status code, and build the gold set on the final corpus.",
    "To close. Retrieval is ready, at scale, and the system declines when it should. Writing a correct answer is the weak step. Three recommendations, in order. Agents fix the revenue calculator, which caused every wrong answer we saw. "
    "Agents handle reworded questions, so the graph tools are used. And we rebuild the gold set with Data on all 233 filings. The benchmark, the graders and three systems scored are complete; answer writing is in progress. "
    "What would these buy? Fixing the calculator removes every wrong answer we observed, and handling rewordings turns six demo sentences into a tool an analyst can actually talk to. "
    "For KPMG: trust the evidence the assistant shows today, and keep an analyst reviewing written answers. Thank you. We are happy to take questions.",
]
HER = 5   # Binyu presents slides 1-5 at an easier pace; Thomas presents the demo and the rest
t, plan = 0, []
slides = list(prs.slides)
for i, sl in enumerate(slides):
    if i:
        text(sl, 12.1, 6.95, 0.6, 0.3, str(i + 1), 16, GREY, align=PP_ALIGN.RIGHT)
    if i < len(SCRIPT):
        words = len(SCRIPT[i].split())
        who_ = "BINYU" if i < HER else "THOMAS"
        sec = VIDEO_S if i == 5 else round(words / (110 if i < HER else 130) * 60) + 3   # 3 s to change slide; the video sets its own length
        sl.notes_slide.notes_text_frame.text = f"[{who_} · starts {t // 60}:{t % 60:02d} · about {sec} s]  {SCRIPT[i]}"
        plan.append((i + 1, f"{t // 60}:{t % 60:02d}", sec, words))
        t += sec
assert t <= 570, f"talk runs {t} s; limit is 9:30"
her = sum(x[2] for x in plan[:HER])
print("slide, start, seconds, words:", plan, f"| Binyu {her // 60}:{her % 60:02d}, Thomas {(t - her) // 60}:{(t - her) % 60:02d}, total {t // 60}:{t % 60:02d}")

prs.save(HERE / "KPMG_Eval_Final_Presentation.pptx")
from docx import Document  # noqa: E402
from docx.shared import Inches as DIn, Pt as DPt, RGBColor as DRGB  # noqa: E402
NAMES = ["Title", "Objectives", "Gold set", "Test sets and scoring", "RAG across test sets", "Demo video (click to play, talk over it)", "RAG and GraphRAG", "Full system", "Checks, limits, lessons", "Takeaways"]
d = Document()
for sec_ in d.sections:
    sec_.left_margin = sec_.right_margin = DIn(1)
    sec_.top_margin = sec_.bottom_margin = DIn(0.9)
d.styles["Normal"].font.name, d.styles["Normal"].font.size = "Calibri", DPt(13)
d.add_heading("Evaluation & Testing: final presentation script", 1)
d.add_paragraph(f"December 14, 2026 · 10 slides, about {t // 60}:{t % 60:02d} including the {VIDEO_S}-second demo video.")
for i, (n, start, sec, words) in enumerate(plan):
    if i in (0, HER):
        part = sum(x[2] for x in (plan[:HER] if i == 0 else plan[HER:]))
        d.add_heading(f"Part {1 if i == 0 else 2} · {'Binyu' if i == 0 else 'Thomas'} · slides {plan[i][0]}–{plan[HER - 1][0] if i == 0 else plan[-1][0]} · about {part // 60}:{part % 60:02d}", 1)
    d.add_heading(f"Slide {n} · {NAMES[i]}", 2)
    r = d.add_paragraph().add_run(f"Starts {start} · about {sec} seconds")
    r.italic, r.font.color.rgb = True, DRGB(0x6B, 0x72, 0x80)
    for chunk in __import__("re").split(r"\s*\[Part \d\]\s*", SCRIPT[i].replace("[Click to play; talk over it.] ", "")):
        para = d.add_paragraph(chunk)
        para.paragraph_format.space_after, para.paragraph_format.line_spacing = DPt(8), 1.25
d.save(HERE / "KPMG_Eval_Final_Presentation_Script.docx")
print("words per slide:", [sum(len(sh.text_frame.text.split()) for sh in sl.shapes if sh.has_text_frame) for sl in prs.slides])
small = [(i + 1, r.text) for i, sl in enumerate(prs.slides) for sh in sl.shapes if sh.has_text_frame for p in sh.text_frame.paragraphs for r in p.runs if r.font.size and r.font.size < Pt(16)]
assert not small, small
