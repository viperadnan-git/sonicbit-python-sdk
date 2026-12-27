from json import JSONDecodeError
from typing import List

from pydantic import BaseModel, Field

from sonicbit.errors import InvalidResponseError, SonicBitError
from sonicbit.models.torrent.torrent_file import TorrentFile


class TorrentDetails(BaseModel):
    """Torrent file list from ``POST /api/seedbox/details``.

    Payload: ``{"ok": bool, "files": [...], "trackers": [...]}``.

    A request the server cannot honour (HTTP 4xx, or ``ok: false``) raises
    :class:`~sonicbit.errors.SonicBitError` instead of coming back as an empty
    list: the 2026 API answers a body without ``hash`` with HTTP 400 and empty
    lists, which is indistinguishable from a torrent with nothing to download.
    A magnet whose metadata has not resolved yet is *not* an error case — the
    server lists a single 1-byte ``<infohash>.meta`` placeholder at ``pct`` 0.
    """

    files: List[TorrentFile]
    trackers: List[dict] = Field(default_factory=list)
    raw: dict = Field(exclude=True)

    @staticmethod
    def from_response(response, torrent_name: str = "") -> "TorrentDetails":
        try:
            json_data = response.json()
        except JSONDecodeError:
            raise InvalidResponseError(
                f"Server returned invalid JSON data: {response.text}"
            ) from None

        if msg := json_data.get("msg"):
            raise SonicBitError(f"Failed to get torrent details: {msg}")

        status = int(getattr(response, "status_code", 200) or 200)
        if status >= 400 or json_data.get("ok") is False:
            raise SonicBitError(
                f"Failed to get torrent details: HTTP {status} {str(json_data)[:200]}"
            )

        if "files" not in json_data:
            raise SonicBitError(
                f"Unexpected torrent details response: {str(json_data)[:200]}"
            )

        return TorrentDetails(
            files=[
                TorrentFile.from_dict(f, torrent_name=torrent_name)
                for f in json_data.get("files") or []
            ],
            trackers=list(json_data.get("trackers") or []),
            raw=json_data,
        )

    def __str__(self) -> str:
        return self.model_dump_json(indent=4)
