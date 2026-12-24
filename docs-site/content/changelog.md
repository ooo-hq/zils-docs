---
title: Changelog
description: Product and developer-tool updates for Zils.
---

# Changelog

## SDK and CLI 0.4.35 (Wave 3 Primitives v2 & Memory Plugins) and weekly soup seat schedule

December 24, 2026

- **Published `@zils/sdk@0.4.35`, `@zils/cli@0.4.35`, and [GitHub Release `v0.4.35`](https://github.com/ooo-hq/zils-sdk/releases/tag/v0.4.35):**
  - Evidence-backed `verify` (`evidence_units` → `evidence_refs` + `coverage`), `first_error` / `firstError` `allow_clean` + 2-pass `window_size` localization, and `keep(..., mode="independent_noul")` for multi-select and empty sets.
  - Direct-API cascade calibration and drift protection: `CalibrationProfile.from_fit_report(...)` (`calibrationProfileFromFitReport` in TypeScript) and `DriftBreaker` online spot-check circuit breaking on `cascade()`.
  - Zero-dependency agent-memory plugins for **Mem0**, **LangGraph / LangMem**, and **Zep / Graphiti** (`MemoryLifecycleGate`, `ZilsMem0Memory`, `ZilsLangMemStore`, `ZilsGraphitiGuard`, `createZilsMem0Adapter`).
  - Install with `npm install @zils/sdk@0.4.35` or `npx -y @zils/cli@0.4.35`. See [Zils Primitives](/sdks/primitives).
- **Weekly soup freshness seat schedule (`32% → 24% → 16%`, capped at `80%`):** Advancing weekly soups now pay up to `32%` per qualifying seat (`80% / n` for 3–5 seats), stepping down to `24%` after one carried-over week and the `16%` baseline floor after two or more weeks. See [Soup pool](/operations/soup) and [Run a fleet miner](/operations/fleet-miners).

## SDK 0.4.34, `@zils/ai-sdk` 0.1.0, hosted `zils-clarify`, `zils-approve` v2.1, and Learning Gateway upgrades

December 23, 2026

- **Published `@zils/sdk@0.4.34`, `@zils/cli@0.4.34`, `@zils/ai-sdk@0.1.0`, and GitHub Release `v0.4.34`:**
  - **`@zils/ai-sdk`**: Vercel AI SDK v7 decision provider implementing provider spec v4 (`Experimental_DecisionModelV4`) for `experimental_decide`.
  - **LangChain `ZilsClassifier`** (`zils-sdk[langchain]`, `langchain-core>=1.8.0`): native `BaseDecisionModel` with sync/async, LCEL, LangGraph routing, and LangSmith tracing.
  - **Pydantic AI** (`zils-sdk[pydantic-ai]`), **Claude Code `PreToolUse`** tri-state `allow`/`ask`/`deny` hook (`zils guard pre-tool`), and outbound MCP `tools/call` gating (`zils guard mcp --gate-calls`).
  - **`zils fit import`** (LangSmith, Braintrust, S3, JSONL → `fit-log.jsonl`) and direct-API confidence-gated **`cascade()`** (`abstain_below`).
- **Promoted live hosted primitives:** `zils-clarify` (`v1`, `95.36%` held-out accuracy vs `75.54%` base; routed by default in `0.4.34+`) and `zils-approve` (`v2.1`, `95.26%` across `506` combined ToolSafe + coding-agent held-out rows).
- **Learning Gateway live upgrades:** Added OpenRouter v1 & OpenAI v1 `/v1/decisions` support, multi-field structured JSON answering (OpenAI, Claude, Gemini), and self-serve shadow model attachment (`POST /v1/relay/questions/{site}/shadow`). See [Learning gateway](/getting-started/learning-gateway).

## $0.04/M inference pricing, billing upgrades, SDK 0.4.32–0.4.33, and interactive agent walkthrough

December 21, 2026

- **Lowered decision pricing to `$0.04` per million logical input tokens** (down from `$0.06`, with output and custom adapter warm hosting free) and added **opt-in Stripe auto-recharge** and **operator-enabled inference-only starter credit** support on [Billing](https://zils.ai/billing). See [Pricing and limits](/getting-started/pricing).
- **SDK 0.4.32–0.4.33 & Choice cardinality validation:** Shipped zero-dependency `guardTool` / `guardOutput` middleware (`0.4.32`), defaulted `approve` / `verify` / `commit` to hosted Zils Primitives (`0.4.32`), rejected multi-select Choice flags (`multiple` / `multi_choice`) with HTTP `422` while passing multi-select requests through the Learning Gateway unchanged, and added `zils fit` single-answer validation (`0.4.33`).
- **Interactive 6-step support-agent walkthrough:** Published the live workflow walkthrough at [zils.ai/examples](https://zils.ai/examples) with runnable Node and Python code in `examples/support-agent` in `ooo-hq/zils-sdk`.

## SDK and CLI 0.4.31

December 18, 2026

Added `approve` / `async_approve` (pre-execution tool/action authorization gate)
and `verify` / `async_verify` (output claim vs source evidence grounding check)
to **Zils Primitives** in `@zils/sdk` and `zils-sdk`, bringing the SDK helper
suite to all seven compiled control-plane decisions. Install with
`npm install @zils/sdk@0.4.31` or `npx -y @zils/cli@0.4.31`. See
[Zils Primitives](/sdks/primitives).

## SDK and CLI 0.4.30

December 17, 2026

Added four compiled **Zils Primitives** alongside `supersession` in
`@zils/sdk` and `zils-sdk`: `commit` (write-time memory gate), `clarify`
(act-vs-ask safety gate), `first_error` / `firstError` (single-pass root-cause
step localization), and `keep` (selective excerpt retention). Install with
`npm install @zils/sdk@0.4.30` or `npx -y @zils/cli@0.4.30`. See
[Zils Primitives](/sdks/primitives).

## SDK and CLI 0.4.25

December 8, 2026

The Zils SDK, CLI and MCP server accept each new weekly profile the `latest`
channel moves to, without a new release, within fixed bounds: weights in
`zils-ai/z3-mini-weekly` at an exact commit, with `d3-mini-4.5b-v1` as the parent.
Install with `npx -y @zils/cli@0.4.25`. See [base channels](/getting-started/models#base-channels).

## Latest base channel

December 7, 2026

Training runs can now use `"base_channel": "latest"` to train on a hand-picked weekly
z3-mini soup instead of the founding baseline. The first selection is
`d3-mini-4.5b-2026w49`, the week-49 soup in
[`zils-ai/z3-mini-weekly`](https://huggingface.co/zils-ai/z3-mini-weekly). `stable`
stays the default. Use SDK and CLI 0.4.24 or later. See
[base channels](/getting-started/models#base-channels).

## Pay with gamma

December 2, 2026

A Bittensor hotkey can now pay for Zils decisions and training with gamma on subnet 127,
with no account or API key: spend gamma at the Zils service hotkey, then sign each request
with the hotkey. Prices are the same as for accounts. See [pay with gamma](/api/gamma).

## Open sign-up

November 9, 2026

Anyone can create a Zils account with Google or an email link; **Get started** on
[zils.ai](https://zils.ai/sign-in) opens sign-in. Early access is gone.

## Customer models pay miners

November 9, 2026

**20% of emissions for customer models.** Miners who train customers' open-tier
models now have a share: the adapter track gets 20% of emissions, paid from what
customers spend using those models through the API, up to half that spend; the
rest burns. Lite and mini keep 25% each; flash and z3, still closed, go from 25%
to 15% each. See [pool shares](/operations/soup#pool-shares).

**Customer jobs need the current miner release.** A miner that takes customer jobs
now names its installed release in every claim, and customer jobs go only to
accepted releases. An outdated miner logs "Run zils-miner update". The release
also deletes a customer's training data as soon as the miner is done with the job.
Releases and their notes are on the
[releases page](https://github.com/ooo-hq/zils/releases).

## Open and private training

November 9, 2026

**Every run is open or private.** An **open-tier** run is free: network miners
train it, and the model is served by Zils and used through the API; its files
cannot be downloaded. A **private** run costs $0.20 per million training tokens
($2 minimum), trains on Zils workers only, and can be downloaded. Open-tier runs
are limited to 3 per account in 24 hours and 5,000 examples and 5,000,000
training tokens each, and paid runs go first in the queue. See
[pricing and limits](/getting-started/pricing#open-tier).

**More ways to train.** The website's [table page](https://zils.ai/train/new)
trains from a spreadsheet or export of past decisions. In the CLI,
`zils train prepare` turns such a file into the three training files and
`zils train submit --tier open|private` submits them. Coding agents get the same
steps as MCP tools (`train_guide`, `train_prepare`, `train_submit` and others),
and `zils fit train` trains on decisions your program logged. SDK and CLI 0.4.18
are on npm. See the [training workflow](/training/shared-queue).

**Customer-job miners join by registering.** Any hotkey registered on subnet 127
can qualify its host and train open-tier customer jobs, with no approval. See
[train customer jobs](/operations/customer-jobs).

## Zils is live on Bittensor mainnet

November 3, 2026

**Subnet 127 on `finney`.** Zils runs on Bittensor mainnet subnet 127, and
validators publish weights there. Miners register a hotkey on 127 with real TAO and commit
soup bodies with `zils-miner`; add `--network finney --netuid 127` to every chain
command, because the CLI never assumes mainnet. The subnet is full, so a
registration replaces the lowest-scoring UID past its immunity period, and a
hotkey that earns nothing can be replaced the same way. See the
[registration guide](https://github.com/ooo-hq/zils/blob/main/docs/bittensor-registration.md)
and [mining guide](https://github.com/ooo-hq/zils/blob/main/docs/mining.md).
No bodies have been committed on mainnet yet, so every pool's share burns until
the first body is kept. Entries below dated before today describe the testnet
rehearsal on subnet 579.

## Soup pools, `zils merge` and `zils-miner`

November 1, 2026

**Every base pool is a soup.** Each z3 size has its own [soup pool](/operations/soup):
miners commit model bodies, and validators keep the bodies that improve the pool and
average them into its next release. The four pools (lite, mini, flash and z3) each
get 25% of emissions, and all emissions go to the base pools. Lite and mini open
first; flash and z3 open later.

**SDK 0.4.11.** `zils merge` blends 2–5 fine-tunes of one base into a new model on
your machine, and `--pool d3-lite` or `--pool d3-mini` checks that the result is a
valid soup body ([merge models](/sdks/overview#merge-models)). Out-of-credit training
errors now say how much credit a job needs.

**The miner command is `zils-miner`.** The miner installer
(`curl -fsSL https://zils.ai/install.sh | sh`) used to install a command named
`zils`, which hid the customer CLI. The customer `zils` (`@zils/cli` 0.4.8 or later)
now forwards miner commands to `zils-miner`.

## Zils Current (now Zils Outcomes)

October 31, 2026

[Zils Current](/operations/current), since renamed Zils Outcomes, is a live stream of questions labelled by real
outcomes after they happen, so soup exams can include items no model has seen.

## z3-mini takes 8,192 input tokens

October 28, 2026

z3-mini's input limit doubled from 4,096 to 8,192 tokens per model pass, for
decisions and training. The other sizes keep 4,096. See
[z3-mini limits](/getting-started/models#z3-mini-limits).

## Base-election bar lowered to +2

October 25, 2026

A base-model candidate now needs **+2 decision-score points** over the incumbent,
down from +3, with the other gates unchanged: a positive paired confidence bound,
calibration protection, two independent draws and the adapter regression suite.
Sealed exams are larger (100 test items per family) so the narrower bar is still
measured precisely, and the new exam passed qualification against the Decision
Index reference models. Six known exam families were refreshed; their public
development seed is
[`zils-ai/base-exam-seed-v3`](https://huggingface.co/datasets/zils-ai/base-exam-seed-v3).
See the [election guide](/operations/base-tier#what-a-round-decides).

## Decision-quality election guide

October 23, 2026

The [public election guide](/operations/base-tier) now documents the live mini
testnet rule: +3 decision-score points, a positive paired confidence bound and
calibration protection. It separates qualification, release-window review and
king payouts, and records the verified 50% base / 20% feature / 30% adapter
allocation. Linked candidate and miner guides are aligned; single-track
validator examples are explicitly historical. This documentation update does
not change validator configuration, elect a model or enable mainnet.

## z3 model line

October 23, 2026

Zils' decision models now use the **z3** public name. **z3-mini v1** is the
founding baseline, using unchanged upstream d3-mini weights. Other sizes remain
planned until separately released and qualified. Subsequent approved
miner-trained winners receive their own versioned releases.

Existing API IDs, pool keys, downloads and release fingerprints remain valid.
See the [z3 model guide](/getting-started/models) for names and provenance.

## Pricing

October 22, 2026

Decisions cost $0.06 per million input tokens, with no charge for output. Training
costs $0.20 per million training tokens, with a $2 minimum per run (since October 21).
See [pricing and limits](/getting-started/pricing).

## `zils fit`

October 21, 2026

SDK 0.4.0 adds `zils fit`: it finds the model calls in your code that make typed
decisions and shows how much of that traffic Zils can take. In an AI coding agent,
run `npx -y @zils/cli fit agent`. See [find where Zils fits](/sdks/overview#find-where-zils-fits).

## King-of-the-hill payout and d3 CLI support

October 19, 2026

**The base tier now pays kings only, in source.** The base-tier share is split
equally over the last five distinct registered kings: the miners of promoted
bases. A challenger earns nothing until it is crowned. With no king, the share
burns at `base_tier.burn_uid`. This replaces the 18 October rule where the exam
winner took the share.
See [who is paid](/operations/base-tier#who-is-paid).

**The adapter track can pay from hosted-queue work.** A testnet validator can pay
its adapter share from signed evidence of delivered queue jobs. It is off by
default in the validator config.

**The CLI trains d3-mini, unreleased.** The SDK source now submits d3-mini text
training jobs. No npm release includes it yet; the published CLI is 0.3.0. See
[train from the CLI](/training/cli).

## Base tier on testnet

October 18, 2026

**Submit a base candidate from outside.** Register a hotkey on Bittensor testnet
subnet 579, upload your candidate to a public Hugging Face repo, and commit it on
chain with `python -m zils.miner commit-candidate`. Validators pull it
themselves. `python -m zils.miner doctor` checks each setup step. See the
[base candidates guide](/operations/base-candidates).

**Miner terms and admission are published.** Outside miners may train customer
jobs under the [miner terms](/operations/miner-terms). The hosted queue's chain
admission is off by default; see
[miner admission](/operations/miner-admission).

**Playground.** Signed-in users can run their own trained models with their API
key (since 17 October). A question picker now adds questions by type and saves
them per model.

## d3-mini is the only base

October 17, 2026

**d3-mini (`d3-mini-4.5b-v1`) is the only served base**, for text and image
jobs, on both the `stable` and `latest` channels. The owner adopted it on
capability grounds; its confirmation draw tied, so this overrides the promotion
rule rather than winning under it. See [d3-mini](/getting-started/models).

**H2O, JevK5 and Imajev are retired.** H2O serving is off and H2O is retiring;
existing H2O jobs keep their frozen profile. JevK5 and Imajev
are retired; image jobs run on d3-mini.

## SDK 0.3.0

October 13, 2026

**Grouped ranking is now an optional SDK setting.** Add `groupSize: 4` in
TypeScript or `group_size=4` in Python to compare overlapping groups. Ten items
use 10 Choice judgments instead of 90. Pairwise ranking remains the default,
so existing calls keep their behavior.

```sh
npm install @zils/sdk@^0.3.0
```

Both methods accept 2–10 JSON items and return original indices, relative
scores, comparison count, model identity and unchanged token usage. Both send
one HTTP request. Existing context limits, billing and retry behavior apply.

Grouped ranking is experimental. Fewer judgments can reduce work, but a small
synthetic live pilot found worse ordering and fallback choices. Test the full
order on your task; this release does not promise accuracy or proportional
savings. Scores remain relative strengths, not confidence percentages.

The [ranking guide](/sdks/ranking#optional-grouped-ranking) covers both SDKs,
group sizes and the tradeoff. JavaScript/TypeScript SDK and CLI 0.3.0 are
published on npm. The CLI bundles the matching Python SDK without adding a
ranking command or MCP tool. Python sync/async support is available through
source and release artifacts with SDK repository access; see
[Python installation](/sdks/overview#python-sdk-and-mcp-server). The playground links to
the guide and does not yet have an interactive ranking demo.

## SDK 0.2.0

October 12, 2026

**Rank a short list by your own criterion.** The new experimental `rank` function
orders 2–10 JSON items using the existing model. It returns original item
indices, relative scores, comparison count, model identity, and token usage.

For example, give Zils several possible support actions and ask which best
addresses the customer's issue. Your application can use the full order or
choose the first item under its own policy.

```sh
npm install @zils/sdk@^0.2.0
```

Read the [ranking guide](/sdks/ranking) for runnable TypeScript and Python
examples. [Noul, Choice, and Score](/getting-started/decisions) remain available;
ranking combines Choice comparisons in the SDK without adding a new API question
type or training a new model.

| Surface | Available in this release |
| --- | --- |
| JavaScript/TypeScript SDK | `client.rank` in the public npm package |
| Python SDK | Sync and async `client.rank`; source and release wheel require repository access |
| npm CLI | 0.2.0 bundles the matching Python SDK; no ranking command |
| MCP | Existing decision tools; no ranking tool |
| Playground | Ranking guide link; no interactive ranking demo yet |

Ranking is experimental. Scores are relative strengths, not confidence
percentages. Every pair is compared in both orders: three items require six
judgments and ten require 90. Existing usage limits and billing apply.
This release does not establish better accuracy on your task.

The [SDK overview](/sdks/overview) covers installation and credentials. The
JavaScript/TypeScript package is available on [npm](https://www.npmjs.com/package/@zils/sdk).
