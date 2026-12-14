---
icon: lucide/house
hide:
  - navigation
  - toc
  - footer
---

# Home { .sb-sr-only }

<div class="sb-home" markdown>

<section class="sb-hero" markdown>

<h2 class="sb-title">Script your SonicBit seedbox in Python.</h2>

<p class="sb-lede">Add torrents, pull files from any URL into My Drive and check your quota without opening the web app. It logs in once and keeps the session alive.</p>

```bash
pip install sonicbit
```

[Get started](getting-started.md){ .md-button .md-button--primary }
[API reference](reference.md){ .md-button }

<div class="sb-track" role="list" aria-label="Where a download goes">
  <div class="sb-stop" role="listitem">
    <span class="sb-stop__name">Magnet or URL</span>
    <a href="guide/torrents/"><code>sb.torrents.add()</code></a>
    <a href="guide/remote-downloads/"><code>sb.remote_downloads.add()</code></a>
  </div>
  <div class="sb-stop" role="listitem">
    <span class="sb-stop__name">Seedbox</span>
    <a href="guide/torrents/#listing"><code>sb.torrents.list()</code></a>
  </div>
  <div class="sb-stop" role="listitem">
    <span class="sb-stop__name">My Drive</span>
    <a href="guide/files/"><code>sb.files.list()</code></a>
  </div>
</div>

</section>

<section class="sb-split" markdown>

<div markdown>

## Three lines to your first download

```python
from sonicbit import SonicBit

sb = SonicBit(email="you@example.com", password="...")
sb.torrents.add("magnet:?xt=urn:btih:...")
```

Every call returns a typed [pydantic](https://docs.pydantic.dev) model or raises a [`SonicBitError`](guide/errors.md).

</div>

<div markdown>

## What you can do

<dl class="sb-areas">
  <dt><a href="guide/torrents/">Torrents</a></dt>
  <dd>Add magnets, links or <code>.torrent</code> files and track progress.</dd>
  <dt><a href="guide/files/">My Drive</a></dt>
  <dd>Browse folders, get download links, delete files.</dd>
  <dt><a href="guide/remote-downloads/">Remote downloads</a></dt>
  <dd>Have SonicBit fetch any URL into a folder.</dd>
  <dt><a href="guide/storage/">Storage</a></dt>
  <dd>Read your quota or clear the drive.</dd>
</dl>

</div>

</section>

<p class="sb-note">Unofficial. SonicBit does not support this SDK and can change its API at any time; use it within their terms of service.</p>

</div>
