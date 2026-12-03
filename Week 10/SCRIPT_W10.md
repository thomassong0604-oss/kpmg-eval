# Script for the 12/03 deck (6 slides, about 5 minutes)

Written to be spoken: short sentences, one number at a time. The same text is in each slide's speaker notes.

## Slide 1: Executive summary

This week we finished every test we planned. All the questions were sealed before the runs, and each system ran once. So nothing here was tuned.

Three results matter most. First, on number questions RAG had never seen, it got 28 of 30 right. That is the same level as on our development set. Second, on unseen narrative questions, RAG's second version gave a complete answer on 17 of 18, and human raters confirmed that. Third, when RAG searched 645 filings instead of 20, accuracy did not drop: 130 right out of 150 before, 131 after.

The weaker result is new companies. On 100 companies the system was never developed on, it got 76 right. Our repository was frozen on November 30.

## Slide 2: Questions nobody tuned on

These are the two sealed batches. We published a hash of each file first, RAG checked the hash, ran once, and sent the answers back for us to score.

Batch A tested the first frozen version: 28 of 30 number questions right, and all 5 unanswerable questions declined. Batch B tested the second version, mostly on narrative: 17 of 18 answers had every required point.

Narrative scores come from a judge, so we checked it. Two RAG raters labelled every answer without seeing our scores. Their consensus matches our judge on all 75 points. One limit: the raters are from the RAG team, and the samples are small.

## Slide 3: Template questions from XBRL

These questions were drawn at random from the companies' reported figures, with a seed only we knew.

Set A is 150 questions on the original 20 filings: 130 right. Set B is the same 150 questions on 645 filings: 131 right. So a much larger index costs nothing.

Two things do cost accuracy. When the system has to find the right filing itself, it loses about 11 points on the core companies, mostly by declining. And on 100 new companies it gets 76 right.

The wrong answers are reassuring. Every wrong value was the same case: the answer gave the consolidated figure where our reference was the figure attributable to the company, and our question did not say which. The system never gave a number that is not in the filing.

## Slide 4: Messy wording and unanswerable questions

Here we rewrote the questions with typos and casual wording. With no help finding the filing, RAG got 208 of 264 right. With perfect filters it got 231. So wording alone costs some answers, and finding the filing costs more.

The important part is how it fails. We paired each messy question with its clean version. A messy question was never right where the clean one was wrong, and most lost answers were declines, not wrong numbers. On the unanswerable set, it declined all 51. For KPMG that is the safe way to fail.

## Slide 5: RAG and GraphRAG, re-run on December 2

GraphRAG fixed its ranking this week and asked us to re-run. This slide compares retrieval only: is the needed evidence in the top results. It does not compare answers.

The fix works. The right fact is now ranked first on 66 number questions, up from 60. At rank one, GraphRAG's structured search is now ahead of RAG, 50 against 36. From the top five onward, RAG is ahead, and in the top ten it finds 73 against 66.

They miss different questions, so using both reaches more than either alone. We could not re-run GraphRAG's graph search or its 313-filing build, because we cannot reach its database.

## Slide 6: Limits and open items

We want to say clearly what these results do not show. Agents was never evaluated end to end. GraphRAG was scored on retrieval only. The interface test ran only on a mock page. All human labels come from RAG's raters, not ours. And cost and latency are RAG's own logs.

All of this is written in our README as open items for whoever continues the work. Thank you.

---

# Likely questions and short answers

**How do we know the holdout was not seen in advance?**
We published a hash of each file before sending it. RAG checked the hash, ran once, and reported the code version. Their systems were frozen on November 17, before the batches were delivered.

**Why is the holdout 28 of 30 but set A only 130 of 150? Same system.**
Different questions. The holdout was written by hand. Set A draws line items evenly from XBRL, so it includes more cash-flow lines, where the sign errors are. Ignoring the sign on those lines, set A is 136 of 150.

**What are "gold filters" and "pre-check"?**
Gold filters means we tell the system which filing to search. Pre-check means the system works that out itself from the question, with rules. The second is the realistic case.

**Why does accuracy drop on new companies?**
We see more declines and more of the ambiguous "net income" cases. The two sets also differ in mix: the new-company set is 90 percent quarterly filings, one question per company. So we call it an indication, about 11 points.

**How serious are the sign errors?**
The amount is right and the sign is wrong, for example capital expenditures given as a negative number. It is 9 answers on set A. It matters if another program reads the value, less if a person reads the sentence. It looks fixable in the answer step.

**Can we trust a judge that is itself an AI?**
We checked it against human labels from RAG's raters. It agreed on 97 of 100 points on the development set and 75 of 75 on the holdout. Where it was wrong, it was too generous, never too strict. So narrative scores could be slightly high, not low.

**So is RAG better than GraphRAG?**
We cannot say that. We compared retrieval only. RAG finds more overall and is the only one that handles narrative. GraphRAG's structured search is better at putting the exact number first. They are complementary.

**Why was Agents not evaluated?**
We never received a run from the Agents API. We evaluated the routing rules and one Agents component inside RAG's experiment. It is listed as open.

**Is 30 questions enough?**
Not for a precise number. The interval on 28 of 30 runs from about 79 to 98 percent. That is why we also ran the sets of 150 and 100 questions.

**What did it cost and how fast is it?**
From RAG's logs: under one cent per question, and about 3 seconds per question at the median. We did not measure it independently.

**What would you do with one more month?**
Three things: run Agents end to end, test the fix where the pre-check falls back to a later filing for prior-period questions, and get human labels from people outside the team that built the system.

**Did anything go wrong in the process?**
Two seed files reached RAG by mistake. RAG told us at once, we redrew one set, and it is recorded in the manifests. It did not affect any score, because RAG already held those questions for the run.
