from __future__ import annotations

import pytest
from api_fixtures import make_app
from fastapi.testclient import TestClient
from haul_api.live.replay import ReplayClock
from haul_api.settings import Settings


def test_replay_clock_advances_at_speed_and_loops():
    wall = [100.0]
    clock = ReplayClock(start_min=600.0, speed=60.0, length_min=720.0, now=lambda: wall[0])
    assert clock.minute() == pytest.approx(600.0)
    wall[0] += 1.0
    assert clock.minute() == pytest.approx(601.0)
    wall[0] += 130.0
    assert clock.minute() == pytest.approx(1.0 + (600.0 - 1.0 + 131.0) % 719.0)
    assert 1.0 <= clock.minute() < 720.0


def test_settings_read_the_environment(monkeypatch):
    monkeypatch.setenv("REPLAY_SPEED", "45")
    monkeypatch.setenv("LIVE_POLICY", "dynamic")
    settings = Settings.from_env()
    assert settings.replay_speed == 45.0
    assert settings.live_policy.value == "dynamic"


def test_a_local_env_file_fills_gaps_but_never_overrides(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text("# local overrides\nREPLAY_SPEED=30\nLIVE_SEED=7\nnot a pair\n", encoding="utf-8")
    monkeypatch.delenv("REPLAY_SPEED", raising=False)
    monkeypatch.setenv("LIVE_SEED", "11")
    settings = Settings.from_env(env_file)
    assert settings.replay_speed == 30.0
    assert settings.live_seed == 11


def test_built_web_app_is_served_with_api_paths_kept_apart(tmp_path):
    (tmp_path / "assets").mkdir()
    (tmp_path / "index.html").write_text("<!doctype html><title>Haul Dispatch</title>", encoding="utf-8")
    (tmp_path / "assets" / "app.js").write_text("export {};", encoding="utf-8")
    with TestClient(make_app(web_dist=tmp_path)) as client:
        assert "Haul Dispatch" in client.get("/").text
        assert "Haul Dispatch" in client.get("/decisions").text
        assert client.get("/assets/app.js").status_code == 200
        assert client.get("/api/unknown").json()["error"]["code"] == "not_found"
