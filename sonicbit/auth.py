import logging
import threading
import warnings

from sonicbit.base import SonicBitBase
from sonicbit.constants import Constants
from sonicbit.errors import AuthError
from sonicbit.models import AuthResponse

logger = logging.getLogger(__name__)


class Auth(SonicBitBase):
    """Session-cookie authentication for the my.sonicbit.net API.

    ``POST /api/auth/login`` validates the credentials and sets the
    ``sb_jwt`` session cookie; every other endpoint authenticates with that
    cookie alone (no Bearer token anymore). A 401 from any endpoint triggers
    a single transparent re-login and request replay.
    """

    def __init__(
        self,
        email: str,
        password: str,
        token: str | None = None,  # deprecated: kept for API compatibility
        token_handler=None,  # deprecated: kept for API compatibility
    ) -> None:
        super().__init__()
        self._refresh_lock = threading.Lock()  # prevents concurrent re-logins
        self._email = email
        self._password = password
        # Bumped on every successful login; lets concurrent 401s share one re-login.
        self._session_gen = 0

        if token or token_handler:
            warnings.warn(
                "token/token_handler are ignored: the SonicBit API now uses "
                "cookie sessions only",
                DeprecationWarning,
                stacklevel=3,
            )

        self.login_session()

    # ------------------------------------------------------------------
    # Login / re-login
    # ------------------------------------------------------------------

    def login_session(self) -> AuthResponse:
        """Authenticate and store the sb_jwt session cookie on the client."""
        logger.debug("Logging in as email=%s", self._email)
        response = super()._request(
            method="POST",
            url=self.url("/auth/login"),
            json={"email": self._email, "password": self._password},
        )
        auth = AuthResponse.from_response(response)
        if auth.require_2fa_verification:
            raise AuthError("Login requires 2FA verification, which is not supported")
        self._session_gen += 1
        return auth

    @staticmethod
    def login(email: str, password: str) -> AuthResponse:
        """Standalone login check; returns the response without persisting a session."""
        response = SonicBitBase._static_request(
            method="POST",
            url=SonicBitBase.url("/auth/login"),
            json={"email": email, "password": password},
        )
        return AuthResponse.from_response(response)

    # ------------------------------------------------------------------
    # Request wrapper: transparent re-login on expired sessions
    # ------------------------------------------------------------------

    def _request(self, *args, **kwargs):
        # Endpoints disagree on how they reject a missing session (401,
        # "unauthorized": true, 502, 400), so refresh an absent or expired
        # cookie up front and react to the explicit signals afterwards.
        if not self._has_session_cookie():
            self._relogin(self._session_gen, "session cookie missing or expired")

        gen = self._session_gen
        response = super()._request(*args, **kwargs)

        if self._is_unauthenticated(response) and not self._url_is_login(args, kwargs):
            self._relogin(gen, f"HTTP {response.status_code} unauthenticated")
            response = super()._request(*args, **kwargs)

        return response

    def _relogin(self, gen: int, reason: str) -> None:
        with self._refresh_lock:
            # Skip if another thread already re-logged in since `gen`.
            if self._session_gen == gen:
                logger.debug("Re-logging in as email=%s: %s", self._email, reason)
                self.login_session()

    def _has_session_cookie(self) -> bool:
        return any(
            cookie.name == Constants.SESSION_COOKIE and not cookie.is_expired()
            for cookie in self.session.cookies.jar
        )

    @staticmethod
    def _is_unauthenticated(response) -> bool:
        if response.status_code == 401:
            return True
        try:
            body = response.json()
        except ValueError:
            return False
        return isinstance(body, dict) and body.get("unauthorized") is True

    @staticmethod
    def _url_is_login(args, kwargs) -> bool:
        url = kwargs.get("url") or (args[1] if len(args) > 1 else "")
        return "/auth/login" in str(url)
