from pytest_httpserver import HTTPServer

EMAIL = "user@example.com"
PASSWORD = "secret"
LOGIN_BODY = {"email": EMAIL, "password": PASSWORD}


def expect_login(api: HTTPServer, cookie: str = "token1") -> None:
    api.expect_oneshot_request(
        "/api/auth/login", method="POST", json=LOGIN_BODY
    ).respond_with_json(
        {"ok": True, "require2fa": False},
        headers={"Set-Cookie": f"sb_jwt={cookie}; Path=/; HttpOnly"},
    )


def requests_to(api: HTTPServer, path: str) -> int:
    return sum(1 for request, _ in api.log if request.path == path)
