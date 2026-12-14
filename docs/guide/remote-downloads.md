---
description: "Have SonicBit download a file from any URL straight into My Drive, then track and delete those tasks with sb.remote_downloads."
icon: lucide/link
---

# Remote downloads

`sb.remote_downloads` has SonicBit fetch a file from a URL straight into My Drive.

## Adding

```python
sb.remote_downloads.add("https://example.com/file.zip")
```

It saves to the root of My Drive unless you pass a folder:

```python
documents = next(f for f in sb.files.list().items if f.name == "Documents")
sb.remote_downloads.add("https://example.com/file.zip", documents.path_info)
```

It returns `True`, or raises `SonicBitError` if SonicBit rejects the URL.

## Listing

```python
for task in sb.remote_downloads.list().tasks:
    print(task.id, task.url, task.status, task.progress)
```

Each task is a [`RemoteTask`](../reference.md#sonicbit.models.RemoteTask). `status` is one of `queued`, `downloading`, `completed` or `error`; `error` holds the reason for a failed task.

## Deleting

```python
sb.remote_downloads.delete(task.id)
```

This removes the task. A file it already downloaded stays in My Drive; delete it with [`sb.files.delete()`](files.md#deleting).
