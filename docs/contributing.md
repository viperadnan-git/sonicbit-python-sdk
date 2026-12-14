---
description: "Set up the SonicBit Python SDK for development with uv, run the unit and live tests, build the docs and send a pull request."
icon: lucide/git-pull-request
---

# Contributing

Bug reports and pull requests are welcome on [GitHub](https://github.com/viperadnan-git/sonicbit-python-sdk).

## Setup

The project uses [uv](https://docs.astral.sh/uv/):

```bash
git clone https://github.com/viperadnan-git/sonicbit-python-sdk.git
cd sonicbit-python-sdk
uv sync
```

## Checks

CI runs all of these on every pull request:

```bash
uvx ruff check
uvx ruff format --check
uvx ty check
uv run pytest
```

## Integration tests

Integration tests call the live API and are skipped by default. Put a test account's credentials in `.env`:

```bash
SONICBIT_TEST_EMAIL=you@example.com
SONICBIT_TEST_PASSWORD=...
```

then run:

```bash
uv run pytest -m integration
```

They add and remove torrents and remote downloads, so use an account you don't mind them touching.

## Docs

The site is built with [Zensical](https://zensical.org). Preview it with:

```bash
uv run --group docs zensical serve
```
