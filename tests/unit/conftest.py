from collections.abc import Iterator

import pytest
import tenacity.nap
from pytest_httpserver import HTTPServer

from sonicbit import SonicBit
from sonicbit.constants import Constants
from tests.unit.helpers import EMAIL, PASSWORD, expect_login


@pytest.fixture(autouse=True)
def no_retry_sleep(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(tenacity.nap.time, "sleep", lambda _seconds: None)


@pytest.fixture
def api(
    httpserver: HTTPServer, monkeypatch: pytest.MonkeyPatch
) -> Iterator[HTTPServer]:
    """Local server standing in for https://my.sonicbit.net/api."""
    monkeypatch.setattr(Constants, "API_BASE_URL", httpserver.url_for("/api"))
    yield httpserver
    httpserver.check_assertions()


@pytest.fixture
def sb(api: HTTPServer) -> SonicBit:
    expect_login(api)
    return SonicBit(EMAIL, PASSWORD)
