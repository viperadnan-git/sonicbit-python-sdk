---
description: "Move from the flat SonicBit SDK methods to the grouped API: every deprecated name with its replacement, and the model helpers that were removed."
icon: lucide/arrow-right-left
---

# Migrating from the flat API

Methods are now grouped by area. The old names on the client still work, but they emit a `DeprecationWarning` and will be removed in the next major release.

| Deprecated | Use instead |
| --- | --- |
| `sb.add_torrent()` | `sb.torrents.add()` |
| `sb.add_torrent_file()` | `sb.torrents.upload()` |
| `sb.list_torrents()` | `sb.torrents.list()` |
| `sb.get_torrent_details()` | `sb.torrents.details()` |
| `sb.delete_torrent()` | `sb.torrents.delete()` |
| `sb.list_files()` | `sb.files.list()` |
| `sb.delete_file()` | `sb.files.delete()` |
| `sb.add_remote_download()` | `sb.remote_downloads.add()` |
| `sb.list_remote_downloads()` | `sb.remote_downloads.list()` |
| `sb.delete_remote_download()` | `sb.remote_downloads.delete()` |
| `sb.get_storage_details()` | `sb.storage.details()` |
| `sb.clear_storage()` | `sb.storage.clear()` |

The arguments are the same.

## Models are plain data

Models no longer hold a reference to the client, so their helper methods are gone. Pass their fields to the client instead:

| Removed | Use instead |
| --- | --- |
| `torrent.delete()` | `sb.torrents.delete(torrent.hash)` |
| `torrent.files` | `sb.torrents.details(torrent.hash).files` |
| `file.delete()` | `sb.files.delete(file)` |
| `file.items` | `sb.files.list(file.path_info).items` |
| `task.delete()` | `sb.remote_downloads.delete(task.id)` |

## Tokens

The `token` and `token_handler` arguments are ignored. See [Authentication](guide/authentication.md#removed-tokens).

## Finding old calls

!!! tip
    Turn the deprecation warnings into errors while you migrate, so every old call fails loudly:

    ```bash
    python -W error::DeprecationWarning your_script.py
    ```
