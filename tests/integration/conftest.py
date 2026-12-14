import os
from pathlib import Path

import pytest

from sonicbit import SonicBit

ENV_FILE = Path(__file__).parents[2] / ".env"


def load_env_file(path: Path) -> None:
    """Load KEY=VALUE lines into os.environ without overriding set variables."""
    if not path.is_file():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.removeprefix("export ").split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


@pytest.fixture(scope="session")
def credentials() -> tuple[str, str]:
    load_env_file(ENV_FILE)
    email = os.environ.get("SONICBIT_TEST_EMAIL")
    password = os.environ.get("SONICBIT_TEST_PASSWORD")
    if not (email and password):
        pytest.skip(
            "set SONICBIT_TEST_EMAIL and SONICBIT_TEST_PASSWORD (environment or .env)"
        )
    return email, password


@pytest.fixture(scope="session")
def sb(credentials: tuple[str, str]) -> SonicBit:
    return SonicBit(*credentials)
