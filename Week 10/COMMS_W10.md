# Week 10 messages (drafts; nothing here is sent automatically)

## Slack reply to RAG (Xiangxinrui), holdout A and the six arms, 11/23 (draft)

Hi Xiangxinrui, thank you, this is exactly what we needed: one run, the hash checked before opening, the persistence check, and a clean log. Both are scored. Details are in Week 10/README.md in kpmg-eval.

1. Holdout A, final_v1 (official)
   - Numeric: 28/30 = 0.933 (95% interval 0.787 to 0.982). Your development score was 0.935, so there is no drop on unseen questions. Normal wording 17/18, stress 11/12.
   - Unanswerable declined: 5/5.
   - Narrative: 3/5 with every required point, 15/17 points stated.
   - Citations: all 49 cited chunks exist, every answer cites a gold filing, every lookup figure is in a cited chunk.
   - Cost and time, from your log: $0.273 in total, median 3.0 s per question, p95 6.5 s.
   - Our grader and yours agree on all 35 questions both score.
   - The two misses: HA-009 gives the right amount with a negative sign for a question about expenditures. HA-029 declines the derived fourth-quarter figure although both inputs were retrieved.
   - One narrative question (HA-034) is recorded as disputed: your answer gives a reason that may be better than our gold answer, and the point it misses is a date the question does not ask for. The official score stays the strict one, since we do not change gold answers after seeing answers. Without that point it would be 4/5.

2. Six arms on messy wording (official, exploratory)
   - Numeric: 0.777 / 0.822 / 0.818 / 0.822 / 0.822 / 0.875 of 264. Same ranking and the same paired tests as yours.
   - Each arm is 2 higher than in your table. Both are rewrites of EV1-043, where the answer states the figure in the text and leaves the value field empty. Our grader reads the text; yours labels it no_value.
   - We agree with leaving out the NetApp 10-Q rewrites.
   - Your conclusion holds: the rule pre-check matches both LLM extractors on numbers (p = 1.0) and all three stay about 5 points under gold filters.
   - Two things the numeric table does not show. Agents' extractor answers more narrative rewrites than the pre-check (64/72 against 57/72, p = 0.039) and matches gold filters on categorical and false-premise questions. But in every arm except gold filters, 20 to 22 narrative answers cite only a filing other than the one asked about (0 with gold filters). So the narrative gain needs judging before anyone relies on it.

3. What we need from you
   a. Which three unanswerable rewrites you left out: we count 29, your table says 26.
   b. Your per-question file for final_v1 on the clean development questions, so we can pair each rewrite with its clean question.
   c. The hand-label file from 11/17 (20 questions, 126 points). We still have not received it.
   d. If you have budget, the narrative judge on the pre-check and Agents arms. That settles point 2.

4. Batch B comes by DM on 11/24 as planned, for final_v2 at 789bf81. We revised it on 11/23 before sending, so the hash changed: it now starts f6326a34 (Week 9/results/holdout_B_manifest.json).

## DM to RAG (Xiangxinrui) with holdout batch B, 11/24 (draft)

Hi Xiangxinrui, here is holdout batch B for final_v2 at 789bf81 (file attached: holdout_B.jsonl, 30 questions).

SHA-256: f6326a3486460526e1088f515bfd7b8eadf448109cacf8ca955bd98b3bea2c54

Please note the hash is new. We revised the file on 11/23, before anyone outside Eval saw it, and published the new hash in Week 9/results/holdout_B_manifest.json first (the old one started f6d3782d). Reason: batch A showed one required point that the question did not ask for (HA-034), so we checked batch B against one rule, every required point must be something the question asks for. Four questions were reworded to ask for a point they already required and one unasked point was removed. No answer, count or category changed.

Same procedure as batch A, please:
1. Check the hash before opening.
2. One run, final_v2, pre-registered default filters, no changes after opening.
3. Send back answer_blocks.jsonl and per_question.csv (with tokens, cost, retrieval and reader time), plus the commit and index version.

Contents: narrative 18, numeric 6 (all stress), unanswerable 6; Microsoft 7; stress 18. We score within a day of receiving the answers.

## Slack reply to RAG (Xiangxinrui), batch B and the four follow-ups, 11/24 (draft)

Hi Xiangxinrui, thank you for all five messages. Batch B is scored and everything you sent is checked. Details are in Week 10/README.md, sections 3 to 6.

1. Holdout B, final_v2 (official)
- Narrative: 17/18 with every required point, 57/58 points. Your development result for this variant was 24/27, so the gain holds on unseen questions.
- Numeric: 5/6. Unanswerable declined: 6/6.
- Citations: all 33 cited chunks exist and every answer cites a gold filing.
- Cost and time match your log: $0.222, median 2.9 s per question.
- Our grader and yours agree on all 12 questions both score.
- The two misses: HB-016 gives one of its two figures and says the other is not in its excerpts. HB-024 declines the change between the annual and the quarterly balance sheet. With HA-029, the two-filing questions are 3 of 5 across both batches, and both misses are declines, not wrong numbers.
- HB-004 is our mistake: the question says revenue fell, but reported revenue rose slightly and the 2% fall is currency-neutral. Your answer corrected that and still gave every point, so it passes.
- HB-001: thank you for disclosing the preview. It is in the record, and without it the narrative score is 16/17. We will send future files zipped so Slack cannot preview them.

2. Human review of the 23 holdout narrative answers: yes, please go ahead by 11/27, same format as 11/17. The narrative scores above come from our judge, and your hand labels show it gives credit slightly too easily (point 3), so a human check matters here. Our scores per question are in this message and in the Week 10 README, so please have the two raters label from the answers and required points only, before reading either. We will also label the same 23 on our side so we can report agreement between raters.

3. Hand labels from 11/17: received, thank you.
- Your kappas reproduce: gpt-6-sol against your raters is 0.93 (final_v1) and 0.90 (final_v2), 124 of 126 points.
- Our judge against your raters: 97 of 100 points, kappa 0.83.
- Every disagreement, for both judges, is the judge giving credit where your raters did not. On EV1-045 your raters and gpt-6-sol are right and our judge was wrong.
- With your labels applied, our Week 9 counts become 25/38 for final_v1 and 32/38 for final_v2 (were 26 and 34). The gain from v1 to v2 stays.

4. Your follow-ups
a. 29 against 26: understood, the three graph-route rewrites. Both counts are 100%.
b. Clean against messy, paired: no rewrite is right where its clean question was wrong. Of the 252 pairs right when clean, 21 are lost with gold filters, 35 with the rule pre-check, 47 with no filters. With the pre-check, 30 of the 35 are declines, so it fails safely. Yes please to the re-run of final_v1 on the fixed index, so both sides of the pairing use one index.
d. Thank you for running the judge on both arms. Every total in your message reproduces from your table, and your answered and citation flags match ours on all 72 rewrites. We agree with your reading and with the recommended setup. One thing we would add to the citation limitation: in each arm, 4 of the 5 contradictions come from answers that cite only another filing (4 of 22, against 1 of 35 and 1 of 42). It is two questions, so a lead, not a result.

5. XBRL A and C: we are still missing the two inputs, so nothing is generated yet.
a. The saved pull of the metric rows (the --from-json input), by DM.
b. The commit of build_objective_set.py you want us to run.
c. A yes or no on the four rule changes we proposed (leave out anything a dev or holdout question uses; unfiltered run as primary for messy wording; pre-check filters as co-primary; precision from the printed digits).
Once we have these, manifests and hashes for A and C follow within a day.

## Slack reply to RAG (Xiangxinrui), XBRL sets A and C, 11/25 (draft)

Hi Xiangxinrui, thank you, all three inputs arrived and both sets are built. No need to apologise, this was fast.

1. What we did
- Metric rows: hash checked, 7c7bb541…8496, 19,474 rows.
- Built A and C with your scripts/build_objective_set.py at 6b7d53b, unchanged, with a 128-bit seed only we know, excluding the dev set and both holdout batches.
- Manifests and hashes are public: Week 10/results/xbrl_set_A_manifest.json and xbrl_set_C_manifest.json in kpmg-eval. We publish the seed after the last run, so anyone can rebuild both files.

2. Set A is ready: 150 questions, 15 per company. It comes by DM as set_A.zip.
- SHA-256 of set_A.zip: a7f6bc11260636a0188b89202dd6281be5ad12ca3433b5af7283276a13703b99
- SHA-256 of set_A.jsonl inside: 18794c0f4bb39da6977d39fe13d1171615c9b17937fcc64f5d9c284bc49020a5
- Same procedure as the holdout: check the hash before opening, one run per pre-registered configuration (gold filters and pre-check filters), then answer_blocks.jsonl and per_question.csv for each.

3. Checks we ran without anyone reading the questions
- Exclusion: 62 rows left out because a dev or holdout question uses them. Zero overlap, by concept and again by value.
- Precision floor equals the printed digits and the asked unit equals the table's scale: 150 of 150.
- All 20 gold filings are in the frozen index and every printed figure is present in its filing's chunks, so every Set A question is answerable from the index.
- Our grader, dry run: perfect answers pass 150 of 150; 1% off, rounded and sign-flipped answers fail.

4. Two scoring rules we are fixing now, before any answer exists. Please say if you object.
a. Trailing zeros: an answer equal to the gold value is correct even if it drops zeros printed after the decimal point ("7,043" for a cell printed "7,043.0"). This affects 4 questions in A and 1 in C.
b. Sign: strict is primary, with the XBRL sign (cash paid is positive, a loss is negative). We will also report a second score that ignores the sign on the cash-outflow questions only (capital expenditures and dividends, 22 in A), since those cells are printed in parentheses. This is the HA-009 pattern.

5. Set C is built and sealed: 100 questions, one per company, 94 of them from 10-Qs. Your scope note is fine with us. Once index_full is recorded, send us its id and filing count and C follows by DM the same way.

6. Thank you for the final_v1 re-run and for the human review by 11/27. We will pair the re-run as soon as it arrives.

## DM to RAG with Set A (draft)

Hi Xiangxinrui, Set A is attached as set_A.zip (150 questions).

SHA-256 of set_A.zip: a7f6bc11260636a0188b89202dd6281be5ad12ca3433b5af7283276a13703b99
SHA-256 of set_A.jsonl inside: 18794c0f4bb39da6977d39fe13d1171615c9b17937fcc64f5d9c284bc49020a5

Both are in Week 10/results/xbrl_set_A_manifest.json. Please check the hash before opening, then run once per pre-registered configuration on the frozen index and send back answer_blocks.jsonl and per_question.csv for each. Thank you!

## Slack reply to RAG (Xiangxinrui), Set B score and the new Set C, 11/26 (draft)

Hi Xiangxinrui, thank you for both runs, and especially for telling us straight away about the seed file and Set C. That was our mistake in the DM, and your disclosure is exactly how this should work.

1. Set C and the seed
- We have retired the first Set C (53664be8…) and drawn it again with a new seed. It was never run, so nothing is lost.
- New file: set_C2.zip, 100 questions. SHA-256 of the zip: 17ddd30ef763591f13c24783f449787b0f5d4a4f4a3a2bd2d702a7c3922f0308. SHA-256 of set_C2.jsonl inside: 756e26b739ae90c1664010ff0588f5e371c805682e03912d7671acc8a9726e76. Both are in Week 10/results/xbrl_set_C2_manifest.json. It comes by DM.
- Please delete set_C.zip and xbrl_seed.txt.
- Sets A and B are not affected: you already held those questions for the run, and the seed adds nothing to them. We have noted the disclosure in the Set A manifest.
- We checked 0ca6fb3 in your repository: index_full 37c4eb2f1628 was recorded on 11/24, before this new draw. Same procedure for C: check the hash before opening, one run per configuration on index_full, then the same return files.

2. Set B, final_v1 on index_full (official). All six files match your checksums, and our grader agrees with yours on all 300 answers.
- Gold filters: 131/150 = 0.873 (95% interval 0.811 to 0.917). Pre-check filters: 115/150 = 0.767 (0.693 to 0.827).
- Ignoring the sign on the 22 cash-outflow questions: 136/150 and 117/150.
- Paired: 24 right only with gold filters, 8 only with the pre-check, p = 0.007. Of the 24, 19 are declines.
- Wrong values are rare: 2 and 1 in 150. The other wrong answers are signs: 7 with gold filters (5 cash outflow, 2 cost of revenue).
- Misses concentrate: with gold filters Apple 8/15, McKesson 10/15, Medtronic 11/15, the other seven companies 102/105.
- With the pre-check, 35 answers cite only another filing, and 34 of them are right. Nearly all are prior-period questions, so this looks like the same figure printed in the earlier filing, which is a fair source for a number.

3. Set A: thank you, the score follows separately, together with the frozen-against-full comparison.

4. Thank you for confirming both scoring rules and for the human review labels tonight.

## DM to RAG with the new Set C (draft)

Hi Xiangxinrui, the new Set C is attached as set_C2.zip (100 questions). It replaces set_C.zip, which please delete along with xbrl_seed.txt.

SHA-256 of set_C2.zip: 17ddd30ef763591f13c24783f449787b0f5d4a4f4a3a2bd2d702a7c3922f0308
SHA-256 of set_C2.jsonl inside: 756e26b739ae90c1664010ff0588f5e371c805682e03912d7671acc8a9726e76

Both are in Week 10/results/xbrl_set_C2_manifest.json. Please check the hash before opening, then run once per pre-registered configuration on index_full 37c4eb2f1628 and send back the same files as for A and B. Thank you!

## Slack reply to RAG (Xiangxinrui), C2 go-ahead and the human review, 11/27 (draft)

Hi Xiangxinrui, thank you, and Happy Thanksgiving to you and the team!

1. Set C2: please go ahead and run it as it is.
- We agree with your reasoning. You hold the questions from that DM anyway, the system has been frozen since 11/17, and index_full was recorded on 11/24 before the draw, so the seed gives nothing the file did not.
- Thank you for disclosing it again, and sorry for the repeated slip on our side. It is recorded in the C2 manifest.
- One run per configuration on index_full 37c4eb2f1628, same return files as for B. We publish both seeds once C2 is back.

2. Human review of the 23 holdout answers: thank you to all four raters, this is careful work and the adjudication log is very clear.
- Your figures reproduce from the file: 71 of 75 points, kappa 0.58.
- Your consensus equals our judge on all 75 points, not only on the 23 answers: the same three points are missing (HA-032 #3, HA-034 #4, HB-016 #1).
- On the four points your raters split on, our judge gave credit each time, like the adjudication. We had flagged two of them as close calls ourselves (HA-033 #1 and HA-034 #1).
- So the holdout narrative scores stand with a human check: A 3/5 (15/17 points), B 17/18 (57/58).
- In the write-up we will state the limits the way your log does: the raters are RAG members, 71 of the 75 labels are two raters agreeing, and the 4 adjudications came after our per-question counts were public (one of them delegated to an assistant). We think saying so makes the result stronger.

3. Set A: the official score and the frozen-against-full comparison still follow from us.

## Slack reply to RAG (Xiangxinrui), Set C2 score, 11/27 (draft)

Hi Xiangxinrui, thank you, C2 is scored. All six files match your checksums, the question file matches the C2 manifest, and our grader agrees with yours on all 200 answers. Details are in Week 10/README.md, section 10.

1. Set C2, final_v1 on index_full (official)
- Gold filters: 76/100 = 0.760 (95% interval 0.668 to 0.833). Pre-check filters: 75/100 = 0.750 (0.657 to 0.825).
- Ignoring the sign on the 10 cash-outflow questions: 79 and 78.
- Declined: 14 and 15. Accuracy when it answers: 0.884 and 0.882.
- The pre-check costs one question here, against 10.6 points on Set B. That fits the index: the core companies have about 23 filings each to choose from, the other companies one or two.
- Against Set B with gold filters (0.873), C2 is about 11 points lower (Fisher exact p = 0.026). The two sets differ in mix, so we will report it as an indication.

2. One finding you will like, and one thing for us both to fix
- Every wrong value on B and C2 (7 in all) is the consolidated figure where the gold cell is the "attributable to the company" line. Your reader never gave a figure that is not in the filing.
- That is partly the question template: it says only "net income" or "total shareholders' equity". They stay wrong in the official score. For information, with the consolidated figure accepted B would be 133/150 and C2 81/100. For Sets D and E, or any later set, could the template say "attributable to the company" when the gold cell is that line?
- Two answers are rounded figures taken from prose ("$1.0 billion" where the statement prints 1,048).
- The sign pattern repeats: 3 of 10 cash-outflow questions.
- Weakest line item: cost of revenue, 2/8 here and 16/21 on B, mostly declines.

3. The data issue you recorded at 5fbc9a0: 3 questions in C2 are from those six companies, and all 3 are answered correctly, so it did not affect this run. Thank you for writing it down before opening the file.

4. Set A: the official score and the frozen-against-full comparison still follow from us.

## Slack reply to RAG (Xiangxinrui), template fix, 11/30 (draft)

Hi Xiangxinrui, thank you for fixing the template so quickly, and for keeping A, B and C2 rebuildable at 6b7d53b.

1. We checked PR #42 against the metric rows and your counts are exact: 427 of 2,141 net-income rows and 30 of 2,168 equity rows.

2. One gap, in case you want to close it. The rule fires on the word "attributable", which covers the 5 net-income cases. The 2 equity cases have headings that name the company without that word: "Total McKesson Corporation stockholders' deficit" and "Total Republic Services, Inc. stockholders' equity". By a rough pattern match about 200 equity rows from 48 companies look like that. A possible rule: when an equity heading names the company or says "common shareholders", ask for "total shareholders' equity attributable to <company>". Your call, and only for later sets.

3. Set A and the frozen-against-full comparison are still to come from us. Sorry for the wait.

## Slack reply to RAG (Xiangxinrui), PR #44, 11/30 (draft)

Hi Xiangxinrui, that was fast, thank you! We ran the new rule on the 11/16 metric rows and it does what you describe.

1. Your counts reproduce: 370 of 2,168 equity rows from 99 companies, and net income unchanged at 427. Both of our equity cases (McKesson and Republic Services) are now caught.
2. What the rule leaves as generic is right: the plain totals, plus rows with no heading, which have no linked cell and so cannot enter a set anyway.
3. Two small notes, no action needed from our side:
- The docstring of attributable_line() still says 340 rows and 89 companies.
- 10 rows from 4 companies have a heading that says "common" shareholders' equity (PepsiCo, UHS, EQT, Bloom Energy). They will be asked as equity "attributable to" the company, which is a slightly different line where preferred stock exists.

Inverting the rule to "anything that is not a generic total" is a better design than our name matching. Set A is next from us.

## Slack reply to RAG (Xiangxinrui), Set A and frozen against full, 11/30 (draft)

Hi Xiangxinrui, Set A is scored, and thank you for your patience: the delay was entirely on our side. All four files match your checksums and our grader agrees with yours on all 300 answers. Details are in Week 10/README.md, section 11.

1. Set A, final_v1 on the frozen index (official)
- Gold filters: 130/150 = 0.867 (95% interval 0.803 to 0.912). Pre-check filters: 113/150 = 0.753 (0.679 to 0.815).
- Ignoring the sign on the 22 cash-outflow questions: 136 and 115.
- Wrong values: 2 and 1, all the consolidated-against-attributable case you have now fixed in the template.

2. Frozen against full, same 150 questions
- Gold filters: 130 against 131. Only frozen right 3, only full right 4, p = 1.0. 143 of 150 questions get the same label.
- Pre-check filters: 113 against 115. Only frozen right 16, only full right 18, p = 0.86.
- So an index 28 times larger does not lower accuracy. That is a strong result for the full index.

3. One thing in the pre-check you may want to look at
- The totals match, but the failures differ. On the frozen index the pre-check declines 22 prior-period questions without retrieving, because the filing for that period is not among the 20. Those figures are printed as comparatives in the filing that is indexed: with gold filters 56 of 62 prior-period questions are right, with the pre-check 36 of 62.
- On the full index the earlier filings exist, so prior-period questions recover (45 of 62), but current-period ones drop (77 to 70 of 88).
- A possible fix to test on development data: when the pre-check finds no filing for a prior period, fall back to the later filing that prints it as a comparative. On the frozen index that is up to 21 questions.

4. Where the remaining misses are
- Sign: 9 answers on the frozen index with gold filters (capital expenditures 4, dividends 2, cost of revenue 2, current debt 1).
- Apple: 7/15 and 8/15 with gold filters (4 declines and 4 sign errors on the frozen index). Seven of the ten companies are at 14 or 15 of 15.

That completes A, B and C2 from our side. Thank you for running everything so carefully.

## Slack reply to RAG (Xiangxinrui), sets D and E, 11/30 (draft)

Hi Xiangxinrui, thank you, and recording the pre-check fallback as future work is the right call: there is no independent set left to test it on. Thank you also for adding A, B and C2 to the run log.

On D and E, the short answer is that the official scores for the 11/17 runs are still open, because we never received those answer files.

1. Set D (messy wording). What we scored officially on 11/24 are the six arms you sent on 11/23, which are the exploratory 11/22 runs on the fixed index. For the pre-registered 11/17 run we have no AnswerBlocks, so there is no official score for it yet.
- If you send the 11/17 file (no filters, your primary; and pre-check if you ran it), we score it within a day with the same scorer.
- If you would rather report D from the 11/22 arms, our numbers are final: no filters 205/264 = 0.777, pre-check 217/264 = 0.822. The report should then say they come from the exploratory re-run on the fixed index, not from the pre-registered run.

2. Set E (abstention). 51/51 is from your own grader. We have not received E's AnswerBlocks, so it is not an official score yet. The suite has 56 items: the 51 that must be declined, and 5 answerable twins that must be answered. Please send the file keyed by sid, and we will report declines, invented answers, false premises and the twins.

So for the report: A, B, C2 and both holdout batches are final. D and E from 11/17 are final as soon as we have the two files.

## Slack reply to RAG (Xiangxinrui), sets D and E scored, 11/30 (draft)

Hi Xiangxinrui, thank you, no problem at all. The zip matches your hash and all five runs are scored. Details are in Week 10/README.md, section 12. We agree with your framing: 11/17 as the pre-registered result with the persistence note, 11/22 as the exploratory re-run.

1. Set D, 11/17, 264 in-corpus number questions (official)
- No filters (primary): 208/264 = 0.788 (95% interval 0.735 to 0.833).
- Pre-check: 216/264 = 0.818 (0.767 to 0.860). Gold filters: 231/264 = 0.875 (0.830 to 0.910).
- All 29 unanswerable rewrites declined in every run.
- Our counts are 2 or 3 above your grader (206, 213, 229), for the same reason as before: answers that state the figure in the text with an empty value field.

2. How much the persistence issue mattered: very little. Against the 11/22 re-run on the fixed index, the gold-filter run is identical on all 264 questions, and the no-filter and pre-check runs each differ on 5 of 264, in both directions (205 and 217 on 11/22). The conclusions do not change.

3. Set E, 11/17 (official), identical for no filters and pre-check
- Declines what it must: 51/51 (26 future period, 16 outside the corpus, 9 not disclosed). Invented answers: 0.
- The 5 false-premise questions: all answered, and all 5 correct the premise with the right figures. That last part was read by our judge, not by a human.

So everything is final for your report: holdout A and B, sets A, B, C2, D and E. Thank you for a very clean process from start to finish.

## Slack reply to GraphRAG, de00cf48, the store, near misses and section_id, 12/03 (draft)

Hi GraphRAG team, thank you, and no apology needed. The commit message on the gate made this easy to check. Your four points in order. Details are in Week 10/README.md, section 14 (branch post-freeze-rerun-1202).

1. de00cf48 on Gold Set v2.2 (structured search, the 20-filing store, same rules as before)
- Retrieval is identical to 8ab5f573 on every question at every cutoff: evidence in the top 10 for 66/136, number questions 50 / 59 / 66 / 70 / 77 of 94 at 1 / 5 / 10 / 20 / 50. That is what we would expect, since the commit changes the gate and not the ranking.
- The gate is off by default in our workspace: the status line says "skipped: the census names no filers", because the census is read from the graph and we have no Neo4j. So we switched it on with corpus.corpus("structured") on the same store, as your 12/01 note suggests.
- With the filters we normally pass (they name the company): no change. 0 of 143 answerable questions declined. Of the 12 unanswerable, 2 return nothing as before and 10 return rows.
- With the question alone: 2 of 12 unanswerable declined (EV1-064 Tesla, EV1-061), and 10 of 143 answerable declined as out_of_scope.
- Two things explain almost all of it, and both look like small fixes:
  a. The name rule picks up the verb that opens the sentence: "Calculate Microsoft's ..." is read as a company called "Calculate Microsoft". That is 8 of the 10 (EV1-028, EV1-032, EV1-041, GSv0-MSFT-004, -013, -019, -023, -025). The other two name a segment and an acquired company in the possessive (GSv0-MSFT-026, EV1R-006).
  b. future_period compares with the latest period end in the whole census. On this store that is 2027-07-31, from one company's forward-dated facts, so "the quarter ending June 30, 2027" passes. Compared per company, EV1-063, EV1-065, EV2-046 and EV2-047 would be declined, and none of the 101 answerable questions that name a date.
- Limits: this uses the store's census (10 companies), so your 313-filing graph census may behave differently, and the graph search is not scored. The qids above should make it quick to check on your side.

2. The store: please put it in the practicum's shared Drive folder and send Thomas the link, with the file's SHA-256 and the commit that built it. Please not GitHub: our repo is public and Data asks that exports stay off it. On our side it stays in a git-ignored folder.

3. Ties and near misses
- You are right about tied_at_top, thank you for pushing on it. Our flag only says that two results share the top score. Your tie-breaks then decide the order, and they do it well: on the 71 number questions where a needed fact has the top score, it is ranked first on 66 and is in the top 10 on all 71. We will stop describing it as an unresolved order.
- Ranking still holds back the near misses, but through the score, not the tie order. 11 number questions have every needed fact in the top 50 but not the top 10. Rank of the last needed fact, its score, and the score at rank 10:
  GSv0-MSFT-013: rank 12, 1.00 against 1.00 (tie)
  GSv0-MSFT-025: rank 12, 1.00 against 1.00 (tie)
  EV1-037: rank 18, 1.00 against 1.05
  EV1-021: rank 19, 0.90 against 0.90 (tie; ranks 5 to 50 share that score)
  EV1-023: rank 22, 0.90 against 1.00
  EV1-020: rank 23, 1.05 against 1.10
  EV1-036: rank 25, 1.00 against 1.05
  EV1-043: rank 27, 0.33 against 0.90
  EV1-007: rank 29, 0.13 against 0.21
  GSv0-MSFT-015: rank 31, 0.28 against 1.00
  GSv0-MSFT-016: rank 36, 0.44 against 0.90
- So 3 of the 11 are decided by the order inside a tie and 8 by the score itself. Several are one step of 0.05 below the cutoff.
- Your seven from 12/01: EV1-023, EV1-007 and GSv0-MSFT-015 are in the list above. The other four are not complete within 50 by our rule, which needs every input of a calculation: EV1-026 and EV1-031 have one of their two figures (at ranks 1 and 9), EV1-041 none of four, EV1-012 none. That rule is probably why our lists differ.

4. section_id: retrieval scoring does not join on it. It uses the row's accession_number with the fact value (structured) or the answer text (graph), so the minted <accession>:ex-21 is fine as long as accession_number stays the plain accession, which it does in traversal.py. Your question did find a bug on our side, thank you: our citation check for answers read a bare <accession>:ex-21 as a RAG chunk id and would have counted it as not retrieved. Fixed today with a test. Both "section:<id>" and the bare id now count.

Per-question files are in Week 10/results: graphrag_rank_of_needed_facts_de00cf48.csv and graphrag_scope_gate_de00cf48.csv.
