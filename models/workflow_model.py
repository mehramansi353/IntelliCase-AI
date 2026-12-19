from datetime import datetime, timezone

from pydantic import BaseModel, Field

from models.complaint_model import ComplaintData
from models.email_model import CustomerEmailData
from models.summary_model import CaseSummaryData
from models.batch_model import DocumentFailure

from models.enums import (
    ExecutionMode,
    TaskStatus,
    ProcessingStatus
)


class TaskExecutionResult(BaseModel):
    """Execution details of an individual AI task."""

    task_name: str

    status: TaskStatus

    processing_time_seconds: float = Field(
        default=0.0,
        ge=0
    )

    error_type: str | None = None

    error_message: str | None = None


class CaseProcessingResult(BaseModel):
    """Consolidated processing result for a single case."""

    file_name: str

    file_type: str

    provider: str

    execution_mode: ExecutionMode

    processing_status: ProcessingStatus

    complaint_data: ComplaintData | None = None

    customer_email: CustomerEmailData | None = None

    case_summary: CaseSummaryData | None = None

    task_results: list[TaskExecutionResult] = Field(
        default_factory=list
    )

    warnings: list[str] = Field(
        default_factory=list
    )

    processing_time_seconds: float = Field(
        default=0.0,
        ge=0
    )

    processed_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )


class BatchProcessingResult(BaseModel):
    """Consolidated result of an entire batch execution."""

    provider: str

    execution_mode: ExecutionMode

    cases: list[CaseProcessingResult] = Field(
        default_factory=list
    )

    ingestion_failures: list[DocumentFailure] = Field(
        default_factory=list
    )

    processing_time_seconds: float = Field(
        default=0.0,
        ge=0
    )

    processed_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    @property
    def completed_count(self) -> int:

        return sum(
            case.processing_status == ProcessingStatus.COMPLETED
            for case in self.cases
        )

    @property
    def partial_success_count(self) -> int:

        return sum(
            case.processing_status == ProcessingStatus.PARTIAL_SUCCESS
            for case in self.cases
        )

    @property
    def failed_count(self) -> int:

        return sum(
            case.processing_status == ProcessingStatus.FAILED
            for case in self.cases
        ) + len(self.ingestion_failures)

    @property
    def total_count(self) -> int:

        return len(self.cases) + len(self.ingestion_failures)

    @property
    def success_rate(self) -> float:

        if self.total_count == 0:
            return 0.0

        return round(
            self.completed_count / self.total_count * 100,
            2
        )

    @property
    def complaint_count(self) -> int:

        return sum(
            case.complaint_data is not None
            and case.complaint_data.is_complaint
            for case in self.cases
        )

    @property
    def email_count(self) -> int:

        return sum(
            case.customer_email is not None
            for case in self.cases
        )

    @property
    def summary_count(self) -> int:

        return sum(
            case.case_summary is not None
            for case in self.cases
        )