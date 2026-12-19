from pathlib import Path
from threading import Barrier
from unittest.mock import patch

import pytest

from models.document_model import DocumentData
from models.complaint_model import ComplaintData
from models.email_model import CustomerEmailData
from models.summary_model import CaseSummaryData

from models.enums import (
    CaseStatus,
    ExecutionMode,
    TaskStatus,
    ProcessingStatus
)

from workflows.case_processing_workflow import (
    CaseProcessingWorkflow
)

from utils.exceptions import (
    StructuredExtractionError,
    EmailGenerationError,
    SummaryGenerationError
)


@pytest.fixture
def sample_document():

    return DocumentData(
        file_name="complaint_001.txt",
        file_path=Path("data/complaint_001.txt"),
        file_type="txt",
        content="Customer reported internet connectivity issues.",
        file_size=100
    )


@pytest.fixture
def sample_complaint():

    return ComplaintData(
        customer_name="Rahul Sharma",
        email="rahul@example.com",
        phone_number="0000000001",
        product_service="Broadband Internet Service",
        complaint_category="Connectivity",
        issue_description="Internet connectivity issues.",
        resolution_provided="Router restarted.",
        is_complaint=True,
        escalation_required=True,
        supporting_document_available=False,
        case_status="Escalated"
    )


@pytest.fixture
def sample_email():

    return CustomerEmailData(
        subject="Regarding your connectivity complaint",
        body="Dear Rahul, your case has been escalated."
    )


@pytest.fixture
def sample_summary():

    return CaseSummaryData(
        case_overview="Customer reported connectivity issues.",
        key_issue="Frequent internet disconnections.",
        actions_taken="Router restarted.",
        current_status="Escalated",
        recommended_next_action="Investigate network connectivity."
    )


@pytest.fixture
def workflow_factory(
    sample_complaint,
    sample_email,
    sample_summary
):

    with (
        patch(
            "workflows.case_processing_workflow."
            "StructuredExtractionService"
        ) as mock_extraction,

        patch(
            "workflows.case_processing_workflow."
            "CustomerEmailService"
        ) as mock_email,

        patch(
            "workflows.case_processing_workflow."
            "CaseSummaryService"
        ) as mock_summary
    ):

        mock_extraction.return_value.extract.return_value = (
            sample_complaint
        )

        mock_email.return_value.generate_email.return_value = (
            sample_email
        )

        mock_summary.return_value.generate_summary.return_value = (
            sample_summary
        )

        def create_workflow(
            parallel=False,
            provider="openai"
        ):

            return CaseProcessingWorkflow(
                provider=provider,
                parallel=parallel
            )

        yield create_workflow


def test_sequential_workflow_success(
    workflow_factory,
    sample_document
):

    workflow = workflow_factory(parallel=False)

    result = workflow.process_document(sample_document)

    assert result.processing_status == ProcessingStatus.COMPLETED
    assert result.execution_mode == ExecutionMode.SEQUENTIAL

    assert result.complaint_data is not None
    assert result.customer_email is not None
    assert result.case_summary is not None

    assert len(result.task_results) == 3

    assert all(
        task.status == TaskStatus.SUCCESS
        for task in result.task_results
    )


def test_parallel_workflow_success(
    workflow_factory,
    sample_document
):

    workflow = workflow_factory(parallel=True)

    result = workflow.process_document(sample_document)

    assert result.execution_mode == ExecutionMode.PARALLEL
    assert result.processing_status == ProcessingStatus.COMPLETED

    assert result.customer_email is not None
    assert result.case_summary is not None


def test_general_inquiry_skips_email(
    workflow_factory,
    sample_document,
    sample_complaint,
    sample_summary
):

    sample_complaint.is_complaint = False
    sample_complaint.case_status = CaseStatus.CLOSED
    sample_summary.current_status = CaseStatus.CLOSED

    workflow = workflow_factory()

    result = workflow.process_document(sample_document)

    assert result.processing_status == ProcessingStatus.COMPLETED
    assert result.customer_email is None
    assert result.case_summary is not None

    assert result.task_results[1].status == TaskStatus.SKIPPED

    workflow.email_service.generate_email.assert_not_called()


def test_extraction_failure(
    workflow_factory,
    sample_document
):

    workflow = workflow_factory()

    workflow.extraction_service.extract.side_effect = (
        StructuredExtractionError("Extraction failed")
    )

    result = workflow.process_document(sample_document)

    assert result.processing_status == ProcessingStatus.FAILED

    assert result.complaint_data is None
    assert result.customer_email is None
    assert result.case_summary is None

    assert result.task_results[0].status == TaskStatus.FAILED
    assert result.task_results[1].status == TaskStatus.SKIPPED
    assert result.task_results[2].status == TaskStatus.SKIPPED

    workflow.email_service.generate_email.assert_not_called()
    workflow.summary_service.generate_summary.assert_not_called()


def test_email_failure_preserves_summary(
    workflow_factory,
    sample_document
):

    workflow = workflow_factory()

    workflow.email_service.generate_email.side_effect = (
        EmailGenerationError("Email generation failed")
    )

    result = workflow.process_document(sample_document)

    assert (
        result.processing_status
        == ProcessingStatus.PARTIAL_SUCCESS
    )

    assert result.complaint_data is not None
    assert result.customer_email is None
    assert result.case_summary is not None

    assert result.task_results[1].status == TaskStatus.FAILED
    assert result.task_results[2].status == TaskStatus.SUCCESS


def test_summary_failure_preserves_email(
    workflow_factory,
    sample_document
):

    workflow = workflow_factory()

    workflow.summary_service.generate_summary.side_effect = (
        SummaryGenerationError("Summary generation failed")
    )

    result = workflow.process_document(sample_document)

    assert (
        result.processing_status
        == ProcessingStatus.PARTIAL_SUCCESS
    )

    assert result.customer_email is not None
    assert result.case_summary is None

    assert result.task_results[1].status == TaskStatus.SUCCESS
    assert result.task_results[2].status == TaskStatus.FAILED


def test_both_downstream_tasks_fail(
    workflow_factory,
    sample_document
):

    workflow = workflow_factory(parallel=True)

    workflow.email_service.generate_email.side_effect = (
        EmailGenerationError("Email failed")
    )

    workflow.summary_service.generate_summary.side_effect = (
        SummaryGenerationError("Summary failed")
    )

    result = workflow.process_document(sample_document)

    assert (
        result.processing_status
        == ProcessingStatus.PARTIAL_SUCCESS
    )

    assert result.complaint_data is not None
    assert result.customer_email is None
    assert result.case_summary is None

    assert result.task_results[1].status == TaskStatus.FAILED
    assert result.task_results[2].status == TaskStatus.FAILED


def test_status_mismatch_warning(
    workflow_factory,
    sample_document,
    sample_summary
):

    sample_summary.current_status = CaseStatus.IN_PROGRESS

    workflow = workflow_factory()

    result = workflow.process_document(sample_document)

    assert len(result.warnings) == 1
    assert "Case status mismatch" in result.warnings[0]


def test_matching_status_no_warning(
    workflow_factory,
    sample_document
):

    workflow = workflow_factory()

    result = workflow.process_document(sample_document)

    assert result.warnings == []


def test_gemini_provider_selection(
    workflow_factory,
    sample_document
):

    workflow = workflow_factory(
        provider="gemini",
        parallel=True
    )

    result = workflow.process_document(sample_document)

    assert result.provider == "gemini"
    assert result.processing_status == ProcessingStatus.COMPLETED


def test_processing_time_recorded(
    workflow_factory,
    sample_document
):

    workflow = workflow_factory()

    result = workflow.process_document(sample_document)

    assert result.processing_time_seconds >= 0

    assert all(
        task.processing_time_seconds >= 0
        for task in result.task_results
    )


def test_parallel_tasks_execute_concurrently(
    workflow_factory,
    sample_document,
    sample_email,
    sample_summary
):

    workflow = workflow_factory(parallel=True)

    barrier = Barrier(2)

    def generate_email(*args):

        barrier.wait(timeout=5)

        return sample_email

    def generate_summary(*args):

        barrier.wait(timeout=5)

        return sample_summary

    workflow.email_service.generate_email.side_effect = (
        generate_email
    )

    workflow.summary_service.generate_summary.side_effect = (
        generate_summary
    )

    result = workflow.process_document(sample_document)

    assert result.processing_status == ProcessingStatus.COMPLETED