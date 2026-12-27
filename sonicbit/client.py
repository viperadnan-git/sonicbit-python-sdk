from typing import List

from typing_extensions import deprecated

from sonicbit.auth import Auth
from sonicbit.models import (
    File,
    FileList,
    PathInfo,
    RemoteTaskList,
    StorageDetails,
    TorrentDetails,
    TorrentList,
)
from sonicbit.resources import Downloads, Files, RemoteDownloads, Storage, Torrents
from sonicbit.signup import Signup

_REMOVAL = "and will be removed in the next major release"


class SonicBit(Auth, Signup):
    """SonicBit API client (2026 my.sonicbit.net platform).

    Operations are grouped by area: ``torrents``, ``files``, ``downloads``,
    ``remote_downloads`` and ``storage``. ``token``/``token_handler`` are
    deprecated and ignored (a password login always runs); the platform
    authenticates with the ``sb_jwt`` session cookie.
    """

    def __init__(
        self,
        email: str,
        password: str,
        token: str | None = None,
        token_handler=None,
    ):
        super().__init__(email, password, token, token_handler)
        self.torrents = Torrents(self)
        self.files = Files(self)
        self.downloads = Downloads(self)
        self.remote_downloads = RemoteDownloads(self)
        self.storage = Storage(self)

    # Deprecated flat API, kept for one release.

    @deprecated(
        f"Use sb.torrents.add() instead; add_torrent() is deprecated {_REMOVAL}"
    )
    def add_torrent(
        self,
        uri: str | List[str],
        path: PathInfo | None = None,
        auto_start: bool = True,
    ) -> List[str]:
        return self.torrents.add(uri, path, auto_start)

    @deprecated(
        f"Use sb.torrents.upload() instead; add_torrent_file() is deprecated {_REMOVAL}"
    )
    def add_torrent_file(
        self,
        local_path: str,
        path: PathInfo | None = None,
        auto_start: bool = True,
    ) -> bool:
        return self.torrents.upload(local_path, path, auto_start)

    @deprecated(
        f"Use sb.torrents.list() instead; list_torrents() is deprecated {_REMOVAL}"
    )
    def list_torrents(self) -> TorrentList:
        return self.torrents.list()

    @deprecated(
        f"Use sb.torrents.details() instead; get_torrent_details() is deprecated {_REMOVAL}"
    )
    def get_torrent_details(self, hash: str) -> TorrentDetails:
        return self.torrents.details(hash)

    @deprecated(
        f"Use sb.torrents.delete() instead; delete_torrent() is deprecated {_REMOVAL}"
    )
    def delete_torrent(
        self, _hash: str | List[str], with_file: bool = False
    ) -> List[str]:
        return self.torrents.delete(_hash, with_file)

    @deprecated(f"Use sb.files.list() instead; list_files() is deprecated {_REMOVAL}")
    def list_files(self, path: PathInfo | None = None) -> FileList:
        return self.files.list(path)

    @deprecated(
        f"Use sb.files.delete() instead; delete_file() is deprecated {_REMOVAL}"
    )
    def delete_file(self, file: File | PathInfo, is_directory: bool = False) -> bool:
        return self.files.delete(file, is_directory)

    @deprecated(
        f"Use sb.remote_downloads.add() instead; add_remote_download() is deprecated {_REMOVAL}"
    )
    def add_remote_download(self, url: str, path: PathInfo | None = None) -> bool:
        return self.remote_downloads.add(url, path)

    @deprecated(
        f"Use sb.remote_downloads.list() instead; list_remote_downloads() is deprecated {_REMOVAL}"
    )
    def list_remote_downloads(self) -> RemoteTaskList:
        return self.remote_downloads.list()

    @deprecated(
        f"Use sb.remote_downloads.delete() instead; delete_remote_download() is deprecated {_REMOVAL}"
    )
    def delete_remote_download(self, id: int) -> bool:
        return self.remote_downloads.delete(id)

    @deprecated(
        f"Use sb.storage.details() instead; get_storage_details() is deprecated {_REMOVAL}"
    )
    def get_storage_details(self) -> StorageDetails:
        return self.storage.details()

    @deprecated(
        f"Use sb.storage.clear() instead; clear_storage() is deprecated {_REMOVAL}"
    )
    def clear_storage(self) -> bool:
        return self.storage.clear()
