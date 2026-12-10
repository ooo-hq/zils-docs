"""Tests for the request builders, parsers, split rule and analysis. Run: python3 -m pytest -q"""
import json

import common


def test_story_text_has_title_site_and_text():
    row = {"title": "Show HN: X", "domain": "x.dev", "text": "Hello"}
    assert common.story_text(row) == "Title: Show HN: X\nSite: x.dev\nText: Hello"
    assert common.story_text({"title": "T", "domain": "", "text": ""}) == "Title: T"


def test_twelve_topics():
    assert len(common.TOPICS) == 12 and "other" in common.TOPICS


def test_zero_shot_request_and_reply():
    body = common.zero_shot_request("Title: T", "m")
    q = body["questions"]["topic"]
    assert body["state"] == "Title: T" and q["type"] == "choice"
    assert q["instructions"] == common.QUESTION and list(q["criteria"]) == list(common.TOPICS)
    reply = {"answers": {"topic": {"choice": "ai", "confidence": 0.8}}}
    assert common.parse_zero_shot(reply) == ("ai", 0.8)
    assert common.parse_zero_shot({"answers": {"topic": {"choice": "cooking", "confidence": 0.9}}}) is None


def test_zils_case_matches_training_format():
    case = common.zils_case({"id": "9", "text": "Title: T", "teacher": "ai"})
    assert case["question"] == {"type": "choice", "criteria": common.TOPICS}
    assert case["state"] == {"decision": common.QUESTION, "information": {"text": "Title: T"}}
    assert case["label"] == "ai" and case["id"] == "case-9" and case["group_id"] == "group-9"


def test_split_newest_are_test_and_rest_sampled():
    rows = [{"id": str(i), "created_at_i": i} for i in range(100)]
    parts = common.split(rows, n_test=10, n_train=24, n_cal=6, seed=0)
    assert [r["id"] for r in parts["test"]] == [str(i) for i in range(90, 100)]
    assert len(parts["train"]) == 24 and len(parts["calibration"]) == 6
    pool = {r["id"] for r in parts["train"] + parts["calibration"]}
    assert len(pool) == 30 and all(int(i) < 90 for i in pool)
    assert parts == common.split(rows, n_test=10, n_train=24, n_cal=6, seed=0)


def test_cutoff_and_measure():
    cal = [(0.9, True), (0.8, True), (0.7, False), (0.6, True)]
    assert common.pick_cutoff(cal, 0.99) == 0.8
    assert common.pick_cutoff([(0.9, False)], 0.99) is None
    m = common.measure([(0.95, True), (0.85, False), (0.5, True)], 0.8)
    assert m == {"agreement": 2 / 3, "answered": 2 / 3, "agreement_answered": 0.5}
    assert common.measure([(0.5, True)], None)["answered"] == 0


def test_paired_bootstrap_difference_is_zero_for_identical_arms():
    a = [(0.9, True), (0.5, False)] * 50
    lo, mid, hi = common.paired_diff_ci(a, a, 0.8, 0.8, "answered", draws=200, seed=1)
    assert lo == mid == hi == 0


def test_paired_bootstrap_sees_a_clear_gap():
    a = [(0.9, True)] * 100
    b = [(0.5, True)] * 100
    lo, mid, hi = common.paired_diff_ci(a, b, 0.8, 0.8, "answered", draws=200, seed=1)
    assert lo == mid == hi == 1.0


def test_anthropic_request_forces_one_enum_tool():
    body = common.anthropic_request("Title: T", "claude-haiku-5-5")
    tool = body["tools"][0]
    assert body["tool_choice"] == {"type": "tool", "name": tool["name"]}
    assert tool["input_schema"]["properties"]["topic"]["enum"] == list(common.TOPICS)
    assert body["system"] == common.SYSTEM and body["messages"] == [{"role": "user", "content": "Title: T"}]


def test_anthropic_reply_parsing():
    block = type("B", (), {"type": "tool_use", "input": {"topic": "ai"}})()
    assert common.parse_anthropic([block]) == "ai"
    bad = type("B", (), {"type": "tool_use", "input": {"topic": "cooking"}})()
    assert common.parse_anthropic([bad]) is None
    assert common.parse_anthropic([]) is None


def test_load_key_prefers_environment(monkeypatch):
    monkeypatch.setenv("SOME_TEST_KEY", "abc")
    assert common.load_key("SOME_TEST_KEY") == "abc"
