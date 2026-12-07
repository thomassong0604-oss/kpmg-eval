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
