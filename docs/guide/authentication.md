---
description: "Log in to SonicBit from Python, check credentials, create an account, and how the SDK keeps your session alive and logs in again by itself."
icon: lucide/key-round
---

# Authentication

## Logging in

```python
from sonicbit import SonicBit

sb = SonicBit(email="you@example.com", password="...")
```

The constructor logs in straight away, so wrong credentials fail here with an [`AuthError`](errors.md).

SonicBit keeps the session in a cookie. The client refreshes it on its own:

- if the cookie is missing or expired, it logs in again before the next request;
- if a request comes back unauthenticated, it logs in again and replays the request once.

Concurrent requests that lose the session at the same time share a single re-login, so one client can be used from several threads.

!!! note "Two-factor authentication"
    Accounts with 2FA turned on are not supported. Logging in to one raises `AuthError`.

## Checking credentials

`SonicBit.login` checks an email and password without creating a client:

```python
from sonicbit import SonicBit
from sonicbit.errors import AuthError

try:
    SonicBit.login("you@example.com", "...")
except AuthError as e:
    print("Login failed:", e)
```

## Creating an account

```python
SonicBit.signup("Jane Doe", "jane@example.com", "a-strong-password")
```

It returns `True` on success and raises `SonicBitError` otherwise, for example when the email is already registered. Finish verification from the email SonicBit sends: submitting the OTP from the SDK (`otp_callback`, `SonicBit.submit_otp`) is not supported on the current API and raises `SonicBitError`.

## Removed: tokens

Older releases stored a Bearer token. The `token` and `token_handler` arguments and the `sonicbit.handlers` module are still accepted, but they do nothing and emit a `DeprecationWarning`. A password login always runs.
