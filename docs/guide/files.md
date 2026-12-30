---
description: "List folders and delete files in SonicBit My Drive from Python with sb.files."
icon: lucide/folder-open
---

# Files

`sb.files` lists and deletes items in My Drive.

## Listing

```python
for item in sb.files.list().items:
    kind = "folder" if item.is_directory else "file"
    print(kind, item.name, item.size, item.download_url)
```

Each item is a [`File`](../reference.md#sonicbit.models.File). `download_url` is the direct link for a file (empty for folders); stream it with [`downloads.stream()`](torrents.md#downloading).

## Folders

A location in My Drive is a [`PathInfo`](../reference.md#sonicbit.models.PathInfo). Every `File` carries its own as `path_info`, so you open a folder by passing it back:

```python
root = sb.files.list()
documents = next(f for f in root.items if f.name == "Documents")

for item in sb.files.list(documents.path_info).items:
    print(item.name)
```

`PathInfo.root()` is the top of My Drive and the default for every method that takes a `path`.

## Deleting

```python
sb.files.delete(item)
```

Pass the `File` from a listing; it knows whether it is a folder.

!!! warning
    Deleting a folder deletes everything in it.

To wipe the whole drive at once, see [`storage.clear()`](storage.md#clearing-the-drive).
