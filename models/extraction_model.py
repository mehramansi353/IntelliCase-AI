from pydantic import BaseModel, Field

from models.complaint_model import ComplaintData


class ExtractionResult(BaseModel):
    """Successful structured extraction result."""

    file_name: str
    complaint_data: ComplaintData
    processing_time_seconds: float = Field(ge=0)


class ExtractionFailure(BaseModel):
    """Failed structured extraction result."""

    file_name: str
    error_type: str
    error_message: str


class ExtractionBatchResult(BaseModel):
    """Consolidated structured extraction batch result."""

    results: list[ExtractionResult] = Field(
        default_factory=list
    )

    failures: list[ExtractionFailure] = Field(
        default_factory=list
    )

    @property
    def successful_count(self) -> int:
        return len(self.results)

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