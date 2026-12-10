---
title: Learning gateway test
description: Can a small model trained on an LLM's own answers take traffic off that LLM? A pre-registered test on fresh Hacker News stories against a zero-shot decision API and a TF-IDF classifier.
---

# Learning gateway test: fresh data, three rivals

*Run 9 December 2026. One question, one provider, one training run.*

The [learning gateway](/getting-started/learning-gateway) trains a small model on your LLM provider's answers and lets it answer the cases it is sure of. The obvious objection is that the trained model adds nothing: a zero-shot decision API could answer the easy cases with no training, and a free classifier could be trained on the same logged answers. If either matched the trained model, the gateway would only be plumbing.

This test asked exactly that, on stories posted in the two weeks before the test.

## Result

At a 99% agreement target, the model trained on the provider's answers could answer **38.5%** of new stories itself, against **29.6%** for a zero-shot decision API and **3.1%** for a TF-IDF classifier trained on the same answers. On the stories it answered, it matched the provider **98.7%** of the time. The pass bar, set before any model was scored, was met.

| Model | Matches provider (all stories) | Answered at the 99% target | Matches provider on those answered |
|---|---:|---:|---:|
| **z3-mini trained on the provider's answers** | **81.0%** | **38.5%** | **98.7%** |
| A zero-shot decision API | 78.6% | 29.6% | 99.3% |
| z3-mini, untrained | 70.2% | 25.3% | 97.2% |
| TF-IDF + logistic regression on the provider's answers | 55.1% | 3.1% | 87.1% |

Differences in the share answered, trained model minus each rival, on the 992 test stories (95% paired bootstrap, 2,000 draws, cutoffs fixed in advance):

- vs the zero-shot API: **+8.9 points** [+6.4, +11.4]
- vs TF-IDF: **+35.4 points** [+32.3, +38.4]
- vs untrained z3-mini: **+13.2 points** [+10.5, +15.8]

## Setup

- **Data.** 6,589 Hacker News stories with 3 or more points, posted 25 November to 8 December 2026 (UTC), from the public Algolia API. The 1,000 newest are the test set; 2,400 training and 600 calibration stories are drawn at random (seed 0) from the older ones. Every story was posted within two weeks before the test, so none of the models is likely to have seen it in pretraining.
- **Question.** "What is this Hacker News post mainly about?", with 12 topics (AI, programming, infrastructure, security, hardware, science, business, policy, society, media, crypto, other), each with a one-line description. Input: title, site and text.
- **Provider.** Claude Haiku 5.5, with the answer forced to one of the 12 topics. Its answer is the label for every model; no human labels were used. The goal is to copy the provider, not to be right about the story.
- **Models.**
  1. z3-mini trained on the provider's 2,395 training answers (a standard private Zils training run, accepted by Zils's own held-out check);
  2. z3-mini untrained, same question;
  3. a hosted zero-shot decision API, sent the same question and topic descriptions, with no training;
  4. TF-IDF (word 1–2 grams and character 3–5 grams) with logistic regression, trained on the same 2,395 answers.
- **Measure.** For each model, a confidence cutoff is fitted on the calibration stories: the lowest confidence at which the stories at or above it match the provider at least 99% of the time. The cutoff is then applied unchanged to the test stories. A model "answers" a story when its confidence is at or above the cutoff.
- **Pass bar, set in advance.** At the 99% target, the trained model's answered share must exceed both the zero-shot API's and TF-IDF's with the 95% interval above zero, and it must match the provider on at least 98% of the stories it answers.

### Changes made before the trained model was scored

- The planned provider was an OpenAI model; its key had expired, so Claude Haiku 5.5 was used instead.
- Claude gave no topic for 7 of 4,000 stories.
- 32 calibration and test stories repeated the text of an earlier split (reposts) and were dropped for every model, leaving 2,395 training, 574 calibration and 992 test stories.

## Checks

- **Second source.** Zils's training run reported its own held-out evaluation on the same 992 test stories: 80.95% for the trained model and 70.16% for untrained z3-mini, matching this test's 81.0% and 70.2%. The shares answered and the comparisons with the zero-shot API and TF-IDF come from this test's script alone.
- **The gateway's stricter bar.** The live gateway fits the 99% promise at a stricter 99.5% bar. Refitting every model that way (not set in advance): trained model 35.9% answered at 98.6% agreement, the zero-shot API 26.1%, TF-IDF 3.1%; trained minus zero-shot +9.8 points [+7.3, +12.3]. The live gateway also needs 1,000 compared answers before it answers; this calibration set had 574.

## Limits

- **One question, one provider, one training run.** Run-to-run noise was not measured. The share a model can answer depends heavily on the question: an earlier test on Banking77, a public 77-intent question, answered 85% of messages, but that data may have been seen in pretraining.
- **The 99% target held; looser targets did not.** At the 98% and 95% targets, no model kept its promise on the test stories (trained model 97.0% and 93.8%, the zero-shot API 96.8% and 92.7%). Cutoffs fitted on 574 stories did not carry over at those levels. The gateway's live checks, which stop answering when agreement falls, exist for this reason.
- **The cheap baseline was weak here.** With 2,395 answers spread over 12 topics, TF-IDF was rarely confident. In an earlier Zils test on a yes/no question, TF-IDF tied a trained model. A stronger cheap baseline, such as sentence embeddings with logistic regression, was not tried.
- **Copying is not correctness.** Every number is agreement with Claude Haiku, which is itself sometimes wrong.
- **Savings depend on the provider.** Each answered story is a call not sent to the provider. Haiku is an inexpensive model, so the saving per call here is small; it is larger for apps that classify with frontier models.

## Evidence and rerun

| File | What it holds |
|---|---|
| [Per-story answers](/downloads/experiments/learning-gateway-001/evidence/predictions.jsonl) | All 4,000 stories: Hacker News id, split, posting time, the provider's topic, whether it was dropped as a repost, and each model's topic and confidence on calibration and test stories |
| [Results](/downloads/experiments/learning-gateway-001/evidence/analysis.txt) | Output of `analyze.py`: every target and the paired bootstrap |
| [Stricter-bar check](/downloads/experiments/learning-gateway-001/evidence/sensitivity.txt) | Output of `sensitivity.py` (not set in advance) |

Scripts, in the order they ran: [fetch.py](/downloads/experiments/learning-gateway-001/scripts/fetch.py) (stories from the public Algolia API), [make_rows.py](/downloads/experiments/learning-gateway-001/scripts/make_rows.py) (splits), [teacher.py](/downloads/experiments/learning-gateway-001/scripts/teacher.py) (provider answers), [make_splits.py](/downloads/experiments/learning-gateway-001/scripts/make_splits.py) (training files and repost removal), [tfidf.py](/downloads/experiments/learning-gateway-001/scripts/tfidf.py), [zero_shot.py](/downloads/experiments/learning-gateway-001/scripts/zero_shot.py), [score_zils.py](/downloads/experiments/learning-gateway-001/scripts/score_zils.py), [analyze.py](/downloads/experiments/learning-gateway-001/scripts/analyze.py) and [sensitivity.py](/downloads/experiments/learning-gateway-001/scripts/sensitivity.py). Shared code is in [common.py](/downloads/experiments/learning-gateway-001/scripts/common.py), with tests in [test_common.py](/downloads/experiments/learning-gateway-001/scripts/test_common.py); packages are in [requirements.txt](/downloads/experiments/learning-gateway-001/scripts/requirements.txt).

To rerun the numbers on this page without any API key, put the scripts in a `scripts/` folder beside an `evidence/` folder holding `predictions.jsonl`, then run `python from_evidence.py && python analyze.py` from `scripts/` ([from_evidence.py](/downloads/experiments/learning-gateway-001/scripts/from_evidence.py)). The output matches `analysis.txt`. Story text is not included: fetch it by id from Hacker News. Text edited or deleted since 9 December 2026 will differ.

The zero-shot API is not named. `zero_shot.py` works with any endpoint that takes the same request shape; set `ZERO_SHOT_URL`, `ZERO_SHOT_MODEL` and `ZERO_SHOT_API_KEY`.
