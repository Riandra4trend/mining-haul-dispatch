from __future__ import annotations

import json
import logging

from haul_core.logs import REQUEST_ID, JsonLineFormatter, redact_text, redact_value
from haul_core.version import app_version, package_version


def format_record(message: str, **extra: object) -> dict[str, object]:
    record = logging.LogRecord("haul.test", logging.INFO, __file__, 1, message, None, None)
    record.__dict__.update(extra)
    return json.loads(JsonLineFormatter("core", "test").format(record))


def test_a_log_line_is_one_json_object_with_service_and_version():
    line = format_record("plan solved", total_tph=6900.0)
    assert line["service"] == "core"
    assert line["version"] == app_version()
    assert line["msg"] == "plan solved"
    assert line["total_tph"] == 6900.0


def test_request_id_rides_along_when_set():
    token = REQUEST_ID.set("req-123")
    try:
        assert format_record("hello")["request_id"] == "req-123"
    finally:
        REQUEST_ID.reset(token)


def test_secrets_and_personal_data_are_redacted():
    line = format_record("contact budi@example.test or 081234567890", api_key="abc", password="x")
    assert "example.test" not in str(line["msg"])
    assert "081234567890" not in str(line["msg"])
    assert line["api_key"] == "***"
    assert line["password"] == "***"
    assert redact_text("Authorization: Bearer abc.def") == "Authorization: Bearer ***"
    assert redact_value({"nested": {"token": "t"}}) == {"nested": {"token": "***"}}


def test_version_comes_from_the_root_package_json(tmp_path):
    assert app_version() == "0.1.0"
    broken = tmp_path / "package.json"
    broken.write_text("{not json", encoding="utf-8")
    assert package_version(broken) is None
