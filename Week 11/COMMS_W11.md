# Week 11 drafts (nothing here is sent by Claude)

## Slack reply to the Agents team, final candidate and eval run, 12/07 (draft)

Hi Yixuan, thank you, this is a really careful handoff. The package made it easy to see what was tested and what was not, and your own scoring is strict in the right places.

What we checked today on both builds:
- Offline tests re-run on our side with the pinned RAG and GraphRAG code: 230/230 on ebcfa34 and 261/261 on 2f0b72f.
- Your records, recounted from the raw lines: 8 of 8 presets as intended in retrieval mode, Cloud growth 1 of 3 with a validated answer, free text 4/12 and 1/12. Our recount agrees with yours. All 8 figures in the Cloud growth answer are in the retrieved evidence, and the segment revenue matches our gold answer.

One thing that could not be checked from here: we have no index, store, graph or key, so we cannot start the server ourselves. Could you run our question file on your machine? The kit is attached (one standard-library script, 197 questions, a short README). Three runs please: baseline retrieval, candidate retrieval, candidate Full mode. Each is about 5 to 30 minutes, and Full mode should cost about USD 0.20 at the per-request cost in your logs. Please send the three .jsonl files to me directly, not GitHub. If today is possible, the numbers go on slide 9; if not, the slide shows your own results with ours marked as pending.

Two small things we noticed, in case they help before the demo:
1. The six use-case questions are matched on the exact sentence. We tried 30 natural rewordings (for example "Compare the primary risk themes of Microsoft and Apple in FY2025") and none reached the use case; they go to ordinary search. For typed follow-ups in the live demo it may be safest to keep the preset wording, or to tell the audience which phrasing the graph questions expect.
2. The handoff file says /query takes "question"; the API takes "query". Our script uses "query".

One question: the handoff lists GraphRAG 0588b85 for the published fallback and 2393729 for the candidate. Which one should the baseline server run for our evaluation?

Thanks again, and good luck with the rehearsal.


## Slack reply to the Agents team, gold scoring and the Evaluation slide, 12/08 (draft)

Hi Yixuan, thank you, and no need to apologise. This is the most complete handoff we have had from any team: the kit was run unchanged, all 51 checksums verify, and every count in your summary and failure analysis reproduces from the raw lines on our side (158 / 157 / 116, the 17 / 80 / 19 / 61 / 20 split, the failure table, the 61 no-evidence breakdown, 23 and 5 tool differences).

Gold scoring is done. On the 143 answerable gold questions, candidate 2f0b72f:
- Needed evidence returned: 85 of 136 checkable (63%). Numbers 69 of 94, text 16 of 42. The right filing is among the excerpts for 106 of 143.
- Full mode: 15 written answers. 9 correct, 1 half right, 5 wrong. 78 evidence only, 40 declined, 10 errors.
- Questions with no answer in the filings: Full mode declined 11 of 11 (retrieval mode 5 of 11).
- Baseline and candidate are identical on every gold question.

Two things stand out, one good and one to fix:
1. The validator works. Of the 9 model-written answers that passed it on answerable questions, 8 are correct, 1 is half right and none is wrong.
2. All 5 wrong answers come from the revenue calculator (agent/calculator.py). It returns "MSFT revenue grew 18.3% year over year, from 70,066 to 82,886" for six different Microsoft questions. It is right for GSv0-MSFT-013 and wrong for GSv0-MSFT-024, GSv0-MSFT-025, EV1-030, EV1-043 and EV1-044 (for example the Azure growth question, where the answer is 40%). These come back with status SUCCESS in all three runs, including the fallback. If a typed follow-up in the demo mentions Microsoft growth, it could show this sentence, so it may be worth switching the calculator off for the demo or limiting it to the exact question it was built for.

On the slide: every number on it is correct. Our suggestion is to change what it shows, because the status rate is easy to misread:
- The 197 mix 143 answerable, 12 unanswerable and 42 stress questions, so a higher SUCCESS bar is not better. Full mode's lower rate partly comes from declining unanswerable questions, which is the right behaviour.
- Baseline and candidate differ only in the presets, so the two retrieval bars show the same system.
- "Other SUCCESS 19" holds the 5 wrong answers.
- "Retrieval works" is 63% overall and 38% on text questions, so "finds the needed evidence for about 6 in 10 questions" is safer.
A proposed version of the slide with the gold numbers is in our repo: Week 11/README.md, section 4c (branch post-freeze-rerun-1202). Happy to put it into the deck together.

Two notes on our side:
- One of our gold labels is out of date for your corpus. EV1-065 asks for the quarter ended September 30, 2026; we marked it unanswerable, but your corpus has that 10-Q and the answer you gave (USD 92,279 million) is in the cited evidence. We left it out of the scores.
- Our gold set was written for 20 filings and you search 233, so text-evidence rates may be a little understated.

Also confirmed live: 0 of 30 reworded demo questions reach a graph use case, and the exact peer-risk preset errored in all three runs, which matches your demo gate.

Per-question results are attached (labels and ids only, no filing text). Thank you again for the careful work.
