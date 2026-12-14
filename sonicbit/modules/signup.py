import logging
from collections.abc import Callable

from sonicbit.base import SonicBitBase
from sonicbit.constants import Constants
from sonicbit.errors import SonicBitError

logger = logging.getLogger(__name__)


class Signup(SonicBitBase):
    @staticmethod
    def signup(
        name: str,
        email: str,
        password: str,
        otp_callback: Callable[[str], str] | None = None,
    ) -> bool:
        """Signup to SonicBit."""

        if otp_callback:
            Signup.submit_otp("")

        data = {
            "name": name,
            "email": email,
            "password": password,
        }

        logger.debug("Signing up name=%s email=%s", name, email)
        response = SonicBitBase._static_request(
            method="POST",
            url=SonicBitBase.url("/auth/register"),
            json=data,
            headers=Constants.API_HEADERS,
        ).json()

        if response.get("ok", response.get("success")) == True:
            return True
        else:
            raise SonicBitError(f"Failed to signup: {response.get('msg', response)}")

    @staticmethod
    def submit_otp(otp: str) -> str:
        """Not supported: the OTP endpoint has not been ported to the new API."""
        raise SonicBitError(
            "OTP verification is not supported on the current SonicBit API"
        )
