"""Pick the 4,000 stories: newest 1,000 = test, 2,400 train + 600 calibration drawn (seed 0) from older ones."""
import json
import common

stories = [json.loads(l) for l in open("stories.jsonl")]
parts = common.split(stories, n_test=1000, n_train=2400, n_cal=600, seed=0)
with open("rows.jsonl", "w") as f:
    for name, part in parts.items():
        for r in part:
            f.write(json.dumps({"id": r["id"], "split": name, "created_at_i": r["created_at_i"],
                                "text": common.story_text(r)}) + "\n")
        print(name, len(part))
