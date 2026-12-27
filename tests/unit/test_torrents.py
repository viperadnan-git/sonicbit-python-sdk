from datetime import datetime
from pathlib import Path

import pytest
from pytest_httpserver import HTTPServer

from sonicbit import SonicBit
from sonicbit.errors import InvalidResponseError, SonicBitError
from sonicbit.models import PathInfo
from tests.payloads import HASH, SEEDBOX_DETAILS, SEEDBOX_LIST

MAGNET = f"magnet:?xt=urn:btih:{HASH.lower()}"


def test_add_sends_uris_and_returns_them(sb: SonicBit, api: HTTPServer):
    api.expect_request(
        "/api/seedbox/add",
        method="POST",
        json={"urls": [MAGNET], "path": "/Documents", "autoStart": False},
    ).respond_with_json({"ok": True})

    added = sb.torrents.add(
        MAGNET, PathInfo.from_path_key("Documents"), auto_start=False
    )

    assert added == [MAGNET]


def test_add_defaults_to_root_and_auto_start(sb: SonicBit, api: HTTPServer):
    api.expect_request(
        "/api/seedbox/add",
        json={"urls": [MAGNET, MAGNET], "path": "/", "autoStart": True},
    ).respond_with_json({"ok": True})

    assert sb.torrents.add([MAGNET, MAGNET]) == [MAGNET, MAGNET]


def test_add_rejected_batch_raises_with_server_message(sb: SonicBit, api: HTTPServer):
    api.expect_request("/api/seedbox/add").respond_with_json(
        {"ok": False, "msg": "This address can't be used."}
    )

    with pytest.raises(SonicBitError, match="can't be used"):
        sb.torrents.add("not-a-magnet")


def test_add_non_json_raises_invalid_response(sb: SonicBit, api: HTTPServer):
    api.expect_request("/api/seedbox/add").respond_with_data("oops", status=500)

    with pytest.raises(InvalidResponseError):
        sb.torrents.add(MAGNET)


def test_upload_sends_multipart_file(sb: SonicBit, api: HTTPServer, tmp_path: Path):
    torrent = tmp_path / "linux.torrent"
    torrent.write_bytes(b"d4:infod4:name5:linuxee")
    api.expect_request("/api/seedbox/upload", method="POST").respond_with_json(
        {"ok": True}
    )

    assert sb.torrents.upload(str(torrent), auto_start=False) is True

    request, _ = api.log[-1]
    upload = request.files["file"]
    assert upload.filename == "linux.torrent"
    assert upload.read() == b"d4:infod4:name5:linuxee"
    assert request.form.to_dict() == {"path": "/", "autoStart": "0"}


def test_upload_missing_file_raises_before_any_request(sb: SonicBit, api: HTTPServer):
    with pytest.raises(SonicBitError, match="does NOT exist"):
        sb.torrents.upload("/nonexistent.torrent")

    assert all(r.path != "/api/seedbox/upload" for r, _ in api.log)


def test_list_parses_torrents_and_stats(sb: SonicBit, api: HTTPServer):
    api.expect_request("/api/seedbox/list", method="GET").respond_with_json(
        SEEDBOX_LIST
    )

    result = sb.torrents.list()

    torrent = result.torrents[HASH]
    assert torrent.name == "Big Buck Bunny"
    assert torrent.hash == HASH
    assert torrent.size == 512 * 1024**2
    assert torrent.progress == 42
    assert torrent.download_rate == 1024
    assert torrent.peers == 7 and torrent.seeds == 3
    assert torrent.status == ["downloading", "d"]
    assert torrent.is_multi_file is True
    assert torrent.date_added == datetime.fromtimestamp(1797270424)
    assert result.info.downloading == 1
    assert result.info.storage_total == 4294967296
    assert result.info.torrent_max_bytes == 10737418240


def test_list_empty(sb: SonicBit, api: HTTPServer):
    api.expect_request("/api/seedbox/list").respond_with_json(
        {"ok": True, "torrents": [], "stats": None}
    )

    result = sb.torrents.list()

    assert result.torrents == {}
    assert result.info.downloading == 0


def test_list_still_unauthorized_after_relogin_raises(sb: SonicBit, api: HTTPServer):
    api.expect_request("/api/seedbox/list").respond_with_json(
        {"ok": False, "unauthorized": True, "torrents": []}
    )
    api.expect_request("/api/auth/login").respond_with_json({"ok": True})

    with pytest.raises(SonicBitError, match="unauthorized"):
        sb.torrents.list()


def test_list_error_message_raises(sb: SonicBit, api: HTTPServer):
    api.expect_request("/api/seedbox/list").respond_with_json(
        {"msg": "Seedbox offline"}, status=503
    )

    with pytest.raises(SonicBitError, match="Seedbox offline"):
        sb.torrents.list()


def test_details_sends_hash_key_and_parses_files(sb: SonicBit, api: HTTPServer):
    api.expect_request(
        "/api/seedbox/details", method="POST", json={"hash": HASH}
    ).respond_with_json(SEEDBOX_DETAILS)

    details = sb.torrents.details(HASH)

    video, subs = details.files
    assert video.name == "bbb.mp4"
    assert video.path == "bbb.mp4"
    assert video.size == 276134947
    assert video.size_text == "263.38 MB"
    assert video.progress == 42
    assert video.priority_label == "normal"
    assert video.is_skipped is False
    assert video.download_url == "https://dl59.sonicb.it/file/dl2/opaque-bbb"
    assert video.extension == "mp4"
    assert video.index == 0
    assert subs.path == "Subs/English.srt"
    assert subs.is_skipped is True
    assert details.trackers == [{"proto": "UDP", "url": "udp://tracker.example:6969"}]


def test_details_rejected_request_raises_instead_of_empty(
    sb: SonicBit, api: HTTPServer
):
    api.expect_request("/api/seedbox/details").respond_with_json(
        {"ok": False, "files": [], "trackers": []}, status=400
    )

    with pytest.raises(SonicBitError, match="400"):
        sb.torrents.details(HASH)


def test_details_ok_false_raises(sb: SonicBit, api: HTTPServer):
    api.expect_request("/api/seedbox/details").respond_with_json(
        {"ok": False, "msg": "Torrent not found", "files": [], "trackers": []}
    )

    with pytest.raises(SonicBitError, match="Torrent not found"):
        sb.torrents.details(HASH)


def test_details_unresolved_metadata_lists_placeholder(sb: SonicBit, api: HTTPServer):
    """A magnet without peers comes back as a 1-byte <infohash>.meta entry, not an error."""
    api.expect_request("/api/seedbox/details").respond_with_json(
        {
            "ok": True,
            "files": [
                {
                    "name": f"{HASH}.meta",
                    "size": "1 B",
                    "bytes": 1,
                    "pct": 0,
                    "prio": "normal",
                    "type": "doc",
                    "index": 0,
                    "dlUrl": "https://dl59.sonicb.it/file/dl2/opaque-meta",
                    "ext": "meta",
                    "streamable": False,
                    "path": f"{HASH}.meta",
                    "drivePath": f"{HASH}.meta",
                }
            ],
            "trackers": [],
        }
    )

    [placeholder] = sb.torrents.details(HASH).files
    assert placeholder.name == f"{HASH}.meta"
    assert placeholder.size == 1
    assert placeholder.progress == 0


def test_details_legacy_size_keys_still_parse(sb: SonicBit, api: HTTPServer):
    api.expect_request("/api/seedbox/details").respond_with_json(
        {
            "ok": True,
            "files": [
                {
                    "name": "old.bin",
                    "sizeBytes": 123,
                    "pct": 100,
                    "drive_path": "/old.bin",
                }
            ],
            "trackers": [],
        }
    )

    [legacy] = sb.torrents.details(HASH).files
    assert legacy.size == 123
    assert legacy.download_url == "https://files.sonicbit.net/dl/old.bin"


def test_details_human_size_only_is_parsed_from_binary_units(
    sb: SonicBit, api: HTTPServer
):
    api.expect_request("/api/seedbox/details").respond_with_json(
        {
            "ok": True,
            "files": [
                {
                    "name": "x.bin",
                    "size": "39.06 KB",
                    "pct": 100,
                    "dlUrl": "https://dl/x",
                }
            ],
            "trackers": [],
        }
    )

    [file] = sb.torrents.details(HASH).files
    # Human sizes are rounded on the wire ("39.06 KB" for 40000 bytes): approximate by design,
    # which is why every caller should rely on the exact "bytes" key when present.
    assert file.size == 39997


def test_details_unexpected_payload_raises(sb: SonicBit, api: HTTPServer):
    api.expect_request("/api/seedbox/details").respond_with_json({"ok": True})

    with pytest.raises(SonicBitError, match="Unexpected"):
        sb.torrents.details(HASH)


def test_delete_sends_hashes(sb: SonicBit, api: HTTPServer):
    api.expect_request(
        "/api/seedbox/control",
        method="POST",
        json={"action": "delete", "hashes": [HASH], "withFile": True},
    ).respond_with_json({"ok": True})

    assert sb.torrents.delete(HASH, with_file=True) == [HASH]


@pytest.mark.parametrize(
    ("body", "match"),
    [({"msg": "Not allowed"}, "Not allowed"), ({"ok": False}, "Failed to delete")],
)
def test_delete_failures_raise(sb: SonicBit, api: HTTPServer, body, match):
    api.expect_request("/api/seedbox/control").respond_with_json(body)

    with pytest.raises(SonicBitError, match=match):
        sb.torrents.delete(HASH)
