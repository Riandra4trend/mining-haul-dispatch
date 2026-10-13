"""Service settings, read once from the environment. Every value has a safe default for local runs.

A ``.env`` file at the repository root fills in variables the environment does not set, so a local
override needs no shell setup; a real environment variable always wins over the file.
"""

from __future__ import annotations

import os
from pathlib import Path

from haul_core.sim.config import Policy
from pydantic import BaseModel, Field

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
ENV_FILE = REPOSITORY_ROOT / ".env"
COMMENT = "#"


def load_env_file(path: Path) -> None:
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        text = line.strip()
        if not text or text.startswith(COMMENT) or "=" not in text:
            continue
        key, _, value = text.partition("=")
        os.environ.setdefault(key.strip(), value.strip())


class Settings(BaseModel):
    service: str = "haul-api"
    live_policy: Policy = Policy.DYNAMIC_FUEL_RAMP
    live_seed: int = 2026
    replay_speed: float = Field(default=20.0, ge=0.0, le=600.0)
    replay_start_min: float = Field(default=255.0, ge=0.0)
    frame_interval_s: float = Field(default=0.5, gt=0.0)
    comparison_replications: int = Field(default=10, ge=2, le=50)
    comparison_seed: int = 2026
    comparison_hours: float | None = None
    data_dir: Path = REPOSITORY_ROOT / "data"
    results_dir: Path = REPOSITORY_ROOT / "docs" / "results"
    web_dist: Path = REPOSITORY_ROOT / "web" / "dist"
    compute_comparison: bool = True

    @classmethod
    def from_env(cls, env_file: Path = ENV_FILE) -> Settings:
        load_env_file(env_file)
        env = os.environ
        values: dict[str, object] = {}
        mapping = {
            "LIVE_POLICY": "live_policy",
            "LIVE_SEED": "live_seed",
            "REPLAY_SPEED": "replay_speed",
            "REPLAY_START_MIN": "replay_start_min",
            "FRAME_INTERVAL_S": "frame_interval_s",
            "COMPARISON_REPLICATIONS": "comparison_replications",
            "COMPARISON_SEED": "comparison_seed",
            "COMPARISON_HOURS": "comparison_hours",
            "DATA_DIR": "data_dir",
            "RESULTS_DIR": "results_dir",
            "WEB_DIST": "web_dist",
        }
        for variable, field in mapping.items():
            if env.get(variable):
                values[field] = env[variable]
        return cls.model_validate(values)
