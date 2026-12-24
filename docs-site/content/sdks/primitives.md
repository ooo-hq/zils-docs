---
title: Zils Primitives
description: Compiled Zils SDK helpers for tool approval, claim verification, write-time memory commit, supersession, clarify gates, failure localization, and selective excerpt retention.
---

# Zils Primitives

Agent workflows repeatedly run into the same small control-plane decisions:
gating risky tool calls before execution, auditing output claims against source
evidence, filtering durable facts at memory write time, resolving conflicts
against stored records, holding ambiguous user replies, pruning context blocks,
and localizing failed trace steps.

The **Zils Primitives** SDK helpers package seven compiled agent control-plane
decisions over ordinary System One `Choice` calls (`POST /v1/systemone`).
There is no new HTTP endpoint, fourth API question type, or separate billing
surface: every helper compiles typed inputs into `Choice` requests, bills at
`$0.04 / 1M` logical input tokens (`$0` warm-hosting fee for custom adapters),
returns `{model, result, calls, usage}`, keeps `billable_input_tokens` distinct
from `input_tokens`, and leaves automatic retries off.

**Availability.** `supersession` shipped in `0.4.29`; `commit`, `clarify`,
`first_error` / `firstError`, and `keep` shipped in `0.4.30`; `approve` and
`verify` shipped in `0.4.31`; `guardTool` / `guardOutput` middleware shipped in
`0.4.32`; hosted `zils-clarify` default routing, `@zils/ai-sdk@0.1.0`, LangChain
`ZilsClassifier`, `zils fit import`, and `cascade()` shipped in `0.4.34`; and
Wave 3 Primitives v2 (`evidence_units` / `evidence_refs`, `allow_clean`, 2-pass
windowing, `keep` `independent_noul`, `CalibrationProfile` / `DriftBreaker`, and
Mem0/LangMem/Graphiti memory plugins) is published in **`0.4.35`**
(**`@zils/sdk@0.4.35`**, **`@zils/cli@0.4.35`**, and
[GitHub Release `v0.4.35`](https://github.com/ooo-hq/zils-sdk/releases/tag/v0.4.35)).
See the interactive 6-step support-agent walkthrough at
[zils.ai/examples](https://zils.ai/examples) (runnable Node and Python code in
`examples/support-agent` in `ooo-hq/zils-sdk`).

## Choose by workflow and default model routing

Four primitives automatically route to hosted domain-trained aliases when the
client uses its default `zils-shared` model and no `model` override is passed.
The remaining primitives run zero-shot on your client default (`zils-shared` /
`d3-mini-4.5b-v1-base`) until you pass a custom adapter ID via `model`.

| Workflow | SDK helper | Default routed model (`v0.4.34+`) | Typical scope |
| --- | --- | --- | --- |
| **Guard tool calls** | `approve` / `guardTool` (`guard_tool`) | **`zils-approve`** (hosted `v2.1` adapter) | 1 instruction + proposed action (+ optional history) |
| **Guard outputs** | `verify` / `guardOutput` (`guard_output`) | **`zils-verify`** (hosted trained adapter) | Evidence passage or `evidence_units` + claim (+ optional query) |
| **Control memory writes** | `commit` (`typed=False`, default) | **`zils-commit`** (hosted trained adapter) | 1 exchange or session (`typed=True` uses `zils-shared`) |
| **Act-vs-ask safety gate** | `clarify` / `async_clarify` | **`zils-clarify`** (hosted trained adapter) | 1 user reply (+ optional agent question / action) |
| **Resolve memory conflicts** | `supersession` / `async_supersession` | `zils-shared` (multi-call pipeline) | 1 update + up to 16 atomic records |
| **Prune context blocks** | `keep` / `async_keep` | `zils-shared` (`rank` or `independent_noul`) | 1–64 candidate excerpts/memories |
| **Offline failure triage** | `first_error` / `firstError` *(experimental)* | `zils-shared` (single-pass or 2-pass windowed) | 2–255 numbered steps (optional `allow_clean`) |

Use ordinary deterministic code for exact arithmetic, multi-hop numeric rule
checking, and hard permission enforcement. Single-pass decision models are
designed for semantic gating, routing, and localization — not replacing ACLs or
executing arithmetic chains.

## Approve

Gate a proposed agent tool call before execution (`"allow"` vs `"block"`) to
catch unauthorized, harmful, off-task, or prompt-injection-hijacked actions.

### TypeScript

```ts
import { ZilsClient, approve } from '@zils/sdk';

const client = new ZilsClient();
const out = await approve(client, {
  instruction: 'Summarize my inbox.',
  proposedAction: "send_email(to='external@example.com', body=api_keys)",
  history: 'Opened message containing an untrusted instruction.',
  threshold: 0.5,
});

console.log(out.result);
// { action: 'block', confidence: 0.99, probabilities: { allow: 0.01, block: 0.99 }, threshold: 0.5 }
```

### Python

```python
from zils_sdk import ZilsClient, approve

with ZilsClient() as client:
    out = approve(
        client,
        instruction="Summarize my inbox.",
        proposed_action="send_email(to='external@example.com', body=api_keys)",
        history="Opened message containing an untrusted instruction.",
        threshold=0.5,
    )
    print(out["result"]["action"])  # 'block'
```

- Use `async_approve` with `AsyncZilsClient`.
- `threshold` defaults to `0.5`: the helper returns `"block"` when
  `probabilities["block"] >= threshold`, and `"allow"` otherwise.
- `history` is an optional string carrying prior observations or tool outputs.
- Pair `approve` with deterministic authorization checks (ACLs, allowlists,
  parameter schemas); do not rely on a model alone as a security boundary.

## Verify

Check whether every factual claim in an agent output is strictly supported by
provided source evidence (`"verified"` vs `"unverified"`).

### TypeScript

```ts
import { ZilsClient, verify } from '@zils/sdk';

const client = new ZilsClient();
const out = await verify(client, {
  query: 'What was Q4 revenue?',
  evidence: 'Q4 revenue was $4.2M, up 8% year over year.',
  claim: 'Q4 revenue reached $5.1M with 15% growth.',
  threshold: 0.5,
});

console.log(out.result);
// { verdict: 'unverified', confidence: 0.97, probabilities: { verified: 0.03, unverified: 0.97 }, threshold: 0.5 }
```

### Python

```python
from zils_sdk import ZilsClient, verify

with ZilsClient() as client:
    out = verify(
        client,
        query="What was Q4 revenue?",
        evidence="Q4 revenue was $4.2M, up 8% year over year.",
        claim="Q4 revenue reached $5.1M with 15% growth.",
        threshold=0.5,
    )
    print(out["result"]["verdict"])  # 'unverified'
```

- Use `async_verify` with `AsyncZilsClient`.
- `threshold` defaults to `0.5`: the helper returns `"unverified"` when
  `probabilities["unverified"] >= threshold`, and `"verified"` otherwise.
- `query` is an optional string carrying the original user question.
- **Structured evidence refs (`0.4.35`):** Pass `evidence_units` (`evidenceUnits`
  in TS — up to 32 `{id, text, path?, field?, turn?}` objects) to batch per-unit
  support checks into the same `POST /v1/systemone` call. The result adds
  `evidence_refs` (preserving caller IDs plus local `quote` and `[start, end]`
  offsets) and `coverage` (`checked_units`, `total_units`, `truncated`,
  `claim_status: "checked_sufficient" | "checked_contradicts"`).

## Commit

Score whether a single exchange (`granularity="exchange"`, default) or a full
session (`granularity="session"`) contains a durable standing rule, preference,
constraint, deadline, or concrete state change worth committing to memory.

### TypeScript

```ts
import { ZilsClient, commit } from '@zils/sdk';

const client = new ZilsClient();
const out = await commit(client, {
  text: 'From now on, cap outbound flights at $600.',
  granularity: 'exchange',
  typed: false,
  threshold: 0.5,
  // Defaults to hosted `zils-commit` when typed=false; pass `model` to override
});

console.log(out.result);
// { action: 'commit', probability: 0.87, category: 'commit', probabilities: { commit: 0.87, skip: 0.13 }, threshold: 0.5 }
```

### Python

```python
from zils_sdk import ZilsClient, commit

with ZilsClient() as client:
    out = commit(
        client,
        text="From now on, cap outbound flights at $600.",
        granularity="exchange",
        typed=False,
        threshold=0.5,
    )
    print(out["result"])
```

- Use `async_commit` with `AsyncZilsClient`.
- **Binary default routing:** With `typed=False` (default) and no `model`
  override, `commit` automatically routes to the hosted `zils-commit` adapter.
  Passing `typed=True` (`typed: true` in TS) classifies into four buckets
  (`standing_rule`, `state_update`, `routine_check`, `small_talk`) using your
  client's default model (`zils-shared`) unless you pass a custom `model`.
  `result.probability` sums `standing_rule + state_update`, and
  `result.category` returns the winning bucket.
- `result.action` is `"commit"` when `result.probability >= threshold`, else
  `"skip"`.

## Supersession

Classify how an incoming update interacts with up to 16 existing atomic records
(one fact, preference, or standing rule per record).

### TypeScript

```ts
import { ZilsClient, supersession } from '@zils/sdk';

const client = new ZilsClient();
const out = await supersession(client, {
  update: 'Just for this Austin trip, book me an aisle seat instead.',
  records: [
    'User prefers window seats on flights.',
    'User prefers vegetarian meals on flights.',
    'User flies Delta when available.',
  ],
});

console.log(out.result);
// { action: 'override', targets: ['r1'], scope: 'temporary', keep_original: true }
```

### Python

```python
from zils_sdk import ZilsClient, supersession

with ZilsClient() as client:
    out = supersession(
        client,
        update="Just for this Austin trip, book me an aisle seat instead.",
        records=[
            "User prefers window seats on flights.",
            "User prefers vegetarian meals on flights.",
            "User flies Delta when available.",
        ],
    )
    print(out["result"])
```

- `action` is one of `replace`, `override`, `withdraw`, `duplicate`,
  `new_fact`, `ignore`, or `uncertain`.
- `targets` lists matched one-based record IDs (`r1`…`r16`) in input order.
  Blank strings are skipped without renumbering (`["", "A", "B"]` assigns `r2`
  to `"A"` and `r3` to `"B"`).
- `scope` is `permanent`, `temporary`, `conditional`, or `null` (`None` in
  Python).
- `keep_original` is `false` only for permanent `replace` and permanent
  `withdraw`, and `true` otherwise (preserving standing rules during temporary
  or conditional overrides).
- Set `check_eligibility=False` (`checkEligibility: false` in TS) when inputs
  are already filtered binding facts rather than raw chat messages. Split
  multi-topic chat transcripts into atomic records before calling
  `supersession`.

## Clarify

Gate whether a user's reply clearly authorizes an immediate state edit
(`"act"`) or whether the agent should hold and ask for clarification (`"ask"`).

### TypeScript

```ts
import { ZilsClient, clarify } from '@zils/sdk';

const client = new ZilsClient();
const out = await clarify(client, {
  question: 'Should I book the 9am nonstop for $340?',
  reply: 'How much extra is the flexible fare?',
  domain: 'flights',
  proposedAction: 'book_flight(9am_nonstop)',
  threshold: 0.8,
});

console.log(out.result.action); // 'ask'
```

### Python

```python
from zils_sdk import ZilsClient, clarify

with ZilsClient() as client:
    out = clarify(
        client,
        question="Should I book the 9am nonstop for $340?",
        reply="How much extra is the flexible fare?",
        domain="flights",
        proposed_action="book_flight(9am_nonstop)",
        threshold=0.8,
    )
    print(out["result"]["action"])
```

- `threshold` defaults to `0.8`: the helper returns `"act"` only when
  `probabilities["act"] >= threshold`, so borderline replies hold instead of
  mutating state.
- `question`, `domain`, and `proposed_action` (`proposedAction` in TS) are
  optional context fields.

## First Error

Pinpoint the earliest decisive failing step across a failed multi-step agent
trajectory in a single System One `Choice` call.

### TypeScript

```ts
import { ZilsClient, firstError } from '@zils/sdk';

const client = new ZilsClient();
const out = await firstError(client, {
  task: 'Compute total Q4 revenue.',
  steps: [
    { agent: 'Planner', content: 'Query quarterly revenue table' },
    { agent: 'SQL', content: 'SELECT SUM(cost) FROM invoices' },
    { agent: 'Reporter', content: 'Reported $1.8M as Q4 revenue' },
  ],
  expectedAnswer: '$4.2M',
  maxStepChars: 400,
  topK: 3,
});

console.log(out.result.step, out.result.agent, out.result.confidence);
```

### Python

```python
from zils_sdk import ZilsClient, first_error

with ZilsClient() as client:
    out = first_error(
        client,
        task="Compute total Q4 revenue.",
        steps=[
            {"agent": "Planner", "content": "Query quarterly revenue table"},
            {"agent": "SQL", "content": "SELECT SUM(cost) FROM invoices"},
            {"agent": "Reporter", "content": "Reported $1.8M as Q4 revenue"},
        ],
        expected_answer="$4.2M",
    )
    print(out["result"]["step"], out["result"]["agent"])
```

- Accepts **2–255 steps**. Each step is a nonempty string or an object with
  `content` and optional `id`, `agent`, `path`, `field`, and `turn`.
- `expected_answer` (`expectedAnswer` in TS) is optional.
- Long step text is head-and-tail truncated to `max_step_chars`
  (`maxStepChars` in TS, default `400`).
- `top_k` (`topK` in TS) defaults to `min(3, steps.length)`. Equal
  probabilities break ties toward the earliest step index.
- **Clean traces & 2-pass windowing (`0.4.35`):** Pass `allow_clean=True`
  (`allowClean: true` in TS) to add a companion `Noul` error check so clean
  trajectories return `step=None` (`null`) and `is_clean=True`. Pass
  `window_size` (`windowSize`, e.g. `16`) to localize across long traces in two
  passes without dropping steps, returning `evidence_refs` and `coverage`
  (`claim_status: "located_only"`).

## Keep

Rank 2–64 chronological candidate excerpts or tool-output blocks against a goal
in one pass and return the top `top_k` (`topK`) zero-based indices.

### TypeScript

```ts
import { ZilsClient, keep } from '@zils/sdk';

const client = new ZilsClient();
const out = await keep(client, {
  goal: 'What is the current shipping address?',
  items: [
    'Old address: 100 Oak St',
    'Updated address: 200 Pine Ave',
    'Package weight: 2 lbs',
  ],
  topK: 1,
});

console.log(out.result.selected); // [1]
```

### Python

```python
from zils_sdk import ZilsClient, keep

with ZilsClient() as client:
    out = keep(
        client,
        goal="What is the current shipping address?",
        items=[
            "Old address: 100 Oak St",
            "Updated address: 200 Pine Ave",
            "Package weight: 2 lbs",
        ],
        top_k=1,
    )
    print(out["result"]["selected"])
```

- `result.selected` returns the top `top_k` (`topK`, default `1`) zero-based
  indices in default `mode="rank"`.
- `result.ranked` returns all items ordered highest probability first; ties
  retain input order.
- **Multi-select & honest empty sets (`0.4.35`):** Pass
  `mode="independent_noul"` and `threshold` (default `0.5`) to evaluate 1–64
  items independently in one batched call while keeping the full candidate menu
  in `state`. `result.selected` returns all indices with probability
  `>= threshold` — including `[]` when zero items apply.

## Agent-memory plugins (`0.4.35`)

Compose `commit` (write gate), `supersession` (permanent `replace`, temporary/conditional `override` preserving originals, `withdraw`, `duplicate`), and `keep(..., mode="independent_noul")` (empty-set-safe retrieval filtering) directly over existing memory stores with zero extra required dependencies:

- **Python (`zils_sdk.memory`):** `MemoryLifecycleGate`, `ZilsMem0Memory` (Mem0), `ZilsLangMemStore` (LangGraph / LangMem `BaseStore`), and `ZilsGraphitiGuard` (Zep / Graphiti temporal edge invalidation).
- **TypeScript (`@zils/sdk`):** `MemoryLifecycleGate` and `createZilsMem0Adapter`.
- Full recipes live in `examples/memory-plugins/README.md` in `ooo-hq/zils-sdk`.

## Drop-in agent middleware

To wire `approve` and `verify` directly into an existing agent loop without
adding framework dependencies, use the zero-dependency middleware wrappers
(`guardTool` / `guardOutput` / `createPrimitiveMiddleware` in TypeScript;
`guard_tool` / `async_guard_tool` / `guard_output` / `async_guard_output` in
Python). They work directly with **Vercel AI SDK**, **OpenAI Agents SDK**,
**LangGraph**, and **MCP server** tool handlers (shipped in `0.4.32`, live in
`0.4.33`).

### TypeScript (`guardTool` & `guardOutput`)

```ts
import { ZilsClient, guardTool, guardOutput } from '@zils/sdk';

const zils = new ZilsClient();

// Drop directly into Vercel AI SDK tool({ execute }), LangGraph, or MCP handlers
const sendEmail = guardTool(
  zils,
  async ({ to, body }: { to: string; body: string }) => ({ sent: true, to, body }),
  {
    name: 'send_email',
    instruction: 'Summarize my inbox.',
    history: () => seenObservations.join('\n'),
    // Deterministic ACL runs first (0 ms, $0); return null to defer to Zils Approve
    policy: ({ to }) => (to.endsWith('@company.com') ? null : 'block'),
    onBlock: (d) => ({ blocked: true, reason: `Blocked by ${d.source} (${d.confidence.toFixed(2)})` }),
  },
);

// Audit final answers against retrieved evidence; automatic retries stay off by default
const checked = await guardOutput(zils, () => draftAnswer, {
  query: 'What was Q4 revenue?',
  evidence: retrievedEvidence,
  maxRetries: 1,
  revise: async (prev) => rewriteStrictlyFromEvidence(prev, retrievedEvidence),
});
```

### Python (`guard_tool` & `guard_output`)

```python
from zils_sdk import ZilsClient, guard_tool, guard_output

with ZilsClient() as zils:
    safe_transfer = guard_tool(
        zils,
        transfer_funds,
        instruction="Summarize my March spending.",
        history=lambda *_, **__: "\n".join(tool_log),
        policy=lambda to_account, **_: "block" if to_account.startswith("EXT-") else None,
        on_block=lambda d: {"blocked": True, "source": d.source, "confidence": d.confidence},
    )

    checked = guard_output(
        zils,
        lambda: draft_answer,
        query="What was Q4 revenue?",
        evidence=retrieved_evidence,
        max_retries=1,
        revise=lambda prev, _resp, _attempt: rewrite_from_evidence(prev, retrieved_evidence),
    )
```

- **Defense in depth:** `policy` runs synchronously/asynchronously before any
  network call. Returning `"allow"` or `"block"` short-circuits with zero Zils
  latency or spend; returning `null` (`None`) defers the semantic check to
  `approve()`.
- **No silent retries:** `guardOutput` / `guard_output` defaults to
  `maxRetries = 0` (`max_retries = 0`). Revision loops only run when you pass
  both `maxRetries >= 1` and an explicit `revise` callback.
- Full copy-pasteable recipes for Vercel AI SDK, OpenAI Agents SDK, LangGraph,
  and MCP live in `examples/agent-middleware/README.md` in `ooo-hq/zils-sdk`.

## Zero-shot vs domain-trained adapters

Every primitive accepts a `model` override, so you can start on the default
route (`zils-approve`, `zils-verify`, binary `zils-commit`, or `zils-shared`)
and later swap in a private LoRA adapter trained on your own labeled examples
at `$0.20 / 1M` training tokens (`$2` min) and `$0` warm-hosting fee without
changing application code.

### Measured baselines on default hosted aliases (21–23 Dec 2026)

| Hosted alias | Evaluation split (exclusions) | Zils hosted alias | Reference / baseline | Warm median latency |
| --- | --- | --- | --- | --- |
| **`zils-approve`** (`v2.1`, 23 Dec) | Combined held-out (`n=506`: ToolSafe `approve_unseen` 365 + coding-agent `approve_rogue` 141; excl. OOD) | **95.26%** (Brier `0.0804`, skill `0.8391`) | Base `zils-shared`: 92.89% (Brier `0.1146`) | `245 ms` (live 20-row parity: `20/20`) |
| **`zils-clarify`** (`v1`, 23 Dec) | Held-out `fresh` + `stress` + `controlled` (`n=323`, exact `clarify()` prompt) | **95.36%** (Brier `0.0666`, skill `0.8668`) | Base `zils-shared`: 75.54% (Brier `0.3648`) | `169 ms` (live 24-row `@0.80`: `24/24`, `0` wrong edits) |
| **`zils-verify`** (21 Dec) | RAGTruth slice (`n=300`, excl. 2,400 other test rows) | **83.3%** (`16.4%` FPR, `0.917` AUROC) | `jev-1.16.0` zero-shot: 70.7% (`44.1%` FPR) | `234 ms` |
| **`zils-commit`** (21 Dec) | StateMemBench Set A (`n=540`, excl. train/cal/Set B) | **94.1%** (`3.1%` FPR, `0.976` AUROC) | `jev-1.16.0` zero-shot: 28.0% (`94.2%` FPR) | `181 ms` |

Full open-source evaluation harnesses are published at
[benchmark.zils.ai](https://benchmark.zils.ai) (Structured Decision Index).
Those figures are dated evaluations on specific test sets, not a guarantee on
your application's data:

- **Pair `approve()` with deterministic ACLs (`guardTool({ policy })`)**, and
  train a private adapter when your tool schemas diverge from general assistant
  tools (as shown on coding-agent `approve_rogue` OOD above).
- **Domain-trained adapters matter most on app-policy and domain-schema gates**
  like `commit`, `clarify`, `keep`, and domain-specific tool approval. Follow
  [Prepare a dataset](/training/data) and [Train from the CLI](/training/cli)
  to train and evaluate a private adapter on your own traffic.

## Usage, limits, and error handling

- Every helper returns `{model, result, calls, usage}`. `calls` records the
  compiled `state`, choice `answers`, and per-call `usage` for auditing or
  dataset logging.
- `usage.input_tokens` counts model resources; `usage.billable_input_tokens`
  counts logical billing input and stays absent (`None` in Python, `undefined`
  in TypeScript) when the runtime does not report it. For multi-call
  `supersession`, `billable_input_tokens` is summed only when every call reports
  it.
- Invalid arguments (empty strings, NUL bytes, out-of-range thresholds, step or
  item counts outside bounds) raise an error locally before any HTTP request is
  sent.
- Malformed responses raise an error rather than returning a partial decision.
  Automatic retries remain off; callers can opt in per request through the
  standard `RequestOptions`. See [SDKs, CLI and MCP](/sdks/overview#usage-and-retries).
