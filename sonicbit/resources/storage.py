import logging

from sonicbit.base import Resource
from sonicbit.errors import SonicBitError
from sonicbit.models.storage_details import StorageDetails

logger = logging.getLogger(__name__)


class Storage(Resource):
    def details(self) -> StorageDetails:
        logger.debug("Fetching storage details")
        response = self._request(method="GET", url=self.url("/storage/details"))
        return StorageDetails.from_response(response)

    def clear(self) -> bool:
        logger.debug("Clearing all storage")
        response = self._request(method="POST", url=self.url("/drive/clear"))

        json_data = response.json()
        if msg := json_data.get("msg"):
            raise SonicBitError(f"Failed to clear storage: {msg}")

        return bool(json_data.get("success") or json_data.get("ok"))
