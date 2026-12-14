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
    print(file.name, file.size, file.download_url)
```

A torrent whose metadata has not resolved yet returns empty `files` and `trackers` lists rather than an error.

## Deleting

```python
sb.torrents.delete(hash)
sb.torrents.delete([hash1, hash2], with_file=True)
```

`with_file=True` also deletes the downloaded data. It returns the list of hashes it deleted.
