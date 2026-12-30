---
title: Move an OpenAI fine-tuned classifier
---

# Move an OpenAI fine-tuned classifier to Zils

OpenAI [closed self-serve fine-tuning](https://developers.openai.com/api/docs/deprecations) on
15 December 2026. Fine-tuned GPT-4o, GPT-4o mini, GPT-4.1 and GPT-4.1 mini models stop
answering on **14 January 2027**, when their base models shut down.

If yours picks from a fixed list (a category, a route, yes or no), you can train a Zils model
on the same file. If it writes text, Zils is not a replacement.

## 1. Before 14 January: save your files and the old model's answers

Job history is already gone from OpenAI, but files can still be downloaded by ID:

```sh
curl https://api.openai.com/v1/files?purpose=fine-tune -H "Authorization: Bearer $OPENAI_API_KEY"
curl https://api.openai.com/v1/files/FILE_ID/content -H "Authorization: Bearer $OPENAI_API_KEY" > openai-train.jsonl
```

Also run your old model on a few hundred recent, correctly labeled examples that it was **not**
trained on, and keep its answers. After the shutdown you can no longer make this comparison.

Check that you may train on the labels. Labels written by your own team are yours to use. If a
GPT model wrote them, read the restrictions in OpenAI's
[services agreement](https://openai.com/policies/services-agreement/) first.

## 2. Prepare the file

This runs on your computer and sends nothing:

```sh
npm install -g @zils/cli
zils train prepare openai-train.jsonl
```

It finds the answer in each example, makes training, calibration and test files, and prints the
most the training can cost. If the answers are JSON with several fields, pick one with `--decide`.
Every answer needs at least three different examples; a few hundred examples in total is a
sensible start. See [Train from the CLI](/training/cli).

## 3. Train

```sh
zils login
```

Then run the `zils train submit` command that `prepare` printed. It trains privately on Zils
workers for $0.20 per million training tokens, with a $2 minimum; your first $5 prepaid top-up
on [Billing](https://zils.ai/billing) includes one private training run ($2 minimum covered),
leaving the full $5 for inference at $0.04 per million logical input tokens (output tokens and
warm adapter hosting are free). You get a model only if it passes the accuracy bar on the test
file.

Qualifying private adapters can also be downloaded onto the open `d3-mini` base so a provider
deprecation cannot shut down your classifier again:

```sh
zils train download JOB_ID --out ./accepted-model
```

## 4. Compare, then switch

Ask the new model the same recent examples you saved in step 1, and compare both sets of answers
with the correct labels. Do not compare the two on the test file from step 2: the OpenAI model
was trained on those rows, so its score there would be too high.

To run that comparison in one step, use the zero-dependency
[`compare_openai_ft.py`](https://github.com/ooo-hq/zils-sdk/tree/main/examples/openai-migration)
script: snapshot your live `ft:` model with `--save-openai openai-baseline.jsonl` before
14 January, then pass `--template zils-training/<name>/test.jsonl` and `--load-openai` to diff
accuracy, confidence cutoffs, latency, cost and disagreements.

Send the new model the same shape it was trained on, which is `state` and `question` in
`test.jsonl`. Keep your current model as a fallback until you are satisfied with the results.

Short on time before 14 January? Share your decision schema (no data export needed to start) at
[zils.ai/contact](https://zils.ai/contact) to run a side-by-side comparison.
