---
title: Learning gateway
description: Point your app at a Zils address instead of your LLM provider. Zils learns your provider's answers to repeated fixed-answer questions and answers the ones it is sure of.
---

# Learning gateway

The learning gateway gives your app an address to use in place of your LLM provider's. Every request still goes to your provider, with your own key, and comes back unchanged. When a request asks a question with a fixed set of answers (a label, a yes/no, a choice from a list), Zils can save your provider's answer, train a small model on those answers, and later answer the cases that model is sure of, so those calls never reach your provider.

You do not label anything. Your provider's answers are the training data.

## What you need

- A Zils account. Sign in at [zils.ai](https://zils.ai/sign-in).
- An app that already calls OpenAI, Claude, Gemini, Jev, OpenRouter or Vercel's AI Gateway.
- Credit on your Zils account for comparison calls, training and answers. See [cost](#cost).

## 1. Get your address

Open [zils.ai/gateway](https://zils.ai/gateway) and choose your provider. Zils gives you an address of this shape:

```text
https://training.zils.ai/relay/<your id>/v1     # OpenAI, OpenRouter and Vercel AI Gateway clients
https://training.zils.ai/relay/<your id>        # Claude, Gemini and Jev clients
```

Each address passes requests to the one provider you chose. Treat it as private: anyone who has it can send requests that count against your account.

## 2. Point your app at it

Change the base URL and nothing else. Your app keeps sending its own provider key, which is used to pass the request on and is never saved.

```python
from typing import Literal
from openai import OpenAI
from pydantic import BaseModel

client = OpenAI(base_url="https://training.zils.ai/relay/<your id>/v1")

class Ticket(BaseModel):
    intent: Literal["refund", "shipping", "other"]

reply = client.responses.parse(
    model="gpt-6.1-sol",  # the model you already use
    instructions="Pick the intent of the customer message.",
    input="Where is my order?",
    text_format=Ticket,
)
print(reply.output_parsed.intent)
```

The gateway page has the same step for the OpenAI SDKs, Anthropic, Google Gen AI, the Vercel AI SDK, LangChain, LlamaIndex, Instructor, LiteLLM, the Jev SDKs and cURL.

If your team runs a LiteLLM proxy, set the address as the model's `api_base` in `config.yaml`, and every app that calls that model through the proxy goes through the gateway:

```yaml
model_list:
  - model_name: intent  # the name your apps already call
    litellm_params:
      model: openai/gpt-6.1-sol
      api_base: https://training.zils.ai/relay/<your id>/v1
      api_key: os.environ/OPENAI_API_KEY
```

For Claude, use the address without `/v1`. For Gemini, add `/v1beta` to it, because LiteLLM does not add the version itself.

With the Vercel AI SDK, use the provider's own package (`@ai-sdk/openai`, `@ai-sdk/anthropic` or `@ai-sdk/google`) with the address as its `baseURL`. The AI SDK's built-in `gateway` provider speaks Vercel's own protocol and cannot pass through Zils.

### Vercel's AI Gateway

If your app calls Vercel's AI Gateway at `https://ai-gateway.vercel.sh`, choose **Vercel AI Gateway** as your provider and use your address in its place. Keep your AI Gateway key and its model names (`openai/…`, `anthropic/…`):

- OpenAI-format clients (OpenAI SDKs, the AI SDK's `createOpenAI`, LangChain, Instructor) take the address ending in `/v1`, with your AI Gateway key in `OPENAI_API_KEY`.
- The Anthropic libraries take the address without `/v1`, with your AI Gateway key in `ANTHROPIC_API_KEY`.
- Jev's System One goes to `<address without /v1>/typesafe/v1/systemone`, as it does on AI Gateway.

Decision models called through AI Gateway's `/v1/decisions` pass through Zils but are not learned yet.

Everything passes through, including streaming, tools, images and embeddings. Zils only learns from and answers a request when all of these hold:

- it is a single turn, not streamed, with no images or files;
- it asks for a structured reply (a JSON schema or one forced function) whose fields are all required enums or booleans, or it is a decision-API yes/no or choice question (TypeSafe Jev `/v1/systemone`, OpenRouter `/v1/decisions` or `/alpha/decisions`, or OpenAI `/v1/decisions`).

For structured-output providers (OpenAI, Claude, Gemini), Zils supports both single-field and **multi-field** enum/boolean schemas: once every field in the schema has a model set to answer and every field meets its confidence cutoff, Zils batches the fields and answers the complete JSON object directly. For decision-API requests (Jev, OpenRouter v1, OpenAI v1), Zils answers multi-question requests whole when every question is a single-answer yes/no or choice question set to answer and every answer meets its cutoff; multi-select questions and any request below cutoff pass through to your provider unchanged.

## 3. Collect your provider's answers

On the gateway page, switch collection on. Zils then saves each qualifying request with your provider's answer, one row per distinct message per question. Other requests are not saved; only their number is kept.

Saved messages are used to train and measure models for your account only. A saved message is deleted 90 days after it was last sent, and stopping collection deletes all of them at once.

## 4. Train a model on those answers

Each question appears on the gateway page with its saved answers. Once a question has 200, choose **Train a model from these answers**. This opens a private training run on z3-mini. When the run is accepted, choose **Compare this model**: Zils then asks your model the same questions your provider answers and records how often they match at each level of confidence.

You can also attach any available model (`zils-shared`, a hosted primitive such as `zils-approve`, or an existing custom adapter owned by your account) directly for shadow comparison on a discovered question via `POST /v1/relay/questions/{site}/shadow` (or clear it with `"model_id": null`).

## 5. Let it answer what it is sure of

Pick a promise: your model's answers must match your provider's at least 99%, 98% or 95% of the time. Zils looks for the lowest confidence at which past answers met a stricter bar (99.5%, 99% and 98%), and offers answering only after at least 1,000 compared answers, with at least 300 of them at or above that confidence.

When you choose **Start answering**:

- Zils asks your model first. If it is at or above the cutoff, Zils replies in your provider's own format, adds the header `X-Zils-Answered`, and your provider is not called. Usage in that reply is zero.
- Otherwise, or if your model takes longer than one second, the request goes to your provider as before.
- One sure answer in 20 still goes to your provider as a check. If the checks show your model falling clearly below the promise, answering stops by itself and the page says why.

Retraining is not automatic yet: train and compare a new model from the page when you have more answers.

## How much traffic can it take?

It depends on the question. In a test on 992 recent Hacker News stories, newer than the stories it trained on, with Claude Haiku as the provider and a 12-topic question, a model trained on 2,395 of Claude's answers answered 36% of stories at the 99% promise and matched Claude on 98.6% of those. A zero-shot decision API answered 26%, and a TF-IDF classifier trained on the same answers answered 3%. On an easier, 77-intent banking question, an earlier test answered 85% of messages. Read the [full test](/research/learning-gateway-test) before using these numbers as estimates for your app.

## Cost

- Calls that pass through to your provider are billed by your provider. Zils does not charge for them.
- Comparison calls and answers are billed like any decision call, at $0.04 per million logical input tokens. Comparison runs in the background while a model is being compared, so you pay for it before Zils answers anything.
- Training is a private run, at $0.20 per million tokens with a $2 minimum.

See [pricing and limits](/getting-started/pricing).
