"""Response bodies captured from the live API (account details anonymized)."""

HASH = "DD8255ECDC7CA55FB0BBF81323D87062DB1F6D1C"
REMOTE_URL = "https://www.gutenberg.org/cache/epub/84/pg84.txt"


def drive_entry(name: str, *, is_dir: bool = True, inode: int = 100) -> dict:
    return {
        "name": name,
        "size": 4096 if is_dir else 448821,
        "path": f"/home/user/downloads/{name}",
        "drive_path": f"/{name}",
        "data_drive_path": [{"key": name, "name": name}],
        "dlurl": "" if is_dir else f"https://files.sonicbit.net/dl/{name}",
        "dateModified": "14 Dec 2026 17:47:04",
        "diff_minutes": 0,
        "dateModifiedTS": 1797270424,
        "isDirectory": is_dir,
        "isRemoteDriveDir": False,
        "in": inode,
    }


DRIVE_ROOT = {
    "success": True,
    "errorId": None,
    "result": [
        drive_entry("Photos", inode=1),
        drive_entry("Documents", inode=2),
        drive_entry("book.txt", is_dir=False, inode=3),
    ],
}

SEEDBOX_LIST = {
    "ok": True,
    "seedboxUp": True,
    "torrents": [
        {
            "id": HASH,
            "name": "Big Buck Bunny",
            "gb": 0.5,
            "pct": 42,
            "status": "downloading",
            "dl": 1024,
            "ul": 256,
            "seeds": 3,
            "peers": 7,
            "uploaded": "0 B",
            "ratio": 0.25,
            "addedTs": 1797270424,
            "sizeText": "512 MB",
            "statusCodes": ["d"],
            "priv": False,
            "multiFile": True,
        }
    ],
    "stats": {
        "downloading": 1,
        "seeding": 0,
        "paused": 0,
        "completed": 0,
        "dl": 1024,
        "ul": 256,
        "ratio": 0.25,
        "totalDown": 10,
        "totalUp": 2,
        "storageUsed": 32768,
        "storageTotal": 4294967296,
        "torrentMaxBytes": 10737418240,
    },
    "notices": [],
}

# POST /api/seedbox/details {"hash": ...} – shape captured from the live API on 2026-12-27.
# "size" is human-readable and "bytes" is the exact count; "name" is the basename and
# "path" the in-torrent path; "prio" is normal | high | skip; "dlUrl" redirects to the file.
SEEDBOX_DETAILS = {
    "ok": True,
    "files": [
        {
            "name": "bbb.mp4",
            "size": "263.38 MB",
            "bytes": 276134947,
            "pct": 42,
            "prio": "normal",
            "type": "video",
            "index": 0,
            "dlUrl": "https://dl59.sonicb.it/file/dl2/opaque-bbb",
            "ext": "mp4",
            "streamable": True,
            "path": "bbb.mp4",
            "drivePath": "Big Buck Bunny/bbb.mp4",
        },
        {
            "name": "English.srt",
            "size": "88 KB",
            "bytes": 90112,
            "pct": 0,
            "prio": "skip",
            "type": "doc",
            "index": 1,
            "dlUrl": "https://dl59.sonicb.it/file/dl2/opaque-srt",
            "ext": "srt",
            "streamable": False,
            "path": "Subs/English.srt",
            "drivePath": "Big Buck Bunny/Subs/English.srt",
        },
    ],
    "trackers": [{"proto": "UDP", "url": "udp://tracker.example:6969"}],
}

REMOTE_TASK = {
    "id": "182099",
    "name": "pg84.txt",
    "pct": 100,
    "queued": False,
    "error": None,
    "host": "",
    "icon": None,
    "sourceUrl": REMOTE_URL,
    "dir": "/",
    "eta": None,
    "downloadedMb": None,
    "speedText": None,
    "ts": 1797272892000,
}

STORAGE_DETAILS = {
    "usedBytes": 1073741824,
    "totalBytes": 4294967296,
    "stats": {"files": 1, "directories": 5, "remoteDrives": 0},
    "breakdown": [],
}
