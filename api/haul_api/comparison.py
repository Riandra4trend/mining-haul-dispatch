"""Policy comparison results: loaded from a cache file, or computed once in a background thread."""

from __future__ import annotations

import json
import logging
import threading
from collections.abc import Callable
from enum import StrEnum
from pathlib import Path
from typing import Any

log = logging.getLogger("haul.api.comparison")

Compute = Callable[[Callable[[int, int], None]], dict[str, Any]]


class ComparisonStatus(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    READY = "ready"
    FAILED = "failed"


class ComparisonSource(StrEnum):
    CACHE = "cache"
    PUBLISHED = "published"
    COMPUTED = "computed"


def read_json_file(path: Path | None) -> dict[str, Any] | None:
    if path is None or not path.exists():
        return None
    try:
        loaded: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        log.warning("comparison file unreadable, ignoring it", extra={"file": path.name}, exc_info=True)
        return None
    return loaded


class ComparisonStore:
    """The comparison from the local cache, else the snapshot published in docs/results, else computed once."""

    def __init__(self, compute: Compute, cache: Path | None, published: Path | None = None) -> None:
        self._compute = compute
        self._cache = cache
        self._lock = threading.Lock()
        self.status = ComparisonStatus.PENDING
        self.source: ComparisonSource | None = None
        self.done = 0
        self.total = 0
        self.result: dict[str, Any] | None = None
        for path, source in ((cache, ComparisonSource.CACHE), (published, ComparisonSource.PUBLISHED)):
            loaded = read_json_file(path)
            if loaded is not None:
                self.result, self.status, self.source = loaded, ComparisonStatus.READY, source
                break

    def _progress(self, done: int, total: int) -> None:
        with self._lock:
            self.done, self.total = done, total

    def run_now(self) -> None:
        with self._lock:
            if self.status in (ComparisonStatus.RUNNING, ComparisonStatus.READY):
                return
            self.status = ComparisonStatus.RUNNING
        try:
            result = self._compute(self._progress)
        except Exception:
            log.exception("comparison failed")
            with self._lock:
                self.status = ComparisonStatus.FAILED
            return
        if self._cache is not None:
            self._cache.parent.mkdir(parents=True, exist_ok=True)
            self._cache.write_text(json.dumps(result), encoding="utf-8")
        with self._lock:
            self.result, self.status, self.source = result, ComparisonStatus.READY, ComparisonSource.COMPUTED
        log.info("comparison ready", extra={"replications": result.get("replications")})

    def start(self) -> None:
        if self.status == ComparisonStatus.PENDING:
            threading.Thread(target=self.run_now, name="comparison", daemon=True).start()

    def view(self) -> dict[str, Any]:
        with self._lock:
            return {
                "status": self.status.value,
                "source": None if self.source is None else self.source.value,
                "progress": {"done": self.done, "total": self.total},
                "result": self.result,
            }
