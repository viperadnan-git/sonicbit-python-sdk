from pydantic import BaseModel, Field

from sonicbit.constants import Constants


def _parse_human_size(value: str) -> int:
    """Best-effort bytes from a human string like ``"39.06 KB"`` (binary units).

    Only used when the API omits the exact byte count; the web app renders these
    strings from binary (1024-based) units ("39.06 KB" for 40000 bytes).
    """
    parts = value.strip().split()
    if not parts or not parts[0]:
        return 0
    try:
        number = float(parts[0])
    except ValueError:
        return 0
    unit = parts[1].upper() if len(parts) > 1 else "B"
    factors = {"B": 1, "KB": 1024, "MB": 1024**2, "GB": 1024**3, "TB": 1024**4}
    return int(round(number * factors.get(unit, 1)))


def _exact_bytes(data: dict) -> int:
    """Exact byte count: ``bytes`` on the wire, then the legacy ``sizeBytes``/numeric ``size``."""
    for key in ("bytes", "sizeBytes", "size"):
        value = data.get(key)
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return int(value)
    return 0


class TorrentFile(BaseModel):
    """A file inside a torrent, from ``POST /api/seedbox/details``.

    Wire shape (captured 2026-12-27)::

        {"name": "part1.bin",            # basename
         "path": "data/part1.bin",       # path inside the torrent
         "drivePath": "<torrent>/data/part1.bin",
         "size": "39.06 KB",             # human readable
         "bytes": 40000,                 # exact byte count
         "pct": 100, "prio": "normal",   # prio: normal | high | skip
         "type": "doc", "index": 1, "ext": "bin",
         "dlUrl": "https://dlNN.sonicb.it/file/dl2/<opaque>",
         "streamable": false}

    ``size`` carries the exact byte count; ``size_text`` the human string.
    ``download_url`` prefers the opaque ``dlUrl`` (it redirects to the file) and
    falls back to the file-manager pattern for legacy payloads.
    """

    name: str
    size: int = 0
    size_text: str = ""
    torrent_path: str = ""
    torrent_name: str = ""
    file_path: str = ""
    path: str = ""
    progress: int = 0
    extension: str = ""
    priority: int = 0
    priority_label: str = ""
    index: int = 0
    download_url: str
    hash_code: str = ""
    raw: dict = Field(exclude=True)

    def __str__(self) -> str:
        return self.model_dump_json(indent=4)

    @property
    def is_skipped(self) -> bool:
        """True when the file is deselected on the seedbox (``prio == "skip"``)."""
        return self.priority_label.lower() == "skip"

    @staticmethod
    def from_dict(data: dict, torrent_name: str = "") -> "TorrentFile":
        name = data.get("name") or data.get("filename") or ""
        dl_url = (
            data.get("dlUrl")
            or data.get("dlurl")
            or data.get("dl_url")
            or data.get("downloadUrl")
            or ""
        )
        drive_path = data.get("drivePath") or data.get("drive_path") or ""
        if not dl_url and drive_path:
            dl_url = Constants.FILES_BASE_URL + drive_path

        raw_size = data.get("size")
        size_text = raw_size if isinstance(raw_size, str) else ""
        size = _exact_bytes(data) or _parse_human_size(size_text)
        priority = data.get("priority", 0)

        return TorrentFile(
            name=name,
            size=size,
            size_text=size_text,
            torrent_path=data.get("tor_path", ""),
            torrent_name=data.get("name_torrent") or torrent_name,
            file_path=data.get("mydrive_path") or drive_path,
            path=data.get("path") or "",
            progress=int(data.get("pct") or data.get("percentComplete") or 0),
            extension=data.get("ext", ""),
            priority=int(priority if isinstance(priority, int) else 0),
            priority_label=str(data.get("prio") or "").lower(),
            index=int(data.get("index", 0) or 0),
            download_url=dl_url,
            hash_code=str(data.get("hash_code", "")),
            raw=data,
        )
