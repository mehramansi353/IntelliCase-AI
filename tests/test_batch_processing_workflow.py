from pathlib import Path
from unittest.mock import patch

import pytest

from models.document_model import DocumentData

from models.batch_model import (
    BatchResult,
    DocumentFailure
)

from models.enums import (
    ExecutionMode,
    ProcessingStatus
)

from models.workflow_model import CaseProcessingResult

from workflows.batch_processing_workflow import (
    BatchProcessingWorkflow
)

from utils.exceptions import DocumentReadError


def create_document(file_name):

    return DocumentData(
        file_name=file_name,
        file_path=Path("data") / file_name,
        file_type="txt",
        content="Sample customer complaint.",
        file_size=100
    )


def create_case(document, status):

    return CaseProcessingResult(
        file_name=document.file_name,
        file_type=document.file_type,
        provider="openai",
        execution_mode=ExecutionMode.PARALLEL,
        processing_status=status
    )


@pytest.fixture
def mocked_workflow():

    with (
        patch(
            "workflows.batch_processing_workflow."
            "CaseProcessingWorkflow"
        ) as mock_case_workflow,

        patch(
            "workflows.batch_processing_workflow."
            "DocumentIngestionService.load_documents"
        ) as mock_ingestion
    ):

        case_workflow = mock_case_workflow.return_value

        case_workflow.provider = "openai"

        case_workflow.execution_mode = (
            ExecutionMode.PARALLEL
        )

        workflow = BatchProcessingWorkflow(
            provider="openai",
            parallel=True
        )

        yield workflow, case_workflow, mock_ingestion


def test_successful_batch_processing(mocked_workflow):

    workflow, case_workflow, mock_ingestion = mocked_workflow

    documents = [
        create_document("complaint_001.txt"),
        create_document("complaint_002.txt")
    ]

    mock_ingestion.return_value = BatchResult(
        documents=documents
    )

    case_workflow.process_document.side_effect = (
        lambda document: create_case(
            document,
            ProcessingStatus.COMPLETED
        )
    )

    result = workflow.process_batch()

    assert result.total_count == 2
    assert result.completed_count == 2
    assert result.failed_count == 0
    assert result.success_rate == 100.0

    assert case_workflow.process_document.call_count == 2


def test_batch_with_ingestion_failure(mocked_workflow):

    workflow, case_workflow, mock_ingestion = mocked_workflow

    document = create_document("complaint_001.txt")

    mock_ingestion.return_value = BatchResult(
        documents=[document],
        failures=[
            DocumentFailure(
                file_name="invalid.pdf",
                error_type="DocumentReadError",
                error_message="Unable to read document."
            )
        ]
    )

    case_workflow.process_document.return_value = create_case(
        document,
        ProcessingStatus.COMPLETED
    )

    result = workflow.process_batch()

    assert result.total_count == 2
    assert result.completed_count == 1
    assert result.failed_count == 1
    assert result.success_rate == 50.0


def test_batch_continues_after_case_failure(mocked_workflow):

    workflow, case_workflow, mock_ingestion = mocked_workflow

    first = create_document("complaint_001.txt")
    second = create_document("complaint_002.txt")

    mock_ingestion.return_value = BatchResult(
        documents=[first, second]
    )

    case_workflow.process_document.side_effect = [
        create_case(first, ProcessingStatus.FAILED),
        create_case(second, ProcessingStatus.COMPLETED)
    ]

    result = workflow.process_batch()

    assert result.total_count == 2
    assert result.completed_count == 1
    assert result.failed_count == 1

    assert case_workflow.process_document.call_count == 2


def test_empty_batch(mocked_workflow):

    workflow, case_workflow, mock_ingestion = mocked_workflow

    mock_ingestion.return_value = BatchResult()

    result = workflow.process_batch()

    assert result.total_count == 0
    assert result.success_rate == 0.0

    case_workflow.process_document.assert_not_called()


def test_invalid_input_directory(mocked_workflow):

    workflow, case_workflow, mock_ingestion = mocked_workflow

    mock_ingestion.side_effect = DocumentReadError(
        "Invalid input directory"
    )

    with pytest.raises(DocumentReadError):

        workflow.process_batch("invalid_directory")

    case_workflow.process_document.assert_not_called()