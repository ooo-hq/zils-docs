"""Shared pieces of the 9 Dec 2026 gateway copy test: the question, request builders for the
provider (Claude) and the zero-shot decision API, the split rule, and the analysis."""
import json
import os
import random

QUESTION = "What is this Hacker News post mainly about?"
TOPICS = {
    "ai": "AI and machine learning",
    "programming": "Programming, languages and developer tools",
    "infrastructure": "Cloud, DevOps, databases, networking and operating systems",
    "security": "Security and privacy",
    "hardware": "Hardware, chips, electronics and devices",
    "science": "Science, space, health and medicine",
    "business": "Startups, companies, finance and the economy",
    "policy": "Law, government, politics and regulation",
    "society": "Culture, history, education, work and society",
    "media": "Games, entertainment, media and art",
    "crypto": "Crypto and blockchain",
    "other": "Anything else",
}
SYSTEM = "You sort Hacker News posts by topic. " + QUESTION + " Pick the one topic that fits best:\n" + \
    "\n".join(f"- {k}: {v}" for k, v in TOPICS.items())


def load_key(*names):
    """The first of these keys set in the environment. Never printed."""
    for name in names:
        if os.environ.get(name):
            return os.environ[name]
    raise SystemExit(f"set one of {names} in the environment")


def story_text(row):
    parts = [f"Title: {row['title']}"]
    if row.get("domain"):
        parts.append(f"Site: {row['domain']}")
    if row.get("text"):
        parts.append(f"Text: {row['text']}")
    return "\n".join(parts)




def anthropic_request(text, model):
    tool = {"name": "answer", "description": "Record the post's topic.",
            "input_schema": {"type": "object", "properties": {"topic": {"type": "string", "enum": list(TOPICS)}},
                             "required": ["topic"]}}
    return {"model": model, "max_tokens": 50, "system": SYSTEM, "tools": [tool],
            "tool_choice": {"type": "tool", "name": "answer"},
            "messages": [{"role": "user", "content": text}]}


def parse_anthropic(content):
    for block in content:
        if getattr(block, "type", None) == "tool_use":
            topic = (getattr(block, "input", None) or {}).get("topic")
            return topic if topic in TOPICS else None
    return None


def zero_shot_request(text, model):
    return {"model": model, "state": text,
            "questions": {"topic": {"type": "choice", "instructions": QUESTION, "criteria": TOPICS}}}


def parse_zero_shot(reply):
    try:
        answer = reply["answers"]["topic"]
        choice, confidence = answer["choice"], float(answer["confidence"])
    except (KeyError, TypeError, ValueError):
        return None
    return (choice, confidence) if choice in TOPICS else None


def zils_case(row):
    return {"question": {"type": "choice", "criteria": TOPICS}, "family": "gateway-copy-hn-topic",
            "id": f"case-{row['id']}", "group_id": f"group-{row['id']}",
            "state": {"decision": QUESTION, "information": {"text": row["text"]}}, "label": row["teacher"]}


def split(rows, n_test, n_train, n_cal, seed):
    """Newest n_test stories are the test set (later than anything trained on); train and
    calibration are a seeded random draw from the older stories."""
    ordered = sorted(rows, key=lambda r: (r["created_at_i"], r["id"]))
    test, older = ordered[-n_test:], ordered[:-n_test]
    pool = random.Random(seed).sample(older, n_train + n_cal)
    return {"train": pool[:n_train], "calibration": pool[n_train:], "test": test}


def pick_cutoff(scored, target):
    """Lowest confidence at which rows at or above it agree with the teacher at least target."""
    best, right = None, 0
    for seen, (confidence, correct) in enumerate(sorted(scored, reverse=True), 1):
        right += correct
        if right / seen >= target:
            best = confidence
    return best


def measure(scored, cutoff):
    kept = [c for conf, c in scored if cutoff is not None and conf >= cutoff]
    return {"agreement": sum(c for _, c in scored) / len(scored),
            "answered": len(kept) / len(scored),
            "agreement_answered": sum(kept) / len(kept) if kept else None}


def paired_diff_ci(a, b, cut_a, cut_b, key, draws=2000, seed=0):
    """95% bootstrap interval of measure(a)[key] - measure(b)[key], resampling test rows in pairs
    (a and b are the same rows in the same order); cutoffs stay fixed from calibration."""
    rng, n, diffs = random.Random(seed), len(a), []
    for _ in range(draws):
        idx = [rng.randrange(n) for _ in range(n)]
        diffs.append(measure([a[i] for i in idx], cut_a)[key] - measure([b[i] for i in idx], cut_b)[key])
    diffs.sort()
    mid = measure(a, cut_a)[key] - measure(b, cut_b)[key]
    return diffs[int(0.025 * draws)], mid, diffs[int(0.975 * draws) - 1]
