import pytest
from pytest_httpserver import HTTPServer

from sonicbit import SonicBit
from sonicbit.errors import SonicBitError


def test_signup_posts_registration(api: HTTPServer):
    api.expect_request(
        "/api/auth/register",
        method="POST",
        json={"name": "Ada", "email": "ada@example.com", "password": "pw"},
    ).respond_with_json({"ok": True})

    assert SonicBit.signup("Ada", "ada@example.com", "pw") is True


def test_signup_rejected_raises_with_message(api: HTTPServer):
    api.expect_request("/api/auth/register").respond_with_json(
        {"ok": False, "msg": "Email already registered"}
    )

    with pytest.raises(SonicBitError, match="already registered"):
        SonicBit.signup("Ada", "ada@example.com", "pw")


def test_signup_with_otp_callback_fails_before_registering(api: HTTPServer):
    with pytest.raises(SonicBitError, match="OTP"):
        SonicBit.signup("Ada", "ada@example.com", "pw", otp_callback=lambda _: "1")

    assert api.log == []


def test_submit_otp_is_unsupported():
    with pytest.raises(SonicBitError, match="OTP"):
        SonicBit.submit_otp("123456")
