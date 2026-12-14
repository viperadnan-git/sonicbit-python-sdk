"""Deprecated: token handlers do nothing since the API moved to cookie sessions."""

import warnings


class TokenHandler:
    def __init__(self, *args, **kwargs):
        warnings.warn(
            "sonicbit.handlers is deprecated and ignored: the SonicBit API now "
            "uses cookie sessions only",
            DeprecationWarning,
            stacklevel=2,
        )

    def write(self, email, auth) -> None:
        pass

    def read(self, email) -> str | None:
        return None


class TokenFileHandler(TokenHandler):
    pass


__all__ = ["TokenHandler", "TokenFileHandler"]
