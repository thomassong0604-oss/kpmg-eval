"""Final Team Report, Evaluation & Testing (due 12/17). Builds the Word file and its four figures.

    python3 build_final_report.py   -> KPMG_Eval_Final_Team_Report.docx

Result numbers are read from the result files through the presentation build script (same variables as the deck).
Numbers from weeks 3-8 are quoted from the midpoint memo and check-ins 1-4 and are marked as such in the text.
"""
import runpy
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from docx import Document  # noqa: E402
from docx.enum.table import WD_TABLE_ALIGNMENT  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.shared import Inches, Pt, RGBColor  # noqa: E402

HERE = Path(__file__).resolve().parent
import sys  # noqa: E402
sys.path.insert(0, str(HERE.parent / "Final Presentation"))
G = runpy.run_path(str(HERE.parent / "Final Presentation" / "build_final_deck.py"))   # also rebuilds the deck; harmless
g = type("N", (), G)
NAVY, PINK, GREEN, AMBER, GREY, LIGHT = "#2F3A8F", "#C83C6E", "#2E8B57", "#C98A1B", "#6B7280", "#B9C0E0"
kn, frac, wilson, wilson_lohi = g.kn, g.frac, g.wilson, g.wilson_lohi
R, GR, EI = g.R, g.G, g.E_
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False, "axes.spines.right": False})

# ---------------- figures ----------------
def fig1():
    fig, ax = plt.subplots(figsize=(7.2, 2.3))
    ax.axis("off")
    stages = [("Question", "gold or test set", GREY), ("Find evidence", "RAG · GraphRAG", NAVY), ("Read + calculate", "Agent", NAVY), ("Answer + citation", "or a refusal", NAVY)]
    checks = [None, "Evidence found\n(recall@k, rank)", "Numeric accuracy\n+ cause label", "Citation support\nCorrect refusals"]
    for i, ((a, b, c), chk) in enumerate(zip(stages, checks)):
        x = i * 2.5
        ax.add_patch(plt.Rectangle((x, 1.15), 2.05, 0.85, color=c))
        ax.text(x + 1.02, 1.68, a, ha="center", va="center", color="white", weight="bold", fontsize=8.5)
        ax.text(x + 1.02, 1.36, b, ha="center", va="center", color="white", fontsize=7.5)
        if i < 3:
            ax.annotate("", (x + 2.45, 1.57), (x + 2.1, 1.57), arrowprops=dict(arrowstyle="->", color=GREY))
        if chk:
            ax.add_patch(plt.Rectangle((x, 0.1), 2.05, 0.75, fill=False, ec=PINK, lw=1.3))
            ax.text(x + 1.02, 0.47, chk, ha="center", va="center", color=PINK, fontsize=7.5)
            ax.annotate("", (x + 1.02, 0.87), (x + 1.02, 1.13), arrowprops=dict(arrowstyle="<-", color=PINK))
    ax.text(1.02, 0.47, "What Evaluation\nscores at each stage", ha="center", va="center", color=PINK, weight="bold", fontsize=7.5)
    ax.set_xlim(-0.1, 9.7)
    ax.set_ylim(0, 2.1)
    fig.savefig(HERE / "fig1_pipeline.png", dpi=200, bbox_inches="tight")


def fig2():
    sets = [("Sealed\nholdout", g.h_num), ("645-filing\nindex", g.xbg["numeric_accuracy_strict"]), ("100 other\ncompanies", g.xcg["numeric_accuracy_strict"]), ("Messy\nwording", g.d_none)]
    fig, ax = plt.subplots(figsize=(6.4, 2.9))
    for i, (n, d) in enumerate(sets):
        lo, hi = wilson_lohi(d)
        p = frac(d)
        ax.bar(i, p, color=GREEN if i < 2 else AMBER, width=0.6, yerr=[[p - lo], [hi - p]], capsize=4, ecolor="#1F2430")
        ax.text(i, 0.04, f"{p:.0%}", ha="center", color="white", weight="bold", fontsize=12)
    ax.set_xticks(range(4), [f"{n}\n{kn(d)}" for n, d in sets])
    ax.set_ylim(0, 1.05)
    ax.set_yticks([0, 0.5, 1], ["0%", "50%", "100%"])
    ax.set_ylabel("Numeric accuracy")
    fig.savefig(HERE / "fig2_rag_sets.png", dpi=200, bbox_inches="tight")


def fig3():
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 3.0), gridspec_kw={"width_ratios": [1, 1.05]})
    who = [("both", "Both", "#8E97C9"), ("only_rag", "Only RAG", NAVY), ("only_graphrag", "Only GraphRAG", PINK), ("neither", "Neither", "#D5D8E0")]
    for i, t in enumerate(g.tsel):
        bottom = 0
        for k, lab, c in who:
            v = g.tov[t][k]
            a.bar(i, v, bottom=bottom, color=c, width=0.6, label=lab if i == 0 else None)
            if v >= 6:
                a.text(i, bottom + v / 2, str(v), ha="center", va="center", color="white" if c in (NAVY, PINK) else "#1F2430", weight="bold", fontsize=9)
            bottom += v
    a.set_xticks(range(3), [f"{t}\n({g.tov[t]['scored_by_both']})" for t in g.tsel])
    a.set_ylabel("Questions")
    a.legend(frameon=False, fontsize=8, ncol=2, loc="upper right")
    a.set_title("(a) Who finds the needed evidence", fontsize=10, loc="left")
    for key, lab, c in ((R, "RAG", NAVY), (GR, "GraphRAG", PINK)):
        ys = [g.cut[k][key]["k"] for k in g.ks]
        b.plot(range(len(g.ks)), ys, marker="o", color=c, label=lab, lw=2)
        for x, y in enumerate(ys):
            other = g.cut[g.ks[x]][GR if key == R else R]["k"]
            b.text(x, y + (4 if y >= other else -8), str(y), ha="center", color=c, fontsize=9)
    b.set_xticks(range(len(g.ks)), g.ks)
    b.set_xlabel("Results allowed (k)")
    b.set_ylim(20, 95)
    b.set_ylabel(f"Number questions found (of {g.cut['1'][R]['n']})")
    b.legend(frameon=False, fontsize=8, loc="lower right")
    b.set_title("(b) Found within the top k", fontsize=10, loc="left")
    fig.tight_layout()
    fig.savefig(HERE / "fig3_rag_graphrag.png", dpi=200, bbox_inches="tight")


def fig4():
    o, gr = g.out, g.gr
    correct, wrong = gr["correct_on_what_was_asked"], len(gr["wrong"])
    parts = [("Correct answer", correct, GREEN), ("Partly right", o["answered"] - correct - wrong, "#9BD0B0"), ("Wrong answer", wrong, PINK),
             ("Evidence shown, no answer written", o["evidence_only"], LIGHT), ("Declined", o["declined"], "#D5D8E0"), ("Error", o["error"], AMBER)]
    fig, ax = plt.subplots(figsize=(7.2, 1.6))
    left = 0
    for lab, v, c in parts:
        ax.barh(0, v, left=left, color=c, label=f"{lab} ({v})", height=0.5)
        if v >= 9:
            ax.text(left + v / 2, 0, str(v), ha="center", va="center", color="white" if c in (GREEN, PINK, AMBER) else "#1F2430", weight="bold")
        left += v
    assert left == g.fa["n"], left
    ax.set_yticks([])
    ax.set_xlim(0, g.fa["n"])
    ax.set_xlabel(f"Answerable gold questions (n = {g.fa['n']}), frozen candidate, full mode")
    ax.spines["left"].set_visible(False)
    ax.legend(frameon=False, fontsize=8, ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.0))
    fig.savefig(HERE / "fig4_agent_outcomes.png", dpi=200, bbox_inches="tight")


for f in (fig1, fig2, fig3, fig4):
    f()
    plt.close("all")

# ---------------- document helpers ----------------
d = Document()
for s in d.sections:
    s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Inches(1)
st = d.styles["Normal"]
st.font.name, st.font.size = "Calibri", Pt(11)
st.paragraph_format.space_after, st.paragraph_format.line_spacing = Pt(6), 1.08
for name, size in (("Heading 1", 15), ("Heading 2", 12)):
    h = d.styles[name]
    h.font.name, h.font.size, h.font.bold, h.font.color.rgb = "Calibri", Pt(size), True, RGBColor(0x2F, 0x3A, 0x8F)
    rf = h.element.rPr.rFonts
    for a in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
        rf.attrib.pop(qn("w:" + a), None)
    rf.set(qn("w:ascii"), "Calibri")
    rf.set(qn("w:hAnsi"), "Calibri")
    h.paragraph_format.space_before, h.paragraph_format.space_after, h.paragraph_format.keep_with_next = Pt(12 if size == 15 else 8), Pt(4), True


def P(text, bold_lead=None, italic=False, size=None, after=None, align=None):
    p = d.add_paragraph()
    if bold_lead:
        p.add_run(bold_lead + " ").bold = True
    r = p.add_run(text)
    r.italic = italic
    if size:
        for run in p.runs:
            run.font.size = Pt(size)
    if after is not None:
        p.paragraph_format.space_after = Pt(after)
    if align:
        p.alignment = align
    return p


def B(text, lead=None):
    p = d.add_paragraph(style="List Bullet")
    if lead:
        p.add_run(lead + " ").bold = True
    p.add_run(text)
    p.paragraph_format.space_after = Pt(2)


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), hexcolor)
    tcPr.append(sh)


def T(caption, rows, widths, size=9.5):
    if caption:
        cap = P(caption, size=9.5, after=2)
        cap.runs[0].bold = True
        cap.paragraph_format.keep_with_next = True
    t = d.add_table(rows=len(rows), cols=len(widths))
    t.style, t.alignment, t.autofit = "Table Grid", WD_TABLE_ALIGNMENT.CENTER, False
    for j, w in enumerate(widths):
        t.columns[j].width = Inches(w)
    for row_ in t.rows:
        cs = OxmlElement("w:cantSplit")
        row_._tr.get_or_add_trPr().append(cs)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = t.cell(i, j)
            c.width = Inches(widths[j])
            c.text = ""
            run = c.paragraphs[0].add_run(str(val))
            run.font.size, run.bold = Pt(size), i == 0
            c.paragraphs[0].paragraph_format.space_after = Pt(0)
            if i == 0:
                shade(c, "2F3A8F")
                run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            elif i % 2 == 0:
                shade(c, "F1F3FA")
    d.add_paragraph().paragraph_format.space_after = Pt(0)


def F(path, caption, width=6.3):
    p = d.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(HERE / path), width=Inches(width))
    c = P(caption, size=9.5, after=8)
    c.runs[0].bold = True


# ---------------- numbers used in the text ----------------
xbg, xcg, k10, ov, cut, co = g.xbg, g.xcg, g.k10, g.ov, g.cut, g.co
out, gr, ev, fil, und, und_r, rew = g.out, g.gr, g.ev, g.fil, g.und, g.und_r, g.rew
llm, jg, lat, scale = gr["by_writer"]["llm"], g.jg, g.lat, g.scale
miss_b = xbg["numeric_accuracy_strict"]["n"] - xbg["numeric_accuracy_strict"]["k"]
d_gold = g.d_runs["gold"]["numeric_accuracy"]
partial = out["answered"] - gr["correct_on_what_was_asked"] - len(gr["wrong"])
msft = sum(q["tickers"] == ["MSFT"] for q in g.gold if q["answerable"])
ca, cb = g.ha["citations"], g.hb["citations"]
chunks_exist = {"k": ca["cited_chunks_exist"]["k"] + cb["cited_chunks_exist"]["k"], "n": ca["cited_chunks_exist"]["n"] + cb["cited_chunks_exist"]["n"]}
fig_in_chunk = ca["lookup_figure_in_a_cited_chunk"]
c2 = g.xc["configs"]["gold"]
import demo_grade_one  # noqa: E402
demo = demo_grade_one.lines()

# ---------------- title ----------------
t = d.add_paragraph()
r = t.add_run("Evaluation & Testing: Final Team Report")
r.bold, r.font.size, r.font.color.rgb = True, Pt(20), RGBColor(0x2F, 0x3A, 0x8F)
t.paragraph_format.space_after = Pt(2)
P("QMSS 5052 Practicum, KPMG × Columbia · December 17, 2026", size=10.5, after=2)
P("Team: Evaluation & Testing. Leads: Chuan-Yeu (Thomas) Song, Binyu Wang. Members: Shenyi Feng, Fei Huang, Shuhan Bian, Yupin Wang, Ruofei Duan, Bo Yuan.", size=10.5, after=2)
P("Code, benchmarks and result files: github.com/thomassong0604-oss/kpmg-eval (one folder per week; branch post-freeze-rerun-1202 for work after the 11/30 code freeze).", size=10.5, after=8)

# ---------------- 1 ----------------
d.add_heading("1. Introduction and Project Objectives", 1)
P("The practicum built an AI assistant that answers questions about SEC 10-K and 10-Q filings. The Data team supplies filings and structured facts, the RAG and GraphRAG teams retrieve evidence, the Agents team reasons over that evidence and writes the answer, and the UI team presents it. "
  "Our workstream is the independent check on all of them. Our question for the whole semester was: can the assistant's answers be trusted, and when they cannot, which stage failed?")
P("That is the question the client cares about. In audit and advisory work a confidently wrong number costs more than an honest “not disclosed”. A fluent answer with the wrong fiscal period is worse than no answer, because an analyst may act on it. "
  "So we grade exact figures, the source behind each figure, and whether the system declines questions the filings cannot answer. We do not grade how good an answer sounds.")
P("We set three objectives and four deliverables:")
B("an answer key whose numeric answers are computed from the SEC's own XBRL data, never typed by hand;", "Build the answer key:")
B("RAG, GraphRAG and the full agent, with the same questions and the same rules, so the architectures can be compared fairly;", "Score every system:")
B("each failure traced to a cause and to the team that can fix it.", "Say what to fix:")
P(f"The deliverables were (1) a gold set, which ended at {g.n_q} questions on {g.n_co} companies; (2) graders for numeric accuracy, evidence retrieval, refusals and citation support, each tested before it scored anyone; "
  "(3) a harness and one-command run kits that any team can run on its own system; and (4) a diagnosis sent to each team after every round. Figure 1 shows where each measurement sits in the project's pipeline.")
F("fig1_pipeline.png", "Figure 1. The assistant's pipeline (top) and what the Evaluation workstream scores at each stage (bottom).", 6.2)
P(f"Our work connects to the broader project as a feedback loop. Over the semester we built {g.n_q + g.n_extra} test questions, scored {g.n_scored:,} system responses across {len(g.builds)} builds of three systems, and reported to the teams in weekly rounds. "
  "Section 3.4 lists the changes other teams shipped in response, and Appendix D shows the repository and a grader run.")

# ---------------- 2 ----------------
d.add_heading("2. Approach and Implementation", 1)
d.add_heading("2.1 Benchmark development", 2)
P("The benchmark grew with the project (Table 1). Every numeric answer is computed in code from XBRL facts and read twice from the SEC API; narrative answers list the points a complete answer must state. "
  "Validation checks ran on every version: for Gold Set v1, seven accounting identities hold and all 110 Microsoft figures appear in the raw filing (Midpoint Memo); for Gold Set v2, 55 of 55 re-reads agree and 18 of 18 quarterly figures sum to the reported totals (Check-In 3). "
  "Problems we found in the source data became test questions. NetApp tags three 10-Qs one fiscal year behind its own text, and McKesson's statement net income includes noncontrolling interests, so questions now say which figure is wanted and the other is scored as wrong.")
T("Table 1. How the benchmark and the test suite grew.", [
    ("When", "Benchmark", "What changed and why"),
    ("Week 4 (10/15)", "v0: 33 questions, 7 companies", "First answers computed from 32 XBRL facts; shared ID key agreed with RAG and GraphRAG (company, filing, section, fact). 26 automated tests."),
    ("Week 5 (10/22)", "v1: 100 questions", "Moved onto RAG's pilot corpus and the real Microsoft 10-Q. After KPMG's feedback, cut 18 candidate metrics to 4."),
    ("Weeks 6–7 (11/5)", f"v2: {g.n_q} questions, {g.n_co} companies, 21 filings", "Rebuilt within a day around the Data team's ten companies. Each question records the route it needs. 11 relationship questions written with GraphRAG."),
    ("Week 8 (11/12)", "v2.2: same questions, fairer grading", "Round 1 with every team. RAG's three grading notes accepted (precision, multi-part answers, routes); 25 anchors corrected. 101 tests."),
    ("Weeks 9–10 (11/30)", f"Five more sets, {g.n_extra} questions", "Sealed holdouts, XBRL-generated sets, messy wording and abstention (Table 2), built so scores could not be tuned. 198 tests in the Week 10 suite."),
    ("Week 11 (12/7)", "197-question run kit", f"{g.n_q} gold questions plus 42 wording tests, run by the Agents team on its baseline and final candidate."),
], [1.15, 1.75, 3.6])
d.add_heading("2.2 Choosing metrics and labelling causes", 2)
P("Each member first proposed a metric adapted from published work on financial question answering (FinQA, TAT-QA, FinanceBench) and on RAG evaluation (Ragas, ALCE) [1–5]. By Week 5 we had 18 candidates, and KPMG asked for three to five. "
  "We scored all 18 on five criteria (does it measure an outcome, is it automatic, is it validated, does it have an owner, does it work for any architecture) and kept four headline metrics: numeric answer accuracy, evidence found, correct refusals and citation support. The rest became diagnostics. "
  f"A score alone does not tell a team what to fix, so the numeric grader also assigns one of {len(g.LABELS) - 1} cause labels to every miss, such as wrong period, wrong sign, wrong scale or false refusal (Appendix C). In our Benchmark & Experimental Protocol (November 16) we proposed a success criterion for each metric before the final runs [10]; Table 3 in Section 3 reports the final results against those criteria.")
d.add_heading("2.3 Testing the tester", 2)
P("A score is only as good as its grader. Our first pattern-based grader agreed with human labels on 2 of 10 answers. The rebuilt grader agreed on 28 of 31 held-out answers and graded structured answers correctly 99.5% of the time across 189 planted errors (Midpoint Memo). "
  "That result led to a design decision: we asked the Agents team for a structured answer format so that grading would not depend on parsing free text. For narrative answers we built an LLM judge and did not use it until it had been checked: "
  f"against two human raters it agreed on {jg['agree']} of {jg['points']} points (Cohen's κ = {jg['kappa']:.2f}) [8]. As a second check, our numeric grader and RAG's own grader, written separately, were compared on every sealed and XBRL question and disagreed on none.")
P("A worked example shows the whole path. The gold question below has its answer computed from two XBRL revenue facts. The grader passes the correct answer and labels the agent's actual answer with its cause: the 18.3% is real, but it is the growth for the quarter, not the nine months.", after=3)
for line in demo:
    q = d.add_paragraph()
    q.paragraph_format.left_indent, q.paragraph_format.space_after = Inches(0.3), Pt(0)
    rr_ = q.add_run(line)
    rr_.font.name, rr_.font.size = "Consolas", Pt(8.5)
P("Output of Final Presentation/demo_grade_one.py, which runs the production grader on gold question EV1-030.", size=9.5, italic=True, after=8)
d.add_heading("2.4 Sealed and generated test sets", 2)
P("The most important change in approach came after round 1. Once teams had seen the gold questions, a high score on them could mean a better system or a system tuned to the test. We therefore added five sets that could not be tuned to (Table 2). "
  "For the sealed sets we published a hash of the question file before the run, fixed the settings in advance, and each system ran once.")
T("Table 2. The six test sets.", [
    ("Test set", "Questions", "What it tests", "How answers are known"),
    ("Gold set v2.2", g.n_q, "Development and diagnosis; all three systems", "Computed from XBRL; narrative points hand-written and reviewed"),
    ("Sealed holdout A, B", g.n_hold, "Questions no team had seen", "Same method as gold; file hash published first"),
    ("XBRL sets A/B and C2", g.n_xbrl, "Scale (645 filings, 261 companies) and companies outside the gold set", "Generated from SEC XBRL facts by script"),
    ("Messy wording (D)", g.n_d, "Typos and casual phrasing", "Rewrites of gold questions; same answers"),
    ("Abstention (E)", g.n_e, "Questions that must be declined", "By construction: out of scope or not disclosed"),
], [1.45, 0.8, 2.25, 2.0])
d.add_heading("2.5 Running other teams' systems", 2)
P("Our workspace could not reach GraphRAG's graph, the Agents' API or the Data team's database. Instead of waiting for access, we packaged each evaluation as a one-command kit that the owning team ran, returning the output files to us privately. "
  "We pinned every commit and file hash, and re-ran what we could on shared stores to confirm the numbers (for example, 155 of 155 questions matched on GraphRAG's 20-filing store). Because the Data team keeps exports off GitHub and our repository is public, other teams' raw outputs stay in private folders and only scores are published. ")
d.add_heading("2.6 How the team was organised", 2)
P("Each of the eight members owned one metric or interface from Week 3 to the end, and each of the other teams had one named liaison on ours, so a question about a result always had one person to go to. "
  "The two leads divided the work, set weekly priorities and brought the results together: Thomas Song owned the gold set and the links to the Data team and KPMG, and Binyu Wang owned reasoning-step scoring, the link to the Agents team, and most of the slides and scripts. "
  "Round 1 and round 2 were led by Shenyi Feng (numeric accuracy), with Shuhan Bian on RAG retrieval, Ruofei Duan on GraphRAG, Bo Yuan on latency, cost and consistency, Yupin Wang on refusals and Fei Huang on citations and evidence anchors. "
  "Each member also carried out an individual analysis on the team's results; several are cited in Section 3, and Appendix A lists each person's contributions.")

# ---------------- 3 ----------------
d.add_heading("3. Results and Evidence of Accomplishments", 1)
P("Table 3 is the final scorecard: the three systems on the four headline metrics, against the criteria we proposed in the protocol before the final runs. Sections 3.1 to 3.3 interpret each column.")
T("Table 3. Final scorecard against the criteria proposed in the Benchmark & Experimental Protocol (95% intervals in brackets).", [
    ("Metric and proposed criterion", "RAG", "GraphRAG (structured search)", "Full agent (frozen candidate)", "Criterion"),
    ("Numeric accuracy: at least 0.90 on the holdout", f"{kn(g.h_num)} = {frac(g.h_num):.2f} [{wilson(g.h_num)}]", "Retrieval only; not applicable", f"{gr['correct_on_what_was_asked']} of {g.fa['n']} questions answered correctly; {llm['correct_on_what_was_asked']} of {llm['answered']} validated model answers correct", "Met by RAG; interval reaches below 0.90"),
    ("Refusal: no invented figure for an unanswerable question", f"{kn(g.all_dec)} declined", "Not applicable", f"{kn(und)} declined", "Met by both"),
    ("Evidence in the top 10: at least 0.85", f"{kn(k10[R])} = {frac(k10[R]):.2f} (keyword search, re-run)", f"{kn(k10[GR])} = {frac(k10[GR]):.2f}", f"Needed evidence returned for {kn(ev)} = {frac(ev):.2f}", f"Met only by the two together: {kn(k10[EI])} = {frac(k10[EI]):.2f}"),
    ("Citation support: cited passages exist; at least 95% contain the figure", f"{kn(chunks_exist)} exist; figure in a cited passage {kn(fig_in_chunk)}", "Not applicable", f"Gold filing among the evidence for {kn(fil)}", "Met by RAG"),
    ("Narrative: reported once the judge agrees with humans (κ at least 0.6)", f"κ = {jg['kappa']:.2f}; {kn(g.h_nar)} complete", "Not applicable", "Not scored", "Met"),
], [1.75, 1.3, 1.05, 1.4, 1.0], size=8.5)
d.add_heading("3.1 RAG: accurate on unseen questions, with known weak spots", 2)
P(f"In round 1 (11/11) RAG gave the project its first answer-level result: 89 of 94 numbers right on Gold Set v2.2 and 12 of 12 unanswerable questions declined (Check-In 4). Yupin Wang's review of the 16 answerable questions RAG declined in that round found that 10 needed a source no team had loaded (7 Exhibit 21, 3 a held NetApp filing), 3 required ranking several companies, 1 was a retrieval miss and 2 stated the right number but were flagged as unanswered, which is why we report misses by cause and list out-of-corpus questions apart.")
P(f"The sealed sets then tested whether that would hold on questions RAG had never seen (Figure 2). "
  f"It did: {kn(g.h_num)} numeric answers were right on the sealed holdout. The set is small, so the 95% interval is wide ({wilson(g.h_num)}) [6]. On the 645-filing index RAG scored {kn(xbg['numeric_accuracy_strict'])}, "
  f"and the same {scale['frozen']['n']} questions scored {scale['frozen']['k']} on a 20-filing index and {scale['full']['k']} on 645, so a corpus about thirty times larger did not reduce accuracy. "
  f"Accuracy fell to {kn(xcg['numeric_accuracy_strict'])} on one hundred companies outside the gold set, mostly quarterly filings, and to {kn(g.d_none)} on messy wording.")
F("fig2_rag_sets.png", "Figure 2. RAG numeric accuracy across four test sets. Black lines are 95% Wilson intervals.", 5.2)
P(f"Three behaviours stayed strong on every set. Narrative answers stated every required point on {kn(g.h_nar)} sealed questions (17 of 18 with RAG's final version). Every question with no answer was declined: {kn(g.all_dec)} across the holdout and abstention sets. "
  f"And on the large index every answer cited the filing the gold answer uses ({kn(g.cite)}). The run cost about ${lat['cost_usd_per_question']:.3f} per question with a median response time of {lat['total_ms']['median'] / 1000:.1f} seconds (RAG's own logs, holdout A); across the holdout runs the 95th-percentile response time was between 5.6 and 6.5 seconds (Bo Yuan's latency and cost analysis).")
P(f"The cause labels explain the misses. Of {miss_b} misses on the 645-filing set, {xbg['labels']['false_refusal']} were refusals of answerable questions and {xbg['labels']['wrong_sign']} were sign errors, mostly cash payments reported as negative; only {xbg['labels']['wrong_value']} gave a wrong value. "
  f"For an analyst this is the safer way to fail.")
P(f"On messy wording, giving RAG the correct filing raised the score from {g.d_none['k']} to {d_gold['k']} of {d_gold['n']}, so most of that loss comes from choosing the wrong filing, not from misreading it. "
  "Shuhan Bian's paired analysis of RAG's own rerun points the same way but shows how thin the evidence is: counting a question as passed only if all three rewrites were answered correctly, a filing filter raised the count from 49 to 55 of 78, with seven questions improving and one getting worse (exact McNemar p = 0.07), so we treat the filter as a sensible default and not a proven gain.")
P(f"The drop on other companies is not explained by filing type alone: on the 645-filing set 10-Qs and 10-Ks scored alike ({kn(xbg['by_form']['10-Q'])} and {kn(xbg['by_form']['10-K'])}). "
  f"Of the {c2['numeric_accuracy_strict']['n'] - c2['numeric_accuracy_strict']['k']} misses on those companies, {c2['labels']['false_refusal']} were refusals and {c2['labels']['wrong_value']} were wrong values, and RAG's own trace splits them evenly between retrieval ({c2['misses_by_rags_error_source']['retrieval']}) and reading ({c2['misses_by_rags_error_source']['reading']}). "
  "Our reading is that the system was tuned on ten companies' reporting styles and is less sure of itself on the rest, which is a reason to widen the gold set (Section 5).")
d.add_heading("3.2 RAG and GraphRAG are complementary", 2)
P(f"We compared the two retrieval systems on the same questions with each team's own code (re-run 12/02 on the shared 20-filing store). RAG returned the needed evidence in its top ten results for {k10[R]['k']} of {k10[R]['n']} questions, GraphRAG's structured search for {k10[GR]['k']}, "
  f"and at least one of them for {k10[EI]['k']}. Only {ov['both']} questions were found by both; {ov['only_rag']} were found only by RAG and {ov['only_graphrag']} only by GraphRAG (Figure 3a). "
  f"The split follows question type. On lookups GraphRAG alone adds {g.tov['Lookup']['only_graphrag']} questions; on calculations RAG alone adds {g.tov['Calculation']['only_rag']}; narrative questions are found only by RAG, because structured search stores numbers and not paragraphs. "
  f"It also follows company: on Microsoft RAG leads {co['Microsoft'][R]['k']} to {co['Microsoft'][GR]['k']} of {co['Microsoft'][R]['n']}, and on the other nine companies GraphRAG leads {co['other'][GR]['k']} to {co['other'][R]['k']} of {co['other'][R]['n']}.")
F("fig3_rag_graphrag.png", "Figure 3. (a) Questions for which each system returns the needed evidence in its top 10, by question type. (b) Number questions found as more results are allowed. GraphRAG = structured search; the graph search was not re-run.", 6.4)
P(f"GraphRAG is the more precise of the two. Allowed a single result, it returns the right fact for {cut['1'][GR]['k']} of {cut['1'][GR]['n']} number questions against {cut['1'][R]['k']} for RAG; from five results on, RAG leads (Figure 3b). "
  "Rank and coverage are different things, as Ruofei Duan's analysis of GraphRAG's November ranking update showed: the right figure at rank one rose from 26 to 60 of 93 questions while complete coverage in the top ten stayed at 63, and in nine questions the first result held one required number while another input was still missing (five of them calculations). "
  "A calculation needs every input, so we report both measures. Neither system replaces the other, which is the empirical case for the Agents team's design of routing between them.")
d.add_heading("3.3 The full system: safe by design, with few written answers so far", 2)
P(f"The Agents team ran our 197-question kit on its baseline and its frozen final candidate (12/7). The candidate's safety behaviour is its clearest achievement. In full mode it declined all {und['n']} unanswerable questions, against {und_r['k']} in retrieval-only mode, so the answer validator is doing real work. "
  f"When the model wrote an answer and the validator accepted it, {llm['correct_on_what_was_asked']} of {llm['answered']} were correct. Retrieval inside the agent also works: the gold filing was among the returned evidence for {kn(fil)} answerable questions and the needed evidence for {kn(ev)}. "
  f"All {g.cand_w['n']} preset demonstration questions reached their intended graph tool, up from {g.base_w['reached_the_use_case']} in the baseline.")
F("fig4_agent_outcomes.png", "Figure 4. What the frozen candidate did with each answerable gold question in full mode.", 6.4)
P(f"Figure 4 shows the cost of that caution. Of {g.fa['n']} answerable questions the agent wrote an answer for {out['answered']}; {gr['correct_on_what_was_asked']} were correct, {partial} was partly right and {len(gr['wrong'])} were wrong. For {out['evidence_only']} it showed evidence without a written answer, it declined {out['declined']}, and {out['error']} returned an error. "
  f"Two findings follow. First, the API reported SUCCESS for {g.ok_status} of {g.n_q} gold questions, so a status code overstates what a user receives; only scoring the answer shows the real picture. "
  f"Second, all {len(gr['wrong'])} wrong answers came from one fixed-sentence calculator that returned a quarterly growth rate (18.3%) for questions about other periods; our grader labelled each one wrong period. "
  f"The Agents team responded with a safety gate on December 8 that withholds that calculation, and reports that it passed 8 of 8 live checks and 272 of 272 offline tests. We have not re-scored that build, and the team's own notes say the gate does not by itself establish higher accuracy. "
  f"Finally, routing depends on exact wording: when we reworded the preset questions, {rew['reached_the_use_case']} of {rew['n']} reached the graph tools. The Agents team had identified this limit and has named routing generalisation its main priority.")
d.add_heading("3.4 How the findings advanced the project", 2)
P("The purpose of evaluation is to change the system. Table 4 lists changes other teams made after our reports, with the re-score where one exists. We report sequence, not proof of cause: the teams did the engineering.")
T("Table 4. Findings, the owning team's response, and the re-score.", [
    ("Our finding", "Owning team's response", "Re-score"),
    ("GraphRAG ranks the right figure first on 26 of 93 questions (round 1, 11/11)", "Ranking changes within two days (PRs #72, #76)", "60 of 93 at rank 1, no question lost (11/14)"),
    ("RAG narrative answers miss required points", "RAG final_v2 reader", f"{g.nar_dev[0]} → {g.nar_dev[1]} complete answers on the development set"),
    ("Six RAG misses need several filings at once", "Multi-filing search (contract v1.2)", "Included in the final versions scored in 3.1"),
    ("Preset demo questions reach their tool 4 of 6 times", "Agents' final candidate", f"{g.cand_w['reached_the_use_case']} of {g.cand_w['n']}"),
    ("One calculator causes all 5 wrong answers", "Calculator safety gate (12/8)", "Not yet re-scored"),
    ("Our own errors: 4 bad anchors, a precision rule stricter than the filing, 2 mislabelled questions", "Raised by RAG and GraphRAG; we fixed them in Gold Set v2.1 and v2.2", "RAG moved from 87 to 89 of 94 under the fairer rules"),
], [2.5, 2.1, 1.9])

# ---------------- 4 ----------------
d.add_heading("4. Discussion and Limitations", 1)
d.add_heading("4.1 What worked well, and why", 2)
B("Because answers come from XBRL and are read twice, disputes with other teams were about the question or the rule, never about the answer. This kept every exchange short.", "Computed answers.")
B("Checking each grader against planted errors, human labels and another team's grader caught our own bugs before they reached a scorecard.", "Testing the tester.")
B("Scoring each stage separately showed that retrieval was healthy while written answers were not. One end-to-end number would have hidden that.", "Stage-by-stage scoring with cause labels.")
B("They let us say that RAG's accuracy is real and not tuned, which no amount of work on the visible gold set could have shown.", "Sealed and generated sets.")
B("Run kits turned our lack of access into a process the teams could repeat on every new build.", "One-command kits.")
d.add_heading("4.2 Challenges", 2)
P("For the first five weeks there was no system to test, and the project's dataset arrived more than four weeks into the semester. We used the time to build reference systems (a perfect system, a refuse-everything system and a simple no-LLM reader) so that the metrics and harness were proven before real output arrived, "
  "but the early benchmark had to be rebuilt twice when the company list changed. We had no API budget for an LLM judge until late, so narrative answers went ungraded through round 1; hand labels came first and RAG ran the judge with its own key. "
  "The corpus also moved under the benchmark: the gold set was written for 21 filings and the final system searches 233. Within our own team, dividing work evenly among eight people was hard while there was no system to test; giving each member one metric to own, and later one liaison role, is what made the weekly rounds possible.")
P("If we ran the project again, the first thing we would change is coordination: hold a weekly meeting of team leads. Coordination ran through direct messages between leads. The corpus change, the late dataset and the missing answer field were all dependency problems that a 15-minute weekly sync would have caught sooner.")
P("We also made errors of our own, and report them because they bear on how far the scores can be trusted: four evidence anchors that did not exist in the filing text, a precision rule stricter than the filing prints, two mislabelled questions, number matching that was too loose for per-share values, "
  "one early finding about GraphRAG that we withdrew when the team showed it was wrong, and one stale gold label that we excluded from the agent scores. Each fix has a test and a change-log entry.")
d.add_heading("4.3 Limitations", 2)
B("Each final system ran once on each sealed set. We report 95% intervals, but we did not measure run-to-run variation.", "Single runs.")
B(f"The sealed holdout has {g.h_num['n']} numeric questions; the judge check rests on {jg['points']} points; the agent wrote only {out['answered']} answers.", "Small samples.")
B(f"The gold set covers 21 of the 233 filings in the final corpus, and {msft} of the {g.n_ans} answerable questions are about Microsoft alone.", "Coverage.")
B("GraphRAG's graph search was scored in round 1 only and was not re-run; the interface was not scored by us; end-to-end latency and cost were measured for RAG only.", "Not measured.")
B("Results for the agent come from files the Agents team produced by running our kit; we verified their internal consistency but could not run the system ourselves.", "Dependence on other teams' runs.")
d.add_heading("4.4 Demonstrated versus untested", 2)
T("Table 5. What the evidence supports, and what remains open.", [
    ("Demonstrated by our runs", "Incomplete or untested"),
    ("RAG answers unseen numeric questions accurately and declines unanswerable ones", "RAG on companies and wording far from the gold set (76% and 79%)"),
    ("RAG accuracy holds when the index grows from 20 to 645 filings", "Any system on the full 233-filing project corpus with a matching gold set"),
    ("RAG and GraphRAG structured search find different questions", "GraphRAG's graph search after round 1; multi-hop relationship questions at scale"),
    ("The agent declines unanswerable questions and its validated model answers are mostly right", "The calculator gate (12/8); routing of reworded questions; the peer-risk use case, which errored in all three runs for a cause not yet confirmed"),
    ("Our graders agree with human raters and with an independent grader", "Run-to-run consistency; latency and cost of the full agent"),
], [3.25, 3.25])
P("For the broader project, the findings say where the remaining risk sits. Evidence retrieval and refusal behaviour are ready to demonstrate. The step from retrieved evidence to a verified written answer is where most questions currently stop.")

# ---------------- 5 ----------------
d.add_heading("5. Recommendations and Future Work", 1)
P("Table 6 lists our recommendations in priority order. Each is tied to a finding in Section 3. The checks in the last column are our proposals, not targets the teams have agreed.")
T("Table 6. Recommendations.", [
    ("#", "Recommendation", "Owner", "Evidence", "Proposed check"),
    ("1", "Re-score the calculator safety gate with the 197-question kit", "Evaluation, Agents", f"All {len(gr['wrong'])} wrong answers came from this calculator", "Zero wrong-period answers; no loss of correct answers"),
    ("2", "Widen routing so that reworded questions reach the graph tools; use our 30 rewordings as the acceptance test", "Agents", f"{rew['reached_the_use_case']} of {rew['n']} rewordings routed", "At least 24 of 30 routed, with presets still 6 of 6"),
    ("3", "Raise the share of questions that end in a verified written answer", "Agents", f"{out['evidence_only']} of {g.fa['n']} stop at evidence", "More answers written with validated accuracy kept near 8 of 9"),
    ("4", "Rebuild the gold set on all 233 filings and balance it across companies", "Evaluation, Data", f"Gold covers 21 filings; Microsoft alone is {msft} of {g.n_ans}", "New set with a published hash and change log"),
    ("5", "Route by question type: lookups to GraphRAG first, calculations and narrative to RAG", "Agents, RAG, GraphRAG", f"{ov['only_rag']} questions only RAG finds, {ov['only_graphrag']} only GraphRAG", "Combined coverage near 115 of 136 in the agent"),
    ("6", "RAG: reduce refusals of answerable questions, fix the sign convention for cash payments, and match misspelled company names", "RAG", f"{xbg['labels']['false_refusal']} refusals and {xbg['labels']['wrong_sign']} sign errors of {miss_b} misses; {g.d_none['k']} → {d_gold['k']} with the right filing", "Re-run of the XBRL and messy-wording sets"),
    ("7", "Run each system three times and log latency and token cost per question", "All teams", "Single runs; cost known for RAG only", "Variation and cost reported beside every score"),
    ("8", "Keep a shared corpus manifest with a hash, and hold a short weekly meeting of team leads", "Project Management, all leads", "Corpus changed from 21 to 233 filings during the build", "Every result names the corpus hash it was run on"),
], [0.25, 2.35, 0.95, 1.6, 1.35], size=9)
P("For our own workstream, future work also includes re-running GraphRAG's graph search on the relationship questions, extending the judge check beyond 126 points, and moving the run kits into each team's continuous integration so that every new build is scored automatically.")

# ---------------- 6 ----------------
d.add_heading("6. Conclusion and Overall Contribution", 1)
P(f"The Evaluation & Testing team gave the project a way to know whether its assistant is right. We built a benchmark of {g.n_q} gold questions whose numeric answers come from the SEC's own data, added {g.n_extra} questions in sealed and generated sets so that scores could not be tuned, "
  f"validated every grader before using it, and scored {g.n_scored:,} responses from RAG, GraphRAG and the full agent under the same rules.")
P(f"The key findings are these. RAG answers unseen numeric questions accurately ({kn(g.h_num)}), declines every unanswerable question, and keeps its accuracy on a corpus thirty times larger. RAG and GraphRAG find different questions, so the system is stronger with both ({k10[EI]['k']} of {k10[EI]['n']}) than with either. "
  f"The full agent is safe by design: it declines what it should and its validated answers are mostly right, but so far it writes an answer for few questions ({out['answered']} of {g.fa['n']}). Along the way our reports led to ranking, reader, routing and calculator changes in three other teams' systems.")
P("The most important takeaway for the client is practical. An analyst can trust the evidence the assistant shows today, and can trust it to say when a filing does not contain an answer. Written answers should still be reviewed by a person until the answer-writing step is scored again on the full corpus. "
  "The benchmark, graders and run kits are in the repository so that the next team can make that measurement on the day a new build is ready.")

# ---------------- references and appendices ----------------
d.add_page_break()
d.add_heading("References", 1)
for ref in [
    "[1] Chen, Z., Chen, W., Smiley, C., Shah, S., Borova, I., Langdon, D., Moussa, R., Beane, M., Huang, T.-H., Routledge, B., and Wang, W. Y. (2021). FinQA: A Dataset of Numerical Reasoning over Financial Data. Proceedings of EMNLP 2021, 3697–3711.",
    "[2] Zhu, F., Lei, W., Huang, Y., Wang, C., Zhang, S., Lv, J., Feng, F., and Chua, T.-S. (2021). TAT-QA: A Question Answering Benchmark on a Hybrid of Tabular and Textual Content in Finance. Proceedings of ACL-IJCNLP 2021, 3277–3287.",
    "[3] Islam, P., Kannappan, A., Kiela, D., Qian, R., Scherrer, N., and Vidgen, B. (2023). FinanceBench: A New Benchmark for Financial Question Answering. arXiv:2311.11944.",
    "[4] Es, S., James, J., Espinosa-Anke, L., and Schockaert, S. (2024). RAGAs: Automated Evaluation of Retrieval Augmented Generation. Proceedings of EACL 2024: System Demonstrations, 150–158.",
    "[5] Gao, T., Yen, H., Yu, J., and Chen, D. (2023). Enabling Large Language Models to Generate Text with Citations. Proceedings of EMNLP 2023, 6465–6488.",
    "[6] Wilson, E. B. (1927). Probable inference, the law of succession, and statistical inference. Journal of the American Statistical Association, 22(158), 209–212.",
    "[7] U.S. Securities and Exchange Commission. EDGAR application programming interfaces (XBRL company facts and frames). https://www.sec.gov/search-filings/edgar-application-programming-interfaces",
    "[8] Cohen, J. (1960). A coefficient of agreement for nominal scales. Educational and Psychological Measurement, 20(1), 37–46.",
    "[9] Evaluation & Testing team (2026). kpmg-eval repository: benchmarks, graders, run kits and result files. https://github.com/thomassong0604-oss/kpmg-eval",
    "[10] Evaluation & Testing team (2026). Midpoint Memo (October 26); Weekly Check-Ins 1–4 (October 17 to November 15); Benchmark & Experimental Protocol (November 16); members' individual exploratory analyses and final reflections. Course submissions.",
    "[11] Agents team (2026). KPMG_Practicum repository, README section “Calculator safety gate”. https://github.com/violetttttt1/KPMG_Practicum",
    "[12] RAG team (2026). KPMG_RAG repository. GraphRAG team (2026). KPMG-GraphRAG repository. Project repositories.",
]:
    P(ref, size=10, after=3)

d.add_heading("Appendix A. Team roles", 1)
T("", [("Member", "Role", "Main contributions"),
       ("Chuan-Yeu (Thomas) Song, co-lead", "Gold set; Data and KPMG liaison; presenter", "Built and versioned the gold set and the sealed and generated test sets; repository and build scripts; scored the Agents' final candidate; presented to KPMG"),
       ("Binyu Wang, co-lead", "Reasoning steps; Agents liaison; slides and scripts", "Proposed reasoning-step accuracy, which checks the inputs and arithmetic of a calculation separately; agreed the structured answer format and trace logs with the Agents team; wrote and revised most decks and scripts"),
       ("Shenyi Feng", "Numeric accuracy", "Numeric grading criteria and error classes; led the round 1 and round 2 evaluations, including the first answer-level result (89 of 94)"),
       ("Fei Huang", "Citation support", "Reviewed evidence anchors (33 over-broad and 2 non-matching in RAG's draft); citation and faithfulness checks; hand labels for narrative answers"),
       ("Shuhan Bian", "Retrieval metrics; RAG liaison", "Recall and rank metrics; reviewed RAG's interface and proposed trace IDs and versioned passages; paired analysis of the messy-wording rerun"),
       ("Yupin Wang", "Refusal and abstention", "Balanced refusal accuracy; unanswerable questions in the gold set; cause analysis of the 16 declined questions; abstention cases for the Agents test plan"),
       ("Ruofei Duan", "GraphRAG metrics; GraphRAG liaison", "GraphRAG criteria, hop counts and relationship questions; round 1 on both GraphRAG arms; rank-versus-coverage analysis of the ranking update"),
       ("Bo Yuan", "Latency, cost and consistency", "Latency and cost per question; judge agreement statistics (agreement, Cohen's κ, McNemar's test); trace-log format with the Agents team")], [1.6, 1.6, 3.3], size=9)
d.add_heading("Appendix B. Where each result comes from", 1)
T("", [("Result", "File in the repository"), ("Sealed holdout A and B", "Week 10/results/holdout_A_final_v1.json, holdout_B_final_v2.json"), ("XBRL sets and scale test", "Week 10/results/xbrl_B_final_v1.json, xbrl_C2_final_v1.json, xbrl_A_vs_B.json"),
       ("Messy wording and abstention", "Week 10/results/suites_DE_1117.json"), ("Judge against hand labels", "Week 10/results/judge_vs_hand_labels.json"), ("RAG and GraphRAG comparison", "Week 10/results/rag_vs_graphrag_rerun.json"),
       ("Full agent, three runs", "Week 11/results/agents_runs_1207.json and per-question CSV; graded answers in Week 11/data"), ("Weeks 3–8 figures", "Midpoint Memo and Check-Ins 1–4; Week 4 to Week 8 result folders"),
       ("This report and its figures", "Final Report/build_final_report.py")], [2.2, 4.3])
d.add_heading("Appendix C. Cause labels assigned by the numeric grader", 1)
P(", ".join(l for l in g.LABELS if l != "correct") + ". A miss receives exactly one label; “correct” is the twelfth outcome.", size=10)

d.add_heading("Appendix D. Repository and grader output", 1)
F("appendix_repo_folders.png", "Figure D1. The kpmg-eval repository: one folder per week of work.", 5.6)
F("appendix_grader_run.png", "Figure D2. Output of the grader tour script on the 645-filing XBRL run: every miss carries a cause label (rendered from Final Presentation/demo_grader_tour.py).", 5.6)
d.save(HERE / "KPMG_Eval_Final_Team_Report.docx")
import re  # noqa: E402
body = []
for p in d.paragraphs:
    if p.text.strip() == "References":
        break
    body.append(p.text)
print("main-text words (excluding tables):", len(re.findall(r"\w+", " ".join(body))))
