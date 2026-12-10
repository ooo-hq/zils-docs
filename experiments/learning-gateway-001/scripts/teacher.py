"""Ask Claude Haiku 5.5 the topic question for every row, the way an app would. Rerun-safe."""
import json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import anthropic
import common

MODEL, OUT = "claude-haiku-5-5", Path("teacher.jsonl")
limit = int(sys.argv[1]) if len(sys.argv) > 1 else None
client = anthropic.Anthropic(api_key=common.load_key("ANTHROPIC_API_KEY"), max_retries=4)
rows = [json.loads(l) for l in open("rows.jsonl")][:limit]
done = {json.loads(l)["id"] for l in open(OUT)} if OUT.exists() else set()


def ask(row):
    if row["id"] in done:
        return None
    try:
        reply = client.messages.create(**common.anthropic_request(row["text"], MODEL))
        u = reply.usage
        return {**row, "teacher": common.parse_anthropic(reply.content),
                "input_tokens": u.input_tokens, "output_tokens": u.output_tokens}
    except Exception as e:
        return {**row, "teacher": None, "error": f"{type(e).__name__}: {str(e)[:200]}"}


ok = bad = 0
with open(OUT, "a") as f, ThreadPoolExecutor(16) as pool:
    for r in pool.map(ask, rows):
        if r is None:
            continue
        if r["teacher"] is None:
            bad += 1; print("no answer:", r.get("error", "not a topic"), file=sys.stderr); continue
        f.write(json.dumps(r) + "\n"); f.flush(); ok += 1
print(f"{ok} answered, {bad} without answer, {len(done)} already there")
