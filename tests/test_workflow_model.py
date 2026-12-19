import pytest

from pydantic import ValidationError

from models.enums import (
    ExecutionMode,
    TaskStatus,
    ProcessingStatus
)

from models.batch_model import DocumentFailure

from models.workflow_model import (
    TaskExecutionResult,
    CaseProcessingResult,
    BatchProcessingResult
)


def create_case(status):

    return CaseProcessingResult(
        file_name="complaint_001.txt",
        file_type="txt",
        provider="openai",
        execution_mode=ExecutionMode.PARALLEL,
        processing_status=status
    )


def test_task_execution_result():

    task = TaskExecutionResult(
        task_name="Structured Extraction",
        status=TaskStatus.SUCCESS,
        processing_time_seconds=2.5
    )

    assert task.status == TaskStatus.SUCCESS
    assert task.processing_time_seconds == 2.5
    assert task.error_message is None


def test_negative_processing_time():

    with pytest.raises(ValidationError):

        TaskExecutionResult(
            task_name="Structured Extraction",
            status=TaskStatus.SUCCESS,
            processing_time_seconds=-1
        )


def test_case_result_defaults():

    case = create_case(ProcessingStatus.COMPLETED)

    assert case.complaint_data is None
    assert case.customer_email is None
    assert case.case_summary is None
    assert case.task_results == []
    assert case.warnings == []
    assert case.processing_time_seconds == 0.0


def test_empty_batch_metrics():

    batch = BatchProcessingResult(
        provider="openai",
        execution_mode=ExecutionMode.PARALLEL
    )

    assert batch.total_count == 0
    assert batch.completed_count == 0
    assert batch.partial_success_count == 0
    assert batch.failed_count == 0
    assert batch.success_rate == 0.0
    assert batch.complaint_count == 0
    assert batch.email_count == 0
    assert batch.summary_count == 0


def test_batch_processing_counts():

    batch = BatchProcessingResult(
        provider="openai",
        execution_mode=ExecutionMode.PARALLEL,
        cases=[
            create_case(ProcessingStatus.COMPLETED),
            create_case(ProcessingStatus.COMPLETED),
            create_case(ProcessingStatus.PARTIAL_SUCCESS),
            create_case(ProcessingStatus.FAILED)
        ]
    )

    assert batch.total_count == 4
    assert batch.completed_count == 2
    assert batch.partial_success_count == 1
    assert batch.failed_count == 1
    assert batch.success_rate == 50.0


def test_ingestion_failure_metrics():

    batch = BatchProcessingResult(
        provider="openai",
        execution_mode=ExecutionMode.SEQUENTIAL,
        cases=[
            create_case(ProcessingStatus.COMPLETED)
        ],
        ingestion_failures=[
            DocumentFailure(
                file_name="invalid.pdf",
                error_type="DocumentReadError",
                error_message="Unable to read document."
            )
        ]
    )

    assert batch.total_count == 2
    assert batch.completed_count == 1
    assert batch.failed_count == 1
    assert batch.success_rate == 50.0


def test_mutable_defaults_are_independent():

    first = create_case(ProcessingStatus.COMPLETED)
    second = create_case(ProcessingStatus.COMPLETED)

    first.warnings.append("Test warning")

    assert second.warnings == []