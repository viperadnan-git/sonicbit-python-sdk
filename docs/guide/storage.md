---
description: "Check SonicBit storage quota and usage, or wipe My Drive, from Python with sb.storage."
icon: lucide/hard-drive
---

# Storage

`sb.storage` reports quota usage and can wipe My Drive.

## Usage

```python
usage = sb.storage.details()
print(usage.used_bytes, usage.total_bytes, usage.percent)
```

`percent` is the share of the quota in use, rounded to two decimals. See [`StorageDetails`](../reference.md#sonicbit.models.StorageDetails).

## Clearing the drive

```python
sb.storage.clear()
```

!!! danger
    This deletes everything in My Drive, including the default folders (Photos, Music, Videos, Documents, Others). It cannot be undone.
