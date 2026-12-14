from datetime import datetime, timezone

import pytest
from pytest_httpserver import HTTPServer

from sonicbit import SonicBit
from sonicbit.errors import InvalidResponseError, SonicBitError
from sonicbit.models import PathInfo
from tests.payloads import REMOTE_TASK
from tests.payloads import REMOTE_URL as URL


def test_add_posts_to_seedbox_remote_download(sb: SonicBit, api: HTTPServer):
    api.expect_request(
        "/api/seedbox/remote-download",
        method="POST",
        json={"urls": [URL], "path": "/Documents"},
    ).respond_with_json({"ok": True})

    assert sb.remote_downloads.add(URL, PathInfo.from_path_key("Documents")) is True


def test_add_rejected_raises_with_message(sb: SonicBit, api: HTTPServer):
    api.expect_request("/api/seedbox/remote-download").respond_with_json(
        {"ok": False, "msg": "Quota exceeded"}
    )

    with pytest.raises(SonicBitError, match="Quota exceeded"):
        sb.remote_downloads.add(URL)


def test_add_html_error_page_raises_invalid_response(sb: SonicBit, api: HTTPServer):
    api.expect_request("/api/seedbox/remote-download").respond_with_data(
        "<!DOCTYPE html>", status=404, content_type="text/html"
    )

    with pytest.raises(InvalidResponseError, match="404"):
        sb.remote_downloads.add(URL)


def test_list_maps_task_fields(sb: SonicBit, api: HTTPServer):
    api.expect_request("/api/remote-download/list", method="GET").respond_with_json(
        {"tasks": [REMOTE_TASK]}
    )

    [task] = sb.remote_downloads.list().tasks

    assert task.id == 182099
    assert task.name == "pg84.txt"
    assert task.url == URL
    assert task.progress == 100
    assert task.status == "completed"
    assert task.created_at == datetime.fromtimestamp(1797272892, tz=timezone.utc)


@pytest.mark.parametrize(
    ("overrides", "status"),
    [
        ({"error": "404 Not Found", "pct": 10}, "error"),
        ({"queued": True, "pct": 0}, "queued"),
        ({"pct": 55}, "downloading"),
        ({"pct": 100}, "completed"),
    ],
)
def test_list_derives_status(sb: SonicBit, api: HTTPServer, overrides, status):
    api.expect_request("/api/remote-download/list").respond_with_json(
        {"tasks": [{**REMOTE_TASK, **overrides}]}
    )

    assert sb.remote_downloads.list().tasks[0].status == status


def test_list_tolerates_missing_optional_fields(sb: SonicBit, api: HTTPServer):
    api.expect_request("/api/remote-download/list").respond_with_json(
        {"tasks": [{"id": "1"}]}
    )

    [task] = sb.remote_downloads.list().tasks

    assert (task.url, task.created_at, task.progress) == ("", None, 0)


def test_list_error_message_raises(sb: SonicBit, api: HTTPServer):
    api.expect_request("/api/remote-download/list").respond_with_json(
        {"msg": "Unavailable"}
    )

    with pytest.raises(SonicBitError, match="Unavailable"):
        sb.remote_downloads.list()


def test_delete_sends_task_id(sb: SonicBit, api: HTTPServer):
    api.expect_request(
        "/api/remote-download/delete", method="POST", json={"task_id": 182099}
    ).respond_with_json({"success": True})

    assert sb.remote_downloads.delete(182099) is True


def test_delete_unknown_task_raises(sb: SonicBit, api: HTTPServer):
    api.expect_request("/api/remote-download/delete").respond_with_json(
        {"success": False, "msg": "Task not found."}
    )

    with pytest.raises(SonicBitError, match="Task not found"):
        sb.remote_downloads.delete(1)
