from pathlib import Path

import pytest
from pytest_httpserver import HTTPServer

from sonicbit import SonicBit
from sonicbit.errors import SonicBitError
from tests.unit.helpers import requests_to

BODY = bytes(range(256)) * 300  # 76800 bytes, three 1 MiB-free chunks of ~25 KiB each


def test_stream_follows_redirect_with_cookies_and_yields_chunks(
    sb: SonicBit, api: HTTPServer
):
    api.expect_request("/dl/opaque").respond_with_data(
        "", status=302, headers={"Location": "/dl/real"}
    )
    api.expect_request("/dl/real").respond_with_data(BODY)

    with sb.downloads.stream(api.url_for("/dl/opaque"), chunk_size=1024) as chunks:
        data = b"".join(chunks)

    assert data == BODY
    # The session cookie rode along on the redirect hop and the file hop.
    for request, _ in api.log:
        if request.path in ("/dl/opaque", "/dl/real"):
            assert "sb_jwt=token1" in request.headers.get("Cookie", "")


def test_stream_closes_response_when_consumer_raises(sb: SonicBit, api: HTTPServer):
    api.expect_request("/dl/file").respond_with_data(BODY)

    with (
        pytest.raises(RuntimeError),
        sb.downloads.stream(api.url_for("/dl/file")) as chunks,
    ):
        next(chunks)
        raise RuntimeError("consumer failed")


def test_stream_http_error_raises_before_any_chunk(sb: SonicBit, api: HTTPServer):
    api.expect_request("/dl/missing").respond_with_data(
        "<!DOCTYPE html><title>404</title>", status=404
    )

    with (
        pytest.raises(SonicBitError, match="404"),
        sb.downloads.stream(api.url_for("/dl/missing")) as chunks,
    ):
        list(chunks)


def test_stream_handles_redirect_to_error_page(sb: SonicBit, api: HTTPServer):
    """SonicBit sends dlUrl for a not-yet-downloaded file to its 404 page."""
    api.expect_request("/dl/opaque").respond_with_data(
        "", status=302, headers={"Location": "/404"}
    )
    api.expect_request("/404").respond_with_data("<html>404</html>", status=404)

    with pytest.raises(SonicBitError, match="HTTP 404"):
        with sb.downloads.stream(api.url_for("/dl/opaque")) as chunks:
            list(chunks)


def test_open_returns_raw_streaming_response(sb: SonicBit, api: HTTPServer):
    api.expect_request("/dl/file").respond_with_data(BODY)

    response = sb.downloads.open(api.url_for("/dl/file"))
    try:
        assert response.status_code == 200
        assert b"".join(response.iter_content(chunk_size=4096)) == BODY
    finally:
        response.close()

    assert requests_to(api, "/dl/file") == 1


def test_stream_to_file_round_trip(sb: SonicBit, api: HTTPServer, tmp_path: Path):
    """The usage the Home Assistant integration relies on: chunks straight to disk."""
    api.expect_request("/dl/file").respond_with_data(BODY)

    target = tmp_path / "movie.part"
    with (
        sb.downloads.stream(api.url_for("/dl/file")) as chunks,
        target.open("wb") as fh,
    ):
        for chunk in chunks:
            fh.write(chunk)

    assert target.read_bytes() == BODY
