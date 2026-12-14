"""Checks against the live API. Every test cleans up what it creates.

``storage.clear()`` is not exercised: it also deletes the account's default
folders. Run with: ``uv run pytest -m integration``
"""

import hashlib
import time
from collections.abc import Callable
from pathlib import Path
from typing import TypeVar

import pytest

from sonicbit import SonicBit
from sonicbit.errors import AuthError, SonicBitError
from sonicbit.models import File, PathInfo

pytestmark = pytest.mark.integration

T = TypeVar("T")

MAGNET_HASH = "dd8255ecdc7ca55fb0bbf81323d87062db1f6d1c"  # Big Buck Bunny (CC BY)
MAGNET = f"magnet:?xt=urn:btih:{MAGNET_HASH}&dn=Big+Buck+Bunny"
REMOTE_URL = "https://www.gutenberg.org/cache/epub/84/pg84.txt"  # public domain


def wait_for(probe: Callable[[], T | None], timeout: float = 60) -> T:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if (result := probe()) is not None:
            return result
        time.sleep(2)
    raise AssertionError(f"timed out after {timeout}s")


def listed_hashes(sb: SonicBit) -> set[str]:
    return {h.lower() for h in sb.torrents.list().torrents}


def bencode(value) -> bytes:
    if isinstance(value, int):
        return b"i%de" % value
    if isinstance(value, bytes):
        return b"%d:%s" % (len(value), value)
    if isinstance(value, str):
        return bencode(value.encode())
    if isinstance(value, list):
        return b"l" + b"".join(bencode(v) for v in value) + b"e"
    items = sorted(value.items())
    return b"d" + b"".join(bencode(k) + bencode(v) for k, v in items) + b"e"


def test_static_login(credentials):
    assert SonicBit.login(*credentials).ok is True


def test_wrong_password_is_rejected(credentials):
    email, password = credentials
    with pytest.raises(AuthError):
        SonicBit.login(email, password + "-wrong")


def test_storage_details(sb: SonicBit):
    details = sb.storage.details()

    assert details.total_bytes > 0
    assert 0 <= details.used_bytes <= details.total_bytes


def test_files_list_root_and_subfolder_differ(sb: SonicBit):
    root = sb.files.list().items
    folder = next((f for f in root if f.is_directory), None)
    if folder is None:
        pytest.skip("account drive has no folders")

    sub = sb.files.list(folder.path_info).items

    assert [f.name for f in sub] != [f.name for f in root]


def test_remote_download_lands_in_folder_then_cleans_up(sb: SonicBit):
    root = sb.files.list().items
    folder = next((f for f in root if f.is_directory), None)
    target = folder.path_info if folder else PathInfo.root()

    assert sb.remote_downloads.add(REMOTE_URL, target)
    task = wait_for(
        lambda: next(
            (t for t in sb.remote_downloads.list().tasks if t.url == REMOTE_URL), None
        )
    )
    try:
        assert task.created_at is not None

        def downloaded() -> File | None:
            items = sb.files.list(target).items
            return next((f for f in items if f.name == "pg84.txt"), None)

        file = wait_for(downloaded, timeout=120)
        assert file.size > 0
        assert sb.files.delete(file)
        assert downloaded() is None
    finally:
        if any(t.id == task.id for t in sb.remote_downloads.list().tasks):
            sb.remote_downloads.delete(task.id)


def test_torrent_magnet_lifecycle(sb: SonicBit):
    if MAGNET_HASH in listed_hashes(sb):
        pytest.skip("test torrent already present on the account")

    assert sb.torrents.add(MAGNET, auto_start=False) == [MAGNET]
    try:
        wait_for(lambda: True if MAGNET_HASH in listed_hashes(sb) else None)
        assert isinstance(sb.torrents.details(MAGNET_HASH).files, list)
    finally:
        sb.torrents.delete(MAGNET_HASH, with_file=True)

    wait_for(lambda: True if MAGNET_HASH not in listed_hashes(sb) else None)


def test_torrent_file_upload(sb: SonicBit, tmp_path: Path):
    content = b"sonicbit integration test\n"
    info = {
        "name": "sonicbit-test.txt",
        "length": len(content),
        "piece length": 16384,
        "pieces": hashlib.sha1(content).digest(),
    }
    info_hash = hashlib.sha1(bencode(info)).hexdigest()
    torrent = tmp_path / "sonicbit-test.torrent"
    torrent.write_bytes(bencode({"info": info}))

    assert sb.torrents.upload(str(torrent), auto_start=False) is True
    try:
        wait_for(lambda: True if info_hash in listed_hashes(sb) else None)
    finally:
        sb.torrents.delete(info_hash, with_file=True)

    wait_for(lambda: True if info_hash not in listed_hashes(sb) else None)


def test_invalid_torrent_uri_is_rejected(sb: SonicBit):
    with pytest.raises(SonicBitError):
        sb.torrents.add("not-a-magnet")


def test_session_loss_relogs_in_transparently(credentials):
    sb = SonicBit(*credentials)
    sb.session.cookies.clear()

    assert sb.storage.details().total_bytes > 0
