from __future__ import annotations

import json

from haul_api.comparison import ComparisonStore


def fake_compute(progress):
    progress(1, 1)
    return {"synthetic": True, "replications": 2}


def test_the_local_cache_wins_over_the_published_snapshot(tmp_path):
    cache, published = tmp_path / "cache.json", tmp_path / "published.json"
    cache.write_text(json.dumps({"from": "cache"}), encoding="utf-8")
    published.write_text(json.dumps({"from": "published"}), encoding="utf-8")
    view = ComparisonStore(fake_compute, cache, published).view()
    assert (view["status"], view["source"], view["result"]) == ("ready", "cache", {"from": "cache"})


def test_the_published_snapshot_is_served_without_computing(tmp_path):
    published = tmp_path / "published.json"
    published.write_text(json.dumps({"from": "published"}), encoding="utf-8")
    store = ComparisonStore(fake_compute, tmp_path / "missing.json", published)
    assert store.view()["source"] == "published"
    store.run_now()
    assert store.view()["result"] == {"from": "published"}


def test_without_files_the_comparison_is_computed_once_and_cached(tmp_path):
    cache = tmp_path / "data" / "cache.json"
    store = ComparisonStore(fake_compute, cache, tmp_path / "missing.json")
    assert store.view()["status"] == "pending"
    store.run_now()
    view = store.view()
    assert (view["status"], view["source"], view["progress"]) == ("ready", "computed", {"done": 1, "total": 1})
    assert json.loads(cache.read_text(encoding="utf-8")) == {"synthetic": True, "replications": 2}


def test_an_unreadable_file_is_ignored(tmp_path):
    broken = tmp_path / "broken.json"
    broken.write_text("{not json", encoding="utf-8")
    assert ComparisonStore(fake_compute, broken, None).view()["status"] == "pending"
