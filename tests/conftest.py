import pytest

from models.complaint_model import ComplaintData
from models.email_model import CustomerEmailData
from models.summary_model import CaseSummaryData

from models.enums import (
    ExecutionMode,
    ProcessingStatus,
    TaskStatus
)

from models.workflow_model import (
    TaskExecutionResult,
    CaseProcessingResult,
    BatchProcessingResult
)


@pytest.fixture
def sample_case_result():

    return CaseProcessingResult(
        file_name="complaint_001.txt",
        file_type="txt",
        provider="openai",
        execution_mode=ExecutionMode.PARALLEL,
        processing_status=ProcessingStatus.COMPLETED,

        complaint_data=ComplaintData(
            customer_name="Rahul Sharma",
            email="rahul@example.com",
            phone_number="0000000001",
            product_service="Broadband Internet",
            complaint_category="Connectivity",
            issue_description="Frequent internet disconnections.",
            resolution_provided="Router restarted.",
            is_complaint=True,
            escalation_required=True,
            supporting_document_available=False,
            case_status="Escalated"
        ),

        customer_email=CustomerEmailData(
            subject="Connectivity complaint update",
            body="Dear Rahul, your case has been escalated."
        ),

        case_summary=CaseSummaryData(
            case_overview="Customer reported connectivity issues.",
            key_issue="Frequent internet disconnections.",
            actions_taken="Router restarted.",
            current_status="Escalated",
            recommended_next_action="Investigate connectivity."
        ),

        task_results=[
            TaskExecutionResult(
                task_name="Structured Extraction",
                status=TaskStatus.SUCCESS,
                processing_time_seconds=2.0
            ),
            TaskExecutionResult(
                task_name="Customer Email Generation",
                status=TaskStatus.SUCCESS,
                processing_time_seconds=1.5
            ),
            TaskExecutionResult(
                task_name="Management Summary Generation",
                status=TaskStatus.SUCCESS,
                processing_time_seconds=1.0
            )
        ],

        processing_time_seconds=3.5
    )


@pytest.fixture
def sample_batch_result(sample_case_result):

    return BatchProcessingResult(
        provider="openai",
        execution_mode=ExecutionMode.PARALLEL,
        cases=[sample_case_result],
        processing_time_seconds=3.5
    )