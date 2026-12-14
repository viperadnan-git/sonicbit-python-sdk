import pytest
from pytest_httpserver import HTTPServer

from sonicbit import SonicBit
from sonicbit.errors import SonicBitError
from tests.payloads import STORAGE_DETAILS


def test_details_parses_usage(sb: SonicBit, api: HTTPServer):
    api.expect_request("/api/storage/details", method="GET").respond_with_json(
        STORAGE_DETAILS
    )

    details = sb.storage.details()

    assert details.used_bytes == 1073741824
    assert details.total_bytes == 4294967296
    assert details.percent == 25.0
    assert details.stats == {"files": 1, "directories": 5, "remoteDrives": 0}
    assert details.size_byte_total == details.used_bytes
    assert details.size_byte_limit == details.total_bytes


def test_details_tolerates_null_fields(sb: SonicBit, api: HTTPServer):
    api.expect_request("/api/storage/details").respond_with_json(
        {"usedBytes": None, "totalBytes": 0, "stats": None, "breakdown": None}
    )

    details = sb.storage.details()

    assert (details.used_bytes, details.percent, details.stats, details.breakdown) == (
        0,
        0.0,
        {},
        [],
    )


def test_details_error_message_raises(sb: SonicBit, api: HTTPServer):
    api.expect_request("/api/storage/details").respond_with_json({"msg": "Nope"})

    with pytest.raises(SonicBitError, match="Nope"):
        sb.storage.details()


def test_details_proxy_failure_raises_instead_of_zeros(sb: SonicBit, api: HTTPServer):
    api.expect_request("/api/storage/details").respond_with_json(
        {"error": "proxy_failed"}, status=502
    )

    with pytest.raises(SonicBitError, match="proxy_failed.*502"):
        sb.storage.details()


def test_clear(sb: SonicBit, api: HTTPServer):
    api.expect_request("/api/drive/clear", method="POST").respond_with_json(
        {"ok": True}
    )

    assert sb.storage.clear() is True


def test_clear_error_message_raises(sb: SonicBit, api: HTTPServer):
    api.expect_request("/api/drive/clear").respond_with_json({"msg": "Busy"})

    with pytest.raises(SonicBitError, match="Busy"):
        sb.storage.clear()
