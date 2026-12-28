---
title: Pricing and limits
description: What decisions and training cost, how credit works, and the request limits for z3-mini.
---

# Pricing and limits

| Use | Price |
| --- | --- |
| Decisions | $0.04 per million logical input tokens; output and custom adapter warm hosting are free |
| Training, private | $0.20 per million training tokens, with a $2 minimum per run |
| Training, open tier | Free, within the [open-tier limits](#open-tier) |

Billing is prepaid. Top up with **$5, $20, $50 or $100** on
[Billing](https://zils.ai/billing); all API keys on an account share its balance.
The first paid top-up includes one training run: it covers the $2 minimum without
using purchased credit, and tokens above that are charged. Self-serve prepaid
accounts have no subscriptions or model-slot fees. Teams that need managed
Learning Gateway access, invoiced billing, higher throughput, or dedicated
capacity can request the Production ($299/month, includes $150/month usage
credit) or Dedicated / VPC plans via [contact](https://zils.ai/contact).

- **Opt-in auto-recharge (off by default):** You can save a card via Stripe on
  [Billing](https://zils.ai/billing) and enable automatic top-ups when your
  balance drops below a chosen trigger (`$1`, `$5`, `$10`, `$25`, or `$50`),
  recharging `$5`, `$20`, `$50`, or `$100` up to a monthly spend cap (`$20`–`$1,000`).
  Auto-recharge enforces a 5-minute cooldown, allows one in-flight charge at a
  time, and pauses automatically on card decline, required authentication,
  monthly cap reached, or payment dispute.
- **Starter credit (when enabled):** When promotional starter credit is active,
  eligible new signed-in accounts with a confirmed non-disposable email address
  and no prior paid top-up can claim a one-time inference-only grant on
  [Billing](https://zils.ai/billing) (subject to a daily grant cap). Starter
  credit is spent before purchased credit on inference and cannot pay for private
  GPU training runs.

A Bittensor hotkey can pay with gamma instead of an account: 1 gamma buys $1.00 of credit
at the same prices. See [pay with gamma](/api/gamma).

## What counts as an input token

A decision request is charged per question for its logical input (`state` plus that
question), excluding prompt templates and output tokens. Sending multiple questions
in one request costs the same as sending them separately. Usage records show the
billed input tokens for every request.

A training job reserves the $2 minimum when it leaves uploading. Validation then
measures the job's workload, and the reservation rises to the full price before
training starts. If your credit cannot cover it, the job fails with the price in its
error and nothing is charged. Image training jobs stay at the minimum. Infrastructure
or validation failures release the reservation.

## Open tier

Each training run is open tier or private, chosen when you submit it. The difference
is who sees the training data:

- **Private:** only Zils workers train the run. Your training examples are never sent
  to network miners. Charged as above.
- **Open tier:** Zils network miners train the run. They receive the training split
  (not calibration or test) and must delete it within 7 days of the run finishing;
  Zils cannot verify that they do. Free. The trained model is served by Zils and used
  through the API; its files cannot be downloaded.

Open-tier limits:

- 3 open-tier runs per account in any 24 hours. Every run you create counts, including
  one you cancel.
- 5,000 examples and 5,000,000 training tokens per run. A bigger run fails after
  validation, before training; for too many tokens, its error gives the private price
  for the same data.
- 30 open-tier runs per day across all accounts.

Paid runs go ahead of open-tier runs in the training queue.

Past the per-account or daily limit, creating an open-tier run returns HTTP `429`; train it
privately or try again later.

## When credit runs out

New requests return HTTP `402` with code `insufficient_credit`. Add credit and retry.
Requests already admitted are not interrupted.

## Limits

[z3-mini limits](/getting-started/models#z3-mini-limits) lists the token, outcome and
image limits. Oversized inputs are rejected, not truncated. Throughput limits return
HTTP `429` with a `Retry-After` header.
