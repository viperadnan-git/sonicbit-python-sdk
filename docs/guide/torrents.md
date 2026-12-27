---
description: "Add torrents from magnet links, .torrent URLs or files, then list, inspect and delete them on your SonicBit seedbox with sb.torrents."
icon: lucide/magnet
---

# Torrents

`sb.torrents` adds, lists, inspects and deletes seedbox torrents.

## Adding

From magnet links or `.torrent` URLs, one or several at a time:

=== "One"

    ```python
    sb.torrents.add("magnet:?xt=urn:btih:...")
    ```

=== "Several"

    ```python
    sb.torrents.add(
        [
            "magnet:?xt=urn:btih:...",
            "https://example.com/file.torrent",
        ]
    )
    ```

It returns the list of URIs it sent. Pass `auto_start=False` to add the torrent paused, and `path=` to save into a My Drive folder (see [Files](files.md#folders)):

```python
documents = next(f for f in sb.files.list().items if f.name == "Documents")
sb.torrents.add("magnet:?...", path=documents.path_info, auto_start=False)
```

## Uploading a `.torrent` file

```python
sb.torrents.upload("ubuntu.iso.torrent")
```

It takes the same `path` and `auto_start` options, returns `True`, and raises `SonicBitError` if the file does not exist.

## Listing

```python
result = sb.torrents.list()

for hash, torrent in result.torrents.items():
    print(hash, torrent.name, torrent.progress, torrent.status)

print(result.info.downloading, "downloading")
```

`torrents` maps each info hash to a [`Torrent`](../reference.md#sonicbit.models.Torrent). `info` is a [`TorrentInfo`](../reference.md#sonicbit.models.TorrentInfo) with seedbox totals: counts by state, transfer rates and ratio.

## Details

```python
details = sb.torrents.details(hash)
for file in details.files:
    print(file.path, file.size, file.is_skipped, file.download_url)
```

Each entry is a [`TorrentFile`](../reference.md#sonicbit.models.TorrentFile):

- `path` is the file's location inside the torrent (`Subs/English.srt`); `name` is only the basename.
- `size` is the exact byte count (`size_text` the human-readable form the web app shows).
- `is_skipped` is `True` for files deselected on the seedbox (`prio == "skip"`); they are never downloaded there.
- `download_url` is the opaque `dlUrl`, which redirects to the file once the seedbox has it.

The request body is `{"hash": <infohash>}` — the only spelling the API accepts. A rejected request (HTTP 4xx or `ok: false`) raises `SonicBitError` instead of coming back as an empty list. A magnet whose metadata has not resolved yet is not an error: the seedbox lists a single 1-byte `<infohash>.meta` placeholder at `pct` 0 until peers supply the metadata.

## Downloading

Download links expect the same browser fingerprint and session cookie as the API, so stream them through the client:

```python
file = sb.torrents.details(hash).files[0]

with sb.downloads.stream(file.download_url) as chunks, open(file.name, "wb") as fh:
    for chunk in chunks:
        fh.write(chunk)
```

Chunks are yielded as they arrive (1 MiB by default), the redirect is followed and the response is closed on exit. An HTTP error raises `SonicBitError` before any chunk, so an error page never lands on disk under the file's name. While a file is still at 0 % on the seedbox its link redirects to the web app's 404 page.

## Deleting

```python
sb.torrents.delete(hash)
sb.torrents.delete([hash1, hash2], with_file=True)
```

`with_file=True` also deletes the downloaded data. It returns the list of hashes it deleted.
