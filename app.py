from pathlib import Path
from tempfile import TemporaryDirectory

import streamlit as st

from config.settings import settings

from dashboard.dashboard_utils import (
    get_sample_documents,
    save_uploaded_documents,
    build_case_dataframe,
    create_output_zip
)

from services.output_generation_service import (
    OutputGenerationService
)

from workflows.batch_processing_workflow import (
    BatchProcessingWorkflow
)

from dashboard.dashboard_analytics import (
    render_business_analytics
)

from dashboard.dashboard_case_explorer import (
    render_case_explorer
)

from dashboard.dashboard_downloads import (
    render_download_centre
)

from utils.exceptions import IntelliCaseError
from utils.logger import get_logger


logger = get_logger(__name__)


st.set_page_config(
    page_title=settings.APP_NAME,
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)


def render_sidebar():

    with st.sidebar:

        st.title("🧠 IntelliCase AI")

        st.caption(
            f"Version {settings.APP_VERSION}"
        )

        st.divider()

        st.subheader("⚙️ Configuration")

        provider = st.radio(
            "LLM Provider",
            options=["openai", "gemini"],
            index=(
                1
                if settings.LLM_PROVIDER.lower() == "gemini"
                else 0
            ),
            format_func=lambda value: {
                "openai": "OpenAI",
                "gemini": "Google Gemini"
            }[value]
        )

        execution_mode = st.radio(
            "Execution Mode",
            options=["Parallel", "Sequential"],
            index=(
                0
                if settings.ENABLE_PARALLEL_PROCESSING
                else 1
            )
        )

        st.divider()

        document_source = st.radio(
            "Document Source",
            options=[
                "Sample Dataset",
                "Upload Documents"
            ]
        )

        st.divider()

        st.caption(
            "AI-Powered Customer Complaint "
            "& Case Processing System"
        )

        st.caption(
            "IIT Patna | GenAI Development Program"
        )

    return provider, execution_mode, document_source


def render_header():

    st.title("IntelliCase AI")

    st.subheader(
        "Intelligent Customer Complaint & Case Processing"
    )

    st.markdown(
        "Transform unstructured customer documents into "
        "structured business intelligence, professional "
        "customer responses and actionable management summaries."
    )

    st.divider()


def render_welcome_section():

    st.info(
        "Configure the application using the sidebar "
        "to begin processing customer documents."
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.markdown("### 📄 Structured Extraction")

        st.write(
            "Extract and validate customer information, "
            "complaint details and case status."
        )

    with col2:

        st.markdown("### ✉️ Customer Communication")

        st.write(
            "Generate professional, context-aware "
            "customer response drafts."
        )

    with col3:

        st.markdown("### 📊 Management Intelligence")

        st.write(
            "Generate actionable case summaries "
            "and consolidated business reports."
        )

def initialize_session_state():

    defaults = {
        "batch_result": None,
        "report_bytes": None,
        "output_zip": None,
        "output_file_count": 0,
        "processed_source": None
    }

    for key, value in defaults.items():

        if key not in st.session_state:

            st.session_state[key] = value

def render_document_selection(document_source):

    st.subheader("📁 Document Management")

    if document_source == "Sample Dataset":

        available_documents = get_sample_documents(
            settings.INPUT_DIRECTORY
        )

        source_key = "sample"

        if not available_documents:

            st.warning(
                "No sample documents are available."
            )

            return [], False

    else:

        available_documents = st.file_uploader(
            "Upload customer complaint documents",
            type=["pdf", "docx", "txt"],
            accept_multiple_files=True,
            help="Supported formats: PDF, DOCX and TXT."
        )

        source_key = "uploaded"

        if not available_documents:

            st.info(
                "Upload at least one document "
                "to begin processing."
            )

            return [], False

    st.success(
        f"{len(available_documents)} documents available."
    )

    select_all = st.checkbox(
        "Select all documents",
        value=False,
        key=f"{source_key}_select_all"
    )

    document_options = list(
        range(len(available_documents))
    )

    def document_label(index):

        document = available_documents[index]

        return f"{index + 1}. {document.name}"

    if select_all:

        selected_documents = list(
            available_documents
        )

        st.info(
            "All available documents are selected."
        )

    else:

        selected_indices = st.multiselect(
            "Select documents to process",
            options=document_options,
            format_func=document_label,
            key=f"{source_key}_document_selection"
        )

        selected_documents = [
            available_documents[index]
            for index in selected_indices
        ]

    col1, col2 = st.columns(2)

    col1.metric(
        "Available Documents",
        len(available_documents)
    )

    col2.metric(
        "Selected Documents",
        len(selected_documents)
    )

    if selected_documents:

        with st.expander("View selected documents"):

            for document in selected_documents:

                if isinstance(document, Path):

                    file_size = document.stat().st_size

                else:

                    file_size = document.size

                st.text(
                    f"{document.name} | "
                    f"{file_size / 1024:.2f} KB"
                )

    else:

        st.warning(
            "Select at least one document to continue."
        )

    return (
        selected_documents,
        bool(selected_documents)
    )

def process_documents(
    provider,
    execution_mode,
    document_source,
    selected_documents
):

    if not selected_documents:

        raise ValueError(
            "No documents selected for processing."
        )

    logger.info(
        "Dashboard processing started | "
        "Provider: %s | Mode: %s | Documents: %s",
        provider,
        execution_mode,
        len(selected_documents)
    )

    workflow = BatchProcessingWorkflow(
        provider=provider,
        parallel=(execution_mode == "Parallel")
    )

    with TemporaryDirectory(
        prefix="intellicase_"
    ) as temporary_directory:

        workspace = Path(temporary_directory)

        input_directory = workspace / "input"

        output_directory = workspace / "output"

        input_directory.mkdir()

        if document_source == "Sample Dataset":

            for file_path in selected_documents:

                destination = (
                    input_directory / file_path.name
                )

                destination.write_bytes(
                    file_path.read_bytes()
                )

        else:

            save_uploaded_documents(
                selected_documents,
                input_directory
            )

        batch_result = workflow.process_batch(
            directory=input_directory
        )

        output_service = OutputGenerationService(
            output_directory=output_directory
        )

        output_result = output_service.generate_outputs(
            batch_result
        )

        report_bytes = (
            output_result.report_file.read_bytes()
        )

        output_zip = create_output_zip(
            output_result
        )

        output_file_count = (
            output_result.total_files_generated
        )

    st.session_state.update({
        "batch_result": batch_result,
        "report_bytes": report_bytes,
        "output_zip": output_zip,
        "output_file_count": output_file_count,
        "processed_source": document_source
    })

    logger.info(
        "Dashboard processing completed | "
        "Total: %s | Completed: %s",
        batch_result.total_count,
        batch_result.completed_count
    )

def render_processing_controls(
    provider,
    execution_mode,
    document_source,
    selected_documents,
    ready_to_process
):

    process_clicked = st.button(
        "🚀 Process Customer Cases",
        type="primary",
        disabled=not ready_to_process
    )

    if process_clicked:

        try:

            with st.spinner(
                "Processing customer documents. "
                "Please wait while IntelliCase AI "
                "generates your results..."
            ):

                process_documents(
                    provider,
                    execution_mode,
                    document_source,
                    selected_documents
                )

            batch_result = st.session_state.batch_result

            if batch_result.total_count == 0:

                st.warning(
                    "No documents were processed."
                )

            elif (
                batch_result.completed_count
                == batch_result.total_count
            ):

                st.success(
                    "All customer cases processed successfully!"
                )

            else:

                st.warning(
                    "Processing completed with some errors. "
                    "Review the generated results."
                )

        except IntelliCaseError as error:

            st.error(
                f"Application error: {error}"
            )

            logger.error(
                "Dashboard processing failed | %s",
                type(error).__name__
            )

        except Exception as error:

            st.error(
                "An unexpected error occurred. "
                "Please check the application logs."
            )

            logger.error(
                "Unexpected dashboard error | %s",
                type(error).__name__
            )

def render_processing_results():

    batch_result = st.session_state.batch_result

    if batch_result is None:

        return

    st.divider()

    st.header("📊 Processing Results")

    st.caption(
        f"Last execution: {batch_result.provider.upper()} | "
        f"{batch_result.execution_mode.value} | "
        f"{st.session_state.processed_source}"
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Documents",
        batch_result.total_count
    )

    col2.metric(
        "Completed",
        batch_result.completed_count
    )

    col3.metric(
        "Failed",
        batch_result.failed_count
    )

    col4.metric(
        "Success Rate",
        f"{batch_result.success_rate:.2f}%"
    )

    col5, col6, col7, col8 = st.columns(4)

    col5.metric(
        "Customer Complaints",
        batch_result.complaint_count
    )

    col6.metric(
        "Partial Success",
        batch_result.partial_success_count
    )

    col7.metric(
        "Generated Files",
        st.session_state.output_file_count
    )

    col8.metric(
        "Processing Time",
        f"{batch_result.processing_time_seconds:.2f}s"
    )

    dataframe = build_case_dataframe(
    batch_result
    )

    render_business_analytics(
        batch_result,
        dataframe
    )

    st.divider()

    st.subheader("Case Processing Results")

    st.dataframe(
        dataframe,
        hide_index=True,
        width="stretch"
    )

    render_case_explorer(batch_result)

    render_download_centre()


def main():

    initialize_session_state()

    provider, execution_mode, document_source = (
        render_sidebar()
    )

    render_header()

    if st.session_state.batch_result is None:

        render_welcome_section()

        st.divider()

    selected_documents, ready_to_process = (
        render_document_selection(
            document_source
        )
    )

    render_processing_controls(
        provider,
        execution_mode,
        document_source,
        selected_documents,
        ready_to_process
    )

    render_processing_results()


if __name__ == "__main__":

    main()