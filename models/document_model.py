
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field


class DocumentData(BaseModel):
    """Standardized representation of a loaded document."""

    file_name: str

    file_path: Path

    file_type: Literal["pdf", "docx", "txt"]

    content: str = Field(min_length=1)

    file_size: int = Field(ge=0)

    loaded_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    @property
    def word_count(self) -> int:
        return len(self.content.split())

    @property
    def character_count(self) -> int:
        return len(self.content)
