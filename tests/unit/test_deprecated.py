from unittest.mock import Mock

import pytest

from sonicbit import SonicBit
from sonicbit.models import PathInfo

ROOT = PathInfo.root()

# (deprecated name, args, resource, method, expected forwarded args)
ALIASES = [
    ("add_torrent", ("uri",), "torrents", "add", ("uri", None, True)),
    ("add_torrent_file", ("f",), "torrents", "upload", ("f", None, True)),
    ("list_torrents", (), "torrents", "list", ()),
    ("get_torrent_details", ("h",), "torrents", "details", ("h",)),
    ("delete_torrent", ("h", True), "torrents", "delete", ("h", True)),
    ("list_files", (ROOT,), "files", "list", (ROOT,)),
    ("delete_file", (ROOT, True), "files", "delete", (ROOT, True)),
    ("add_remote_download", ("u",), "remote_downloads", "add", ("u", None)),
    ("list_remote_downloads", (), "remote_downloads", "list", ()),
    ("delete_remote_download", (7,), "remote_downloads", "delete", (7,)),
    ("get_storage_details", (), "storage", "details", ()),
    ("clear_storage", (), "storage", "clear", ()),
]


@pytest.fixture
def offline_sb() -> SonicBit:
    """A client with mocked resources, so aliases are checked without HTTP."""
    sb = SonicBit.__new__(SonicBit)
    for resource in ("torrents", "files", "remote_downloads", "storage"):
        setattr(sb, resource, Mock())
    return sb


@pytest.mark.parametrize(("name", "args", "resource", "method", "forwarded"), ALIASES)
def test_alias_warns_and_forwards(offline_sb, name, args, resource, method, forwarded):
    target = getattr(getattr(offline_sb, resource), method)

    with pytest.warns(DeprecationWarning, match=rf"sb\.{resource}\.{method}\(\)"):
        result = getattr(offline_sb, name)(*args)

    target.assert_called_once_with(*forwarded)
    assert result is target.return_value


@pytest.mark.parametrize("name", [alias[0] for alias in ALIASES])
def test_alias_is_marked_for_type_checkers_and_removal(name):
    message = getattr(SonicBit, name).__deprecated__

    assert "removed in the next major release" in message


def test_delete_torrent_keeps_old_keyword(offline_sb):
    with pytest.warns(DeprecationWarning):
        offline_sb.delete_torrent(_hash="h")

    offline_sb.torrents.delete.assert_called_once_with("h", False)


def test_token_handlers_shim_warns():
    from sonicbit.handlers import TokenFileHandler

    with pytest.warns(DeprecationWarning, match="ignored"):
        handler = TokenFileHandler(".cache")

    assert handler.read("user@example.com") is None
