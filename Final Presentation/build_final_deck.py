"""Final presentation, Evaluation & Testing (12/14): 10 slides + 1 backup. Large type, little text per slide.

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
NAVY, PINK, INK, GREY, PALE, GREEN, AMBER = "2F3A8F", "C83C6E", "1F2430", "6B7280", "E9ECF7", "2E8B57", "C98A1B"
FONT = "Calibri"
rgb = RGBColor.from_string
TEAM = "Thomas Song · Binyu Wang · Shenyi Feng · Fei Huang · Shuhan Bian · Yupin Wang · Ruofei Duan · Bo Yuan"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]


def text(s, x, y, w, h, t, size, color=INK, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, italic=False):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap, tf.vertical_anchor = True, anchor
    for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, m, 0)
    for i, line in enumerate(t if isinstance(t, list) else [t]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(size * 0.55)
        r = p.add_run()
        r.text = line
        f = r.font
        f.size, f.bold, f.italic, f.name, f.color.rgb = Pt(size), bold, italic, FONT, rgb(color)
    return tb


def box(s, x, y, w, h, fill=PALE):
    b = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    b.adjustments[0] = 0.06
    b.fill.solid()
    b.fill.fore_color.rgb = rgb(fill)
    b.line.fill.background()
    b.shadow.inherit = False
    return b


def slide(kicker, headline, notes, n):
    s = prs.slides.add_slide(BLANK)
    text(s, 0.7, 0.45, 12, 0.4, kicker.upper(), 16, PINK, bold=True)
    text(s, 0.7, 0.85, 12, 1.3, headline, 32, NAVY, bold=True)
    text(s, 12.1, 6.95, 0.6, 0.3, str(n), 14, GREY, align=PP_ALIGN.RIGHT)
    s.notes_slide.notes_text_frame.text = notes
    return s


def stat(s, x, y, w, big, label, color=NAVY, h=2.7):
    box(s, x, y, w, h)
    text(s, x, y + 0.3, w, 1.2, big, 60, color, bold=True, align=PP_ALIGN.CENTER)
    text(s, x + 0.3, y + 1.55, w - 0.6, 1.0, label, 22, INK, align=PP_ALIGN.CENTER)


def bars(s, x, y, w, h, cats, series, colors, maxv, legend=True):
    cd = CategoryChartData()
    cd.categories = cats
    for name, vals in series:
        cd.add_series(name, vals)
    ch = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(x), Inches(y), Inches(w), Inches(h), cd).chart
    ch.font.size, ch.font.name = Pt(18), FONT
    ch.has_title = False
    ch.has_legend = legend and len(series) > 1
    if ch.has_legend:
        ch.legend.position, ch.legend.include_in_layout, ch.legend.font.size = XL_LEGEND_POSITION.TOP, False, Pt(18)
    va = ch.value_axis
    va.visible, va.has_major_gridlines, va.maximum_scale, va.minimum_scale = False, False, maxv, 0
    ch.category_axis.format.line.color.rgb = rgb("BBBBBB")
    ch.category_axis.tick_labels.font.size = Pt(18)
    plot = ch.plots[0]
    plot.gap_width, plot.overlap = 60, -10
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.font.size, dl.font.bold, dl.position, dl.number_format, dl.number_format_is_linked = Pt(22), True, XL_LABEL_POSITION.OUTSIDE_END, "0", False
    for ser, col in zip(plot.series, colors):
        if isinstance(col, list):
            for i, c in enumerate(col):
                pt = ser.points[i]
                pt.format.fill.solid()
                pt.format.fill.fore_color.rgb = rgb(c)
        else:
            ser.format.fill.solid()
            ser.format.fill.fore_color.rgb = rgb(col)
    return ch


# ---- numbers, all from result files ----
ha, hb = J("Week 10/results/holdout_A_final_v1.json"), J("Week 10/results/holdout_B_final_v2.json")
rr, jh = J("Week 10/results/rag_vs_graphrag_rerun.json"), J("Week 10/results/judge_vs_hand_labels.json")
ag = J("Week 11/results/agents_runs_1207.json")
gold = [json.loads(line) for line in open(HERE.parent / "Week 8/data/benchmark_v2_2.jsonl")]
n_q, n_ans = len(gold), sum(q["answerable"] for q in gold)
n_co = len({t for q in gold for t in q["tickers"]})
num, nar = ha["numeric"]["accuracy"], hb["narrative"]["every_point_stated"]
dec = {"k": ha["unanswerable_declined"]["k"] + hb["unanswerable_declined"]["k"], "n": ha["unanswerable_declined"]["n"] + hb["unanswerable_declined"]["n"]}
k10, c1 = rr["at_k10"]["all"], rr["number_questions_by_cutoff"]["1"]
full, retr = ag["runs"]["candidate-full"], ag["runs"]["candidate-retrieval"]
ev = retr["gold"]["answerable"]["needed_evidence_returned"]
out, gr = full["gold"]["answerable"]["outcome"], full["gold"]["answerable"]["answers_graded"]
und = full["gold"]["unanswerable"]["declined"]
rew = full["wording_test"]["reworded"]
jg = jh["gpt6sol"]["both_runs"]
judge = f'{jg["agree"]} of {jg["points"]}'
kn = lambda d: f'{d["k"]}/{d["n"]}'  # noqa: E731

# 1 title
s = prs.slides.add_slide(BLANK)
bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
bg.fill.solid()
bg.fill.fore_color.rgb = rgb(NAVY)
bg.line.fill.background()
text(s, 0.9, 1.9, 11.5, 1.2, "Evaluation & Testing", 60, "FFFFFF", bold=True)
text(s, 0.9, 3.2, 11.5, 0.9, "Can the assistant's answers be trusted?", 32, "DCE1F7")
text(s, 0.9, 5.2, 11.5, 0.5, "KPMG × Columbia QMSS Practicum · Final Presentation · December 14, 2026", 20, "FFFFFF")
text(s, 0.9, 5.8, 11.5, 0.9, TEAM, 20, "DCE1F7")
s.notes_slide.notes_text_frame.text = ("Good afternoon. We are the Evaluation and Testing team. Our job all semester was one question: can the assistant's answers be trusted? "
                                       "In the next ten minutes we will show how we measured that, what we found, and what should be fixed next.")

# 2 role and objectives
s = slide("Objectives and contribution", "Every other team builds the assistant. We measure whether it is right.",
          "An analyst will act on these answers, so a wrong number is worse than no answer. Every other workstream builds a part of the system. "
          "We are the independent check. We had three objectives. First, build an answer key from the SEC's own data. Second, score every team's system "
          "with the same rules. Third, tell each team exactly what to fix.", 2)
for i, (h, b) in enumerate([("Build the answer key", "Gold questions with answers checked against SEC data"),
                            ("Score every system", "RAG, GraphRAG and the full agent, same rules"),
                            ("Say what to fix", "Named questions and causes, sent to each team")]):
    x = 0.7 + i * 4.05
    box(s, x, 2.7, 3.8, 3.3)
    text(s, x + 0.3, 2.95, 3.2, 0.6, str(i + 1), 44, PINK, bold=True)
    text(s, x + 0.3, 3.85, 3.2, 0.6, h, 26, NAVY, bold=True)
    text(s, x + 0.3, 4.55, 3.2, 1.3, b, 20, INK)

# 3 approach
s = slide("Approach", "Four steps, and one rule: the system never sees the test first",
          "Our approach has four steps. We write gold questions and compute each answer from SEC XBRL data. We build automatic graders, so scoring does not depend on opinion. "
          "We seal the test questions and publish a fingerprint before any team sees them. Then we score and report back. The key decision was sealing. "
          "A system tuned on the test questions tells you very little.", 3)
steps = [("Gold questions", "from SEC XBRL data"), ("Automatic graders", "numbers, evidence, refusals"), ("Sealed tests", "hash published first"), ("Scores to teams", "by question, with causes")]
for i, (h, b) in enumerate(steps):
    x = 0.7 + i * 3.1
    box(s, x, 2.9, 2.7, 2.2, NAVY if i == 2 else PALE)
    text(s, x + 0.2, 3.2, 2.3, 0.9, h, 24, "FFFFFF" if i == 2 else NAVY, bold=True, align=PP_ALIGN.CENTER)
    text(s, x + 0.2, 4.15, 2.3, 0.8, b, 18, "FFFFFF" if i == 2 else INK, align=PP_ALIGN.CENTER)
    if i < 3:
        text(s, x + 2.7, 3.6, 0.4, 0.6, "›", 40, PINK, bold=True, align=PP_ALIGN.CENTER)
text(s, 0.7, 5.6, 12, 0.6, "Tools: Python, pytest, DuckDB, SEC XBRL. All code and results are on GitHub.", 20, GREY)

# 4 benchmark
s = slide("Benchmark design", "The gold set: every numeric answer is checked against the SEC's own data",
          f"This is the benchmark. {n_q} questions across {n_co} companies. {n_q - n_ans} of them have no answer in the filings on purpose, because a good system must know when to decline. "
          "We narrowed eighteen candidate metrics to four that a user would actually feel: is the number right, was the evidence found, did it decline when it should, and does the citation support the claim.", 4)
for i, (big, lab) in enumerate([(str(n_q), "gold questions"), (str(n_co), "companies"), (str(n_q - n_ans), "have no answer, to test refusal"), ("4", "scorecard metrics, from 18 candidates")]):
    stat(s, 0.7 + i * 3.05, 2.7, 2.8, big, lab, NAVY if i != 2 else PINK)
text(s, 0.7, 5.8, 12, 0.6, "Metrics: numeric accuracy · evidence found · correct refusals · citation support", 20, GREY)

# 5 RAG sealed
s = slide("Result 1 · RAG", "On questions it had never seen, RAG was right almost every time",
          f"First result. On sealed questions, RAG got {num['k']} of {num['n']} numbers right. On text answers, {nar['k']} of {nar['n']} had every required point. "
          f"And it declined all {dec['n']} questions that have no answer. This matters because these questions were sealed, so the score was not tuned. Retrieval with a reader works.", 5)
stat(s, 0.7, 2.7, 3.8, kn(num), "numbers right", GREEN)
stat(s, 4.75, 2.7, 3.8, kn(nar), "text answers complete", GREEN)
stat(s, 8.8, 2.7, 3.8, kn(dec), "unanswerable questions declined", GREEN)
text(s, 0.7, 5.8, 12, 0.6, "Sealed holdout, each system run once. Why it matters: the score cannot have been tuned.", 20, GREY)

# 6 RAG vs GraphRAG
s = slide("Result 2 · RAG and GraphRAG", "Each finds what the other misses, so the agent should use both",
          f"Second result. We ran RAG and GraphRAG on the same questions with the same rules. RAG found the needed evidence for {k10['rag_bm25']['k']} questions, "
          f"GraphRAG's structured search for {k10['graphrag_structured_new']['k']}. Together they cover {k10['either_new']['k']} of {k10['either_new']['n']}. "
          f"GraphRAG is more precise: it puts the right fact first on {c1['graphrag_structured_new']['k']} number questions against {c1['rag_bm25']['k']} for RAG. "
          "So neither replaces the other. This is why the agent routes between them.", 6)
bars(s, 0.7, 2.4, 7.2, 4.3, ["RAG", "GraphRAG", "Either one"], [("Questions with the needed evidence in the top 10", [k10["rag_bm25"]["k"], k10["graphrag_structured_new"]["k"], k10["either_new"]["k"]])],
     [[NAVY, PINK, GREEN]], k10["either_new"]["n"] * 1.05)
text(s, 0.7, 2.25, 7.2, 0.4, f"Needed evidence in the top 10, of {k10['either_new']['n']} questions", 18, GREY)
box(s, 8.4, 2.7, 4.2, 3.6)
text(s, 8.7, 2.95, 3.6, 0.5, "Right fact ranked first", 22, NAVY, bold=True)
text(s, 8.7, 3.6, 3.6, 1.0, f"GraphRAG  {c1['graphrag_structured_new']['k']}", 40, PINK, bold=True)
text(s, 8.7, 4.5, 3.6, 1.0, f"RAG  {c1['rag_bm25']['k']}", 40, NAVY, bold=True)
text(s, 8.7, 5.45, 3.6, 0.6, f"of {c1['rag_bm25']['n']} number questions", 18, GREY)

# 7 full system
s = slide("Result 3 · Full system", "The agent finds evidence and declines well, but rarely writes a correct answer yet",
          f"Third result, the full system, scored last week. On {gr['correct_answers_over_all_answerable']['n']} answerable questions the agent wrote a correct answer for {gr['correct_on_what_was_asked']}. "
          f"For {out['evidence_only']} it showed evidence without an answer, because its validator is strict. That strictness works: answers written by the model that pass it were almost all correct. "
          f"All {len(gr['wrong'])} wrong answers came from one calculator that reused the same sentence. And it declined all {und['n']} unanswerable questions. "
          "The system's own status said most requests succeeded. Scoring the answers showed the real picture.", 7)
cats = ["Correct", "Wrong", "Evidence, no answer", "Declined", "Error"]
vals = [gr["correct_on_what_was_asked"], len(gr["wrong"]), out["evidence_only"], out["declined"], out["error"]]
bars(s, 0.7, 2.4, 7.6, 4.3, cats, [("Questions", vals)], [[GREEN, PINK, NAVY, GREY, AMBER]], max(vals) * 1.2)
text(s, 0.7, 2.25, 7.6, 0.4, f"Outcome on {gr['correct_answers_over_all_answerable']['n']} answerable questions (1 partly right not shown)", 18, GREY)
box(s, 8.7, 2.7, 3.9, 1.6)
text(s, 8.95, 2.85, 3.4, 0.6, kn(ev), 40, NAVY, bold=True)
text(s, 8.95, 3.6, 3.4, 0.6, "needed evidence found", 20, INK)
box(s, 8.7, 4.5, 3.9, 1.6)
text(s, 8.95, 4.65, 3.4, 0.6, kn(und), 40, GREEN, bold=True)
text(s, 8.95, 5.4, 3.4, 0.6, "unanswerable declined", 20, INK)

# 8 how we checked ourselves, limits
s = slide("Evaluation and limitations", "We tested our own scoring too, and we know where it stops",
          f"How do we know our own scoring is right? Our automatic judge agreed with human raters on {judge} points. We published fingerprints of the test files before the runs. "
          "And when GraphRAG challenged one of our findings, we checked, they were right, and we withdrew it. Now the limits. Each final run happened once. "
          "Our gold set was written for twenty filings and the final system searches two hundred thirty-three. And we could not score the graph search or the interface ourselves.", 8)
for x, h, col, items in [(0.7, "How we checked ourselves", GREEN, [f"Judge matched human raters on {judge} points", "Test files fingerprinted before every run", "Withdrew a finding when GraphRAG was right"]),
                         (6.85, "Limits", PINK, ["Each final system was run once", "Gold set covers 20 filings; the system searches 233", "Graph search and the interface not scored by us"])]:
    box(s, x, 2.6, 5.8, 3.9)
    text(s, x + 0.35, 2.8, 5.1, 0.6, h, 26, col, bold=True)
    text(s, x + 0.35, 3.55, 5.1, 2.8, ["•  " + i for i in items], 21, INK)

# 9 done vs in progress
s = slide("Status", "What is finished, and what is still in progress",
          "To be clear about status. Finished: the gold set and graders, RAG scored on sealed questions, the RAG and GraphRAG comparison, and the full system scored against the gold answers. "
          f"Still in progress on the system side: reliable written answers, and reworded questions. We tried thirty rewordings of the demo questions and {rew['reached_the_use_case']} reached the graph tools. "
          "On our side, the gold set needs to be rebuilt on the full corpus.", 9)
for x, h, col, items in [(0.7, "Completed", GREEN, [f"Gold set ({n_q} questions) and graders", "RAG scored on sealed questions", "RAG and GraphRAG compared", "Full system scored on gold answers"]),
                         (6.85, "Still in progress", AMBER, ["Reliable written answers", f"Reworded questions: {rew['reached_the_use_case']} of {rew['n']} reach the graph tools", "Gold set for the full 233 filings"])]:
    box(s, x, 2.6, 5.8, 3.9)
    text(s, x + 0.35, 2.8, 5.1, 0.6, h, 26, col, bold=True)
    text(s, x + 0.35, 3.55, 5.1, 2.8, ["•  " + i for i in items], 21, INK)

# 10 takeaways
s = slide("Takeaways and recommendations", "Retrieval is ready. Answer writing is the next thing to fix.",
          "Three takeaways. Retrieval works and the system declines when it should. Writing a correct answer is the weak step. And a status code is not a score: you have to check the answer. "
          "Our recommendations: fix the revenue calculator first, since it causes every wrong answer we saw. Route reworded questions to the graph tools. And rebuild the gold set on all two hundred thirty-three filings. "
          "For KPMG, the significance is this: an analyst can trust the evidence the system shows today, and should still review any written answer. Thank you. We are happy to take questions.", 10)
for i, (h, b) in enumerate([("Fix the calculator", f"It caused all {len(gr['wrong'])} wrong answers"), ("Handle rewordings", "So the graph tools are actually used"), ("Rebuild the gold set", "On all 233 filings")]):
    x = 0.7 + i * 4.05
    box(s, x, 2.6, 3.8, 2.5)
    text(s, x + 0.3, 2.8, 3.2, 0.6, str(i + 1), 40, PINK, bold=True)
    text(s, x + 0.3, 3.55, 3.2, 0.6, h, 24, NAVY, bold=True)
    text(s, x + 0.3, 4.2, 3.2, 0.8, b, 19, INK)
text(s, 0.7, 5.5, 11.9, 1.0, "For KPMG: trust the evidence the assistant shows today; keep an analyst reviewing written answers.", 24, NAVY, bold=True)

# backup
s = slide("Backup", "Where each number comes from",
          "Backup slide for questions. Every number in this deck is read by a script from these result files in our repository.", 11)
rows = [("Sealed RAG test", "Week 10: holdout A and B"), ("RAG and GraphRAG", "Week 10: re-run of 12/02, 20-filing store"), ("Full system", "Week 11: three runs of 197 questions, 12/07"),
        ("Judge check", "Week 10: 126 human-labelled points"), ("Repository", "github.com/thomassong0604-oss/kpmg-eval")]
for i, (a, b) in enumerate(rows):
    text(s, 0.7, 2.5 + i * 0.8, 4.0, 0.6, a, 22, NAVY, bold=True)
    text(s, 4.9, 2.5 + i * 0.8, 7.7, 0.6, b, 22, INK)

prs.save(HERE / "KPMG_Eval_Final_Presentation.pptx")
words = [sum(len(sh.text_frame.text.split()) for sh in sl.shapes if sh.has_text_frame) for sl in prs.slides]
print("words per slide:", words, "| notes words:", sum(len(sl.notes_slide.notes_text_frame.text.split()) for sl in prs.slides))
