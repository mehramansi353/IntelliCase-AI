
from pydantic import BaseModel, Field

from models.document_model import DocumentData


class DocumentFailure(BaseModel):

    file_name: str
    error_type: str
    error_message: str


class BatchResult(BaseModel):

    documents: list[DocumentData] = Field(
        default_factory=list
    )

    failures: list[DocumentFailure] = Field(
        default_factory=list
    )

    @property
    def successful_count(self) -> int:
        return len(self.documents)

    @property
    def failed_count(self) -> int:
        return len(self.failures)

    @property
    def total_count(self) -> int:
        return self.successful_count + self.failed_count

    @property
    def success_rate(self) -> float:

        if self.total_count == 0:
            return 0.0

        return round(
            self.successful_count / self.total_count * 100,
            2
        )
