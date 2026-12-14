---
description: "The errors the SonicBit Python SDK raises, which failures it retries by itself, and how to turn on debug logging."
icon: lucide/triangle-alert
---

# Errors

Every error the SDK raises is a `SonicBitError`, so one `except` covers them all:

```python
from sonicbit.errors import SonicBitError

try:
    sb.torrents.add("not a magnet")
except SonicBitError as e:
    print(e.message)
```

| Exception | Raised when |
| --- | --- |
| `SonicBitError` | SonicBit rejects a request, for example an invalid URI or a missing file. |
| `AuthError` | Login fails: wrong credentials, a 2FA account, or SonicBit blocking the client. |
| `InvalidResponseError` | SonicBit answers with something that is not the expected JSON. The message includes the status, content type and the start of the body. |

`AuthError` and `InvalidResponseError` are subclasses of `SonicBitError`.

## Retries

Connection errors and timeouts are retried up to three times with exponential backoff. If every attempt fails, the original network error is raised. HTTP error responses are not retried.

## Logging

The SDK logs each request at `DEBUG` level under the `sonicbit` logger:

```python
import logging

logging.basicConfig()
logging.getLogger("sonicbit").setLevel(logging.DEBUG)
```
