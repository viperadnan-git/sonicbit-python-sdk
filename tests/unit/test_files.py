from datetime import datetime

import pytest
from pytest_httpserver import HTTPServer

from sonicbit import SonicBit
from sonicbit.errors import InvalidResponseError, SonicBitError
from sonicbit.models import PathInfo
from tests.payloads import DRIVE_ROOT, drive_entry


def test_list_root_sends_empty_path_info(sb: SonicBit, api: HTTPServer):
    api.expect_request(
        "/api/drive/list", method="POST", json={"pathInfo": []}
    ).respond_with_json(DRIVE_ROOT)

    items = sb.files.list().items

    assert [f.name for f in items] == ["Photos", "Documents", "book.txt"]
    book = items[2]
    assert book.is_directory is False
    assert book.size == 448821
    assert book.download_url == "https://files.sonicbit.net/dl/book.txt"
    assert book.path_info.path == "/book.txt"
    assert book.date_modified == datetime.fromtimestamp(1797270424)


def test_list_subfolder_sends_its_path_info(sb: SonicBit, api: HTTPServer):
    api.expect_request(
        "/api/drive/list", json={"pathInfo": [{"key": "Photos", "name": "Photos"}]}
    ).respond_with_json(
        {"success": True, "result": [drive_entry("cat.jpg", is_dir=False)]}
    )
    photos = PathInfo.from_list([{"key": "Photos", "name": "Photos"}])

    assert [f.name for f in sb.files.list(photos).items] == ["cat.jpg"]


@pytest.mark.parametrize(
    ("status", "body", "match"),
    [
        (200, {"msg": "Drive unavailable"}, "Drive unavailable"),
        (200, {"success": False, "errorId": 7}, "Failed to list files"),
        (500, {"error": "boom"}, "HTTP 500"),
    ],
)
def test_list_failures_raise(sb: SonicBit, api: HTTPServer, status, body, match):
    api.expect_request("/api/drive/list").respond_with_json(body, status=status)

    with pytest.raises(SonicBitError, match=match):
        sb.files.list()


def test_list_non_json_raises_invalid_response(sb: SonicBit, api: HTTPServer):
    api.expect_request("/api/drive/list").respond_with_data("<html/>", status=502)

    with pytest.raises(InvalidResponseError):
        sb.files.list()


def test_delete_file_sends_inode_and_type(sb: SonicBit, api: HTTPServer):
    api.expect_request("/api/drive/list").respond_with_json(DRIVE_ROOT)
    api.expect_request(
        "/api/drive/delete",
        method="POST",
        json={
            "items": [
                {
                    "pathInfo": [{"key": "book.txt", "name": "book.txt"}],
                    "isDirectory": False,
                    "in": 3,
                }
            ]
        },
    ).respond_with_json({"success": True})
    book = sb.files.list().items[2]

    assert sb.files.delete(book) is True


def test_delete_by_path_info(sb: SonicBit, api: HTTPServer):
    api.expect_request(
        "/api/drive/delete",
        json={
            "items": [
                {"pathInfo": [{"key": "Old", "name": "Old"}], "isDirectory": True}
            ]
        },
    ).respond_with_json({"success": True})

    assert sb.files.delete(PathInfo.from_path_key("Old"), is_directory=True) is True


def test_delete_reports_failure(sb: SonicBit, api: HTTPServer):
    api.expect_request("/api/drive/delete").respond_with_json({"success": False})

    assert sb.files.delete(PathInfo.from_path_key("Old")) is False
