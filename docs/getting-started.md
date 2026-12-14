---
description: "Install the SonicBit Python SDK, log in and start your first torrent or remote download in a few minutes. Requires Python 3.11 or later."
icon: lucide/rocket
---

# Getting started

From install to your first download in a few minutes.

## 1. Install

Requires Python 3.11 or later.

=== "pip"

    ```bash
    pip install sonicbit
    ```

=== "uv"

    ```bash
    uv add sonicbit
    ```

=== "Development version"

    ```bash
    pip install git+https://github.com/viperadnan-git/sonicbit-python-sdk.git
    ```

## 2. Log in

```python
from sonicbit import SonicBit

sb = SonicBit(email="you@example.com", password="...")  # (1)!
```

1.  Logs in straight away and keeps the session alive. Wrong credentials raise `AuthError`.

!!! tip "Keep credentials out of code"
    Read them from the environment instead:

    ```python
    import os

    sb = SonicBit(os.environ["SONICBIT_EMAIL"], os.environ["SONICBIT_PASSWORD"])
    ```

## 3. Add a torrent

```python
sb.torrents.add("magnet:?xt=urn:btih:...")
```

## 4. Watch it download

```python
for hash, torrent in sb.torrents.list().torrents.items():  # (1)!
    print(torrent.name, f"{torrent.progress}%", torrent.status)
```

1.  `torrents` is a dict keyed by info hash.

## 5. Get your files

Finished downloads land in My Drive, each with a direct download link:

```python
for item in sb.files.list().items:
    print(item.name, item.size, item.download_url)
```

## Next steps

<div class="grid cards" markdown>

-   :lucide-magnet: [__Torrents__](guide/torrents.md): upload `.torrent` files, pick a folder, delete with data
-   :lucide-folder-open: [__Files__](guide/files.md): browse folders and delete items
-   :lucide-link: [__Remote downloads__](guide/remote-downloads.md): fetch any URL into My Drive
-   :lucide-triangle-alert: [__Errors__](guide/errors.md): what can go wrong and how to catch it

</div>
