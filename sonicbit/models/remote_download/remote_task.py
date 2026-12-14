from datetime import datetime, timezone
from typing import Optional

from pydantic import BaseModel, Field


class RemoteTask(BaseModel):
    """A remote-download task from ``GET /api/remote-download/list``.

    Field mapping is tolerant — key availability varies with task state.
    """

    id: int
    name: str = ""
    url: str = ""
    status: str = ""
    progress: int = 0
    error: Optional[str] = None
    created_at: Optional[datetime] = None
    raw: dict = Field(exclude=True)

    def __str__(self) -> str:
        return self.model_dump_json(indent=4)

    @staticmethod
    def from_dict(data: dict) -> "RemoteTask":
        created = None
        if ts := data.get("ts"):
            try:
                created = datetime.fromtimestamp(int(ts) / 1000, tz=timezone.utc)
            except (ValueError, TypeError, OSError):
                created = None

        progress = int(data.get("pct") or 0)
        error = data.get("error")
        if error:
            status = "error"
        elif data.get("queued"):
            status = "queued"
        elif progress >= 100:
            status = "completed"
        else:
            status = "downloading"

        return RemoteTask(
            id=int(data.get("id", 0) or 0),
            name=data.get("name", ""),
            url=data.get("sourceUrl", ""),
            status=status,
            progress=progress,
            error=error,
            created_at=created,
            raw=data,
        )
