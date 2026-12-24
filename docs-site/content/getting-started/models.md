---
title: z3 model line
description: The z3 decision models, their sizes and limits, and which model IDs to use.
---

# z3 model line

**z3** is the Zils family of decision models. Each size is a separate **soup pool** on
the network: miners commit model bodies, and validators average the bodies that
improve the pool into its next release (see [Soup pool](/operations/soup)).

The first release, **z3-mini v1**, is the unchanged upstream d3-mini checkpoint.
Zils adopted it as the founding baseline on 17 October 2026; it is not a
miner-trained release.

| Model | Approximate parameters | Profile ID | Soup pool | Input limit |
| --- | ---: | --- | --- | ---: |
| z3-lite | 0.85B | `d3-lite-0.8b-v1` | `d3-lite`, open at launch | 4,096 tokens |
| z3-mini | 4.54B | `d3-mini-4.5b-v1` | `d3-mini`, open at launch | 8,192 tokens |
| z3-flash | 8.39B | `d3-flash-8.4b-v1` | `d3-flash`, opens later | 4,096 tokens |
| z3 | 26B | `d3-ultra-26b-v1` | `d3`, opens later | 4,096 tokens |

Hosted decisions and hosted training use **z3-mini**. The other sizes are network
pools; `GET https://training.zils.ai/v1/config` lists which of them, if any, a
hosted account can train or call.

## Names and IDs

The website uses z3 names. API profile IDs, pool keys, downloaded artifacts and
signed release records keep their original `d3` identities, and there are no `z3-*`
API aliases. Use the exact values the service returns.

- A **profile ID** such as `d3-mini-4.5b-v1` names a base for training jobs.
- An **inference model ID** names something you can call. `zils-shared` is the shared
  z3-mini base; `zils-approve`, `zils-verify`, `zils-commit`, and `zils-clarify` are
  hosted domain-trained aliases used by default in [Zils Primitives](/sdks/primitives);
  a trained model gets its own ID when activation reaches `ready`.
  List yours with the [model listing](/getting-started/quickstart#_2-list-available-models).
- A profile ID is not an inference model ID.

The founding weights are in the pinned
[Hugging Face repository](https://huggingface.co/zils-ai/z3-mini-v1/tree/c9b7515250c0444192767fc00975402f12421413).
Every later release publishes its exact checkpoint revision, parents, evaluation
evidence and version.

## z3-mini limits

| Request or job | Limit |
| --- | --- |
| Decision request | 8,192 input tokens per model pass; up to 255 outcomes per question |
| Image decision request | Up to 4 images and 8 questions |
| Score questions | 2–10 levels |
| Video | Not accepted by the hosted API |
| Text training example | 8,192 input tokens; up to 255 outcomes |
| Image training example | One PNG and one choice question; the processed prompt, photo tokens included, must fit 4,096 tokens |

Oversized inputs are rejected, not truncated.

## Base channels

Hosted training offers two base channels for z3-mini:

- **`stable`**, the default, is the founding baseline `d3-mini-4.5b-v1`.
- **`latest`** is opt-in. It is a weekly z3-mini soup release that Zils selects by
  hand and moves forward from time to time. Each selection is its own immutable
  profile named by week, such as `d3-mini-4.5b-2026w49`, with its weights pinned
  to an exact revision of
  [`zils-ai/z3-mini-weekly`](https://huggingface.co/zils-ai/z3-mini-weekly) and
  `d3-mini-4.5b-v1` recorded as its parent.

`GET https://training.zils.ai/v1/config` lists the exact profile behind each channel
under `channels`. A job resolves its channel to that profile when it is created, so
later channel moves never change the job or its accepted model.

Soups are stronger general bases, but they can calibrate differently: in Zils's
tests, adapters trained on soup releases scored a slightly worse Brier score on
average than adapters trained on stable. Every run is still judged against its
own base on your held-out examples, and only a model that passes your bars is
delivered. Stay on `stable` when probability quality matters most, or train the
same data on both channels and compare the results. Train image models on
`stable`.

To choose a base when creating a job with `POST /v1/jobs`, add the channel and,
optionally, the exact profile from `/v1/config`:

```json
{"base_channel":"latest","model":"d3-mini-4.5b-2026w49"}
```

The exact `model` stops a channel move between discovery and job creation from
selecting a different base. Supplied fields must agree; unknown, disabled and
unavailable choices are rejected. The [CLI](/training/cli) takes the same values as
`--base-channel` and `--model`. Use Zils SDK and CLI 0.4.25 or later: they
accept each new weekly profile the service lists, as long as its weights are in
`zils-ai/z3-mini-weekly` at an exact commit with `d3-mini-4.5b-v1` as its parent.
Earlier versions accept only the weekly profiles built into them. Trained models do not follow a channel
automatically; see [model versions](/training/versions) to move one to a new base.
