import pytest
from curl_cffi.requests import Session
from curl_cffi.requests.exceptions import ConnectionError as CurlConnectionError
from pytest_httpserver import HTTPServer

from sonicbit import SonicBit
from sonicbit.errors import AuthError, InvalidResponseError, SonicBitError
from tests.payloads import SEEDBOX_LIST
from tests.unit.helpers import EMAIL, LOGIN_BODY, PASSWORD, expect_login, requests_to


def test_login_sets_session_cookie_used_by_later_requests(
    sb: SonicBit, api: HTTPServer
):
    api.expect_request(
        "/api/seedbox/list", headers={"Cookie": "sb_jwt=token1"}
    ).respond_with_json(SEEDBOX_LIST)

    assert len(sb.torrents.list().torrents) == 1


def test_static_login_returns_response(api: HTTPServer):
    expect_login(api)

    auth = SonicBit.login(EMAIL, PASSWORD)

    assert auth.ok is True
    assert auth.require_2fa_verification is False


@pytest.mark.parametrize(
    ("status", "body", "match"),
    [
        (401, {"msg": "Unable to login with credentials"}, "Unable to login"),
        (403, {"msg": "This app isn't supported"}, "TLS impersonation"),
        (200, {"ok": False, "msg": "Account locked"}, "Account locked"),
    ],
)
def test_login_failures_raise_auth_error(api: HTTPServer, status, body, match):
    api.expect_request("/api/auth/login").respond_with_json(body, status=status)

    with pytest.raises(AuthError, match=match):
        SonicBit(EMAIL, PASSWORD)


def test_login_with_non_json_body_raises_invalid_response(api: HTTPServer):
    api.expect_request("/api/auth/login").respond_with_data(
        "<html>maintenance</html>", status=502, content_type="text/html"
    )

    with pytest.raises(InvalidResponseError, match="502"):
        SonicBit(EMAIL, PASSWORD)


def test_login_requiring_2fa_is_rejected(api: HTTPServer):
    api.expect_request("/api/auth/login").respond_with_json(
        {"ok": True, "require2fa": True}
    )

    with pytest.raises(AuthError, match="2FA"):
        SonicBit(EMAIL, PASSWORD)


def test_expired_session_relogs_in_once_and_replays(sb: SonicBit, api: HTTPServer):
    api.expect_ordered_request("/api/seedbox/list").respond_with_json(
        {"msg": "Unauthorized"}, status=401
    )
    api.expect_ordered_request(
        "/api/auth/login", method="POST", json=LOGIN_BODY
    ).respond_with_json({"ok": True}, headers={"Set-Cookie": "sb_jwt=token2; Path=/"})
    api.expect_ordered_request(
        "/api/seedbox/list", headers={"Cookie": "sb_jwt=token2"}
    ).respond_with_json(SEEDBOX_LIST)

    assert len(sb.torrents.list().torrents) == 1
    assert requests_to(api, "/api/auth/login") == 2


def test_persistent_401_relogs_in_once_without_looping(sb: SonicBit, api: HTTPServer):
    api.expect_request("/api/seedbox/list").respond_with_json(
        {"msg": "Unauthorized"}, status=401
    )
    api.expect_request("/api/auth/login").respond_with_json({"ok": True})

    with pytest.raises(SonicBitError, match="Unauthorized"):
        sb.torrents.list()

    assert requests_to(api, "/api/seedbox/list") == 2
    assert requests_to(api, "/api/auth/login") == 2


def test_failed_relogin_does_not_disable_future_relogins(sb: SonicBit, api: HTTPServer):
    api.expect_ordered_request("/api/seedbox/list").respond_with_json(
        {"msg": "Unauthorized"}, status=401
    )
    api.expect_ordered_request("/api/auth/login").respond_with_data(
        "<html>down</html>", status=503, content_type="text/html"
    )
    api.expect_ordered_request("/api/seedbox/list").respond_with_json(
        {"msg": "Unauthorized"}, status=401
    )
    api.expect_ordered_request("/api/auth/login").respond_with_json({"ok": True})
    api.expect_ordered_request("/api/seedbox/list").respond_with_json(SEEDBOX_LIST)

    with pytest.raises(InvalidResponseError):
        sb.torrents.list()
    assert len(sb.torrents.list().torrents) == 1


def test_transient_errors_are_retried(sb: SonicBit, api: HTTPServer, monkeypatch):
    api.expect_request("/api/seedbox/list").respond_with_json(SEEDBOX_LIST)
    real_request = sb.session.request
    failures = iter([CurlConnectionError("reset"), CurlConnectionError("reset")])

    def flaky(*args, **kwargs):
        if error := next(failures, None):
            raise error
        return real_request(*args, **kwargs)

    monkeypatch.setattr(sb.session, "request", flaky)

    assert len(sb.torrents.list().torrents) == 1


def test_transient_errors_give_up_after_max_retries(sb: SonicBit, monkeypatch):
    calls = []

    def always_fail(*args, **kwargs):
        calls.append(1)
        raise CurlConnectionError("reset")

    monkeypatch.setattr(sb.session, "request", always_fail)

    with pytest.raises(CurlConnectionError):
        sb.torrents.list()
    assert len(calls) == SonicBit.MAX_API_RETRIES


def test_static_login_is_retried_on_transient_errors(api: HTTPServer, monkeypatch):
    expect_login(api)
    real_request = Session.request
    failures = iter([CurlConnectionError("reset")])

    def flaky(self, *args, **kwargs):
        if error := next(failures, None):
            raise error
        return real_request(self, *args, **kwargs)

    monkeypatch.setattr(Session, "request", flaky)

    assert SonicBit.login(EMAIL, PASSWORD).ok is True


def test_deprecated_token_arguments_warn(api: HTTPServer):
    expect_login(api)

    with pytest.warns(DeprecationWarning, match="cookie sessions"):
        SonicBit(EMAIL, PASSWORD, token="old")


def test_missing_session_cookie_relogs_in_before_request(sb: SonicBit, api: HTTPServer):
    sb.session.cookies.clear()
    api.expect_ordered_request("/api/auth/login", json=LOGIN_BODY).respond_with_json(
        {"ok": True}, headers={"Set-Cookie": "sb_jwt=token2; Path=/"}
    )
    api.expect_ordered_request(
        "/api/storage/details", headers={"Cookie": "sb_jwt=token2"}
    ).respond_with_json({"usedBytes": 1, "totalBytes": 2})

    assert sb.storage.details().total_bytes == 2


def test_unauthorized_flag_in_body_relogs_in_and_replays(sb: SonicBit, api: HTTPServer):
    api.expect_ordered_request("/api/seedbox/list").respond_with_json(
        {"ok": False, "unauthorized": True, "torrents": []}
    )
    api.expect_ordered_request("/api/auth/login").respond_with_json({"ok": True})
    api.expect_ordered_request("/api/seedbox/list").respond_with_json(SEEDBOX_LIST)

    assert len(sb.torrents.list().torrents) == 1
