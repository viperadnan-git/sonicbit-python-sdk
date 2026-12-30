# SonicBit Python SDK

[![PyPI](https://img.shields.io/pypi/v/sonicbit)](https://pypi.org/project/sonicbit/)
[![CI](https://github.com/viperadnan-git/sonicbit-python-sdk/actions/workflows/ci.yml/badge.svg)](https://github.com/viperadnan-git/sonicbit-python-sdk/actions/workflows/ci.yml)

An unofficial Python client for [SonicBit](https://sonicbit.net): manage torrents, remote downloads and My Drive from Python.

**Documentation: https://sonicbit.readthedocs.io/**

> [!WARNING]
> **Not made or supported by SonicBit.** This is a community project. It uses the same private API as the SonicBit web app, so a change on their side can break it without warning. Check [SonicBit's terms of service](https://www.sonicbit.net/terms) before you automate your account.

## Install

```bash
pip install sonicbit
```

## Quickstart

```python
from sonicbit import SonicBit

sb = SonicBit(email="you@example.com", password="...")

sb.torrents.add("magnet:?xt=urn:btih:...")

for torrent in sb.torrents.list().torrents.values():
    print(torrent.name, f"{torrent.progress}%")

for item in sb.files.list().items:
    print(item.name, item.size)

# Stream a completed torrent's file through the same browser-like session
file = sb.torrents.details(hash).files[0]
with sb.downloads.stream(file.download_url) as chunks, open(file.name, "wb") as fh:
    for chunk in chunks:
        fh.write(chunk)
```

Upgrading from the flat API (`sb.add_torrent()` and friends)? See [Migrating](https://sonicbit.readthedocs.io/page/migrating/).

## Contributing

See [Contributing](https://sonicbit.readthedocs.io/page/contributing/).

## License

GPL-3.0-or-later. See [LICENSE](LICENSE).
