"""Fetch Hacker News stories posted 25 Nov - 8 Dec 2026 (UTC) from the public Algolia API.

Posted within two weeks before the test, so no model is likely to have seen them in pretraining. Writes stories.jsonl: id, created_at_i, title, url domain, text (first 1,500 chars).
"""
import html, json, re, sys, time, urllib.parse, urllib.request
from pathlib import Path

START = 1795564800  # 2026-11-25 00:00 UTC
END = 1796774400    # 2026-12-09 00:00 UTC
OUT = Path(__file__).with_name("stories.jsonl")
API = "https://hn.algolia.com/api/v1/search_by_date"


def get(params):
    req = urllib.request.Request(API + "?" + urllib.parse.urlencode(params), headers={"User-Agent": "research-script"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def clean(text):
    text = re.sub(r"<[^>]+>", " ", html.unescape(text or ""))
    return re.sub(r"\s+", " ", text).strip()[:1500]


def main():
    seen, rows, hi = set(), [], END
    while hi > START:
        page = get({"tags": "story", "hitsPerPage": 1000,
                    "numericFilters": f"created_at_i>={START},created_at_i<{hi},points>=3"})
        hits = page["hits"]
        if not hits:
            break
        for h in hits:
            if h["objectID"] in seen or not h.get("title"):
                continue
            seen.add(h["objectID"])
            dom = urllib.parse.urlparse(h.get("url") or "").netloc.removeprefix("www.")
            rows.append({"id": h["objectID"], "created_at_i": h["created_at_i"], "title": h["title"],
                         "domain": dom, "text": clean(h.get("story_text"))})
        hi = min(h["created_at_i"] for h in hits)
        print(len(rows), time.strftime("%Y-%m-%d %H:%M", time.gmtime(hi)), file=sys.stderr)
        time.sleep(0.5)
    rows.sort(key=lambda r: (r["created_at_i"], r["id"]))
    OUT.write_text("".join(json.dumps(r) + "\n" for r in rows))
    print(len(rows), "stories")


if __name__ == "__main__":
    main()
