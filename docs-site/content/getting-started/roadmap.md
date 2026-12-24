---
title: What's available
description: What works on Zils today and what is still planned.
---

# What's available

## Available today

- **Hosted decisions** on z3-mini: yes/no, choice and score questions over text, with
  up to four images, through the [API](/api/reference), the TypeScript/Python SDKs,
  the `zils` CLI, and framework integrations (`@zils/ai-sdk`, LangChain, Pydantic AI).
  Prepaid, $0.04 per million logical input tokens ([pricing](/getting-started/pricing)).
- **Zils Primitives & agent-memory plugins:** seven compiled control-plane helpers
  (`approve`, `verify`, `commit`, `clarify`, `supersession`, `first_error`, `keep`),
  four hosted default adapters (`zils-approve`, `zils-verify`, `zils-commit`,
  `zils-clarify`), drop-in middleware, and Mem0/LangMem/Graphiti memory plugins
  ([Zils Primitives](/sdks/primitives)).
- **Learning Gateway:** point OpenAI, Claude, Gemini, TypeSafe Jev, OpenRouter v1,
  or OpenAI v1 `/v1/decisions` traffic through Zils to collect answers, train a
  model, shadow-compare it, and answer high-confidence requests directly
  ([Learning gateway](/getting-started/learning-gateway)).
- **Open sign-up** with Google or an email link at [zils.ai](https://zils.ai/sign-in).
- **Hosted training** of z3-mini on your own text or photo examples, with an
  independent evaluation before any model is activated. Each run is open tier
  (free, trained by network miners, used through the API only) or private (paid,
  Zils workers only, downloadable). Start it on the website's table page, from the
  CLI, from a coding agent over MCP, or with `zils fit train`
  ([training workflow](/training/shared-queue)).
- **`zils fit`** to find where Zils fits in your code, and **`zils merge`** to blend
  models on your machine ([SDKs and CLI](/sdks/overview)).
- **Mining and validating** on Bittensor mainnet subnet 127: each z3 size is a
  [soup pool](/operations/soup) that miners improve by committing model bodies.
  Lite and mini are open; flash and z3 open later.
- **Customer-job mining.** Any hotkey registered on the subnet can qualify its
  host and train open-tier customer models ([train customer jobs](/operations/customer-jobs)).

## Not available yet

- **Serving from miners.** Hosted decisions run on platform GPUs; miners do not yet
  serve inference to customers.
- **Customer models on other sizes.** Hosted training and decisions use z3-mini only.
- **Video** in hosted decisions, and image requests in bulk jobs.
- **A PyPI-hosted Python SDK.** The Python SDK is open source in
  [`ooo-hq/zils-sdk`](https://github.com/ooo-hq/zils-sdk) and publishes prebuilt
  wheels on [GitHub Releases](https://github.com/ooo-hq/zils-sdk/releases), but is
  not published on PyPI yet. The npm CLI (which also runs the MCP server),
  TypeScript SDK (`@zils/sdk`), and Vercel AI SDK provider (`@zils/ai-sdk`) are
  public on npm.
- **Downloading open-tier models.** They are served by Zils and used through the API;
  train privately to download the files.
- **Automatic upgrades.** A trained model stays on its base until you request an
  [upgrade](/training/versions).
