from json import JSONDecodeError
from typing import List

from pydantic import BaseModel, ConfigDict, Field

from sonicbit.errors import InvalidResponseError, SonicBitError
from sonicbit.models.file import File, FileClient


class FileList(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    client: FileClient = Field(exclude=True)
    items: List[File]
    raw: list = Field(exclude=True)

    @staticmethod
    def from_response(client: FileClient, response) -> "FileList":
        try:
            json_data = response.json()
        except JSONDecodeError:
            raise InvalidResponseError.from_response(response) from None

        if msg := json_data.get("msg"):
            raise SonicBitError(f"Failed to list files: {msg}")
        if response.status_code >= 400 or json_data.get("success") is False:
            raise SonicBitError(
                f"Failed to list files: HTTP {response.status_code} {json_data}"
            )

        result = json_data.get("result", [])
        items = [File.from_dict(client, item) for item in result]
        return FileList(client=client, items=items, raw=result)

    def __str__(self):
        return self.model_dump_json(indent=4)
