import logging
from collections.abc import Generator, Iterator
from contextlib import contextmanager
from urllib.parse import urlsplit

from curl_cffi.requests import Response

from sonicbit.base import Resource
from sonicbit.errors import SonicBitError

logger = logging.getLogger(__name__)


class Downloads(Resource):
    """Streamed downloads through the client's browser-impersonating session.

    Download links (a torrent file's ``dlUrl`` or a drive item's ``download_url``)
    answer with a redirect to the file and expect the same TLS fingerprint and
    session cookie as the API itself, so they must go through the client's
    session rather than a plain HTTP client.
    """

    # (connect, low-speed abort) in seconds. The second value only trips when no
    # bytes at all arrive for that long, so multi-gigabyte transfers are not cut
    # off by a total-time limit.
    DEFAULT_TIMEOUT: tuple[float, float] = (10.0, 120.0)
    DEFAULT_CHUNK_SIZE = 1024 * 1024

    @contextmanager
    def stream(
        self,
        url: str,
        *,
        chunk_size: int = DEFAULT_CHUNK_SIZE,
        timeout: tuple[float, float] = DEFAULT_TIMEOUT,
    ) -> Generator[Iterator[bytes], None, None]:
        """Yield an iterator of ``chunk_size`` byte chunks from ``url``.

        Redirects are followed and the session cookie rides along. The response
        is closed on exit. Raises :class:`~sonicbit.errors.SonicBitError` when the
        final answer is an HTTP error, so callers never write an error page to
        disk as if it were the file.
        """
        # Deliberately not Resource._request: the auth wrapper sniffs every
        # response body for an "unauthorized" flag, which would consume the stream.
        response = self._client.session.get(
            url, stream=True, allow_redirects=True, timeout=timeout
        )
        try:
            if response.status_code >= 400:
                raise SonicBitError(
                    f"Download request failed: HTTP {response.status_code} from "
                    f"{urlsplit(url).netloc}"
                )
            yield response.iter_content(chunk_size=chunk_size)
        finally:
            response.close()

    def open(
        self,
        url: str,
        *,
        timeout: tuple[float, float] = DEFAULT_TIMEOUT,
    ) -> Response:
        """Return the raw streaming response for callers that need status or headers.

        The caller owns the response and must ``close()`` it. Most callers want
        :meth:`stream` instead.
        """
        return self._client.session.get(
            url, stream=True, allow_redirects=True, timeout=timeout
        )
