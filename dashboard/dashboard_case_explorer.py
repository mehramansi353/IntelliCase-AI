from pathlib import Path

import streamlit as st

from models.workflow_model import (
    BatchProcessingResult,
    CaseProcessingResult
)


def format_value(value):

    if value is None:
        return "Not available"

    if isinstance(value, bool):
        return "Yes" if value else "No"

    return str(value)


def render_structured_data(
    case: CaseProcessingResult
):

    complaint = case.complaint_data

    if complaint is None:

        st.warning(
            "Structured extraction is unavailable."
        )

        return

    st.markdown("#### Customer Information")

    col1, col2, col3 = st.columns(3)

    col1.write("**Customer Name**")
    col1.write(format_value(complaint.customer_name))

    col2.write("**Email Address**")
    col2.write(format_value(complaint.email))

    col3.write("**Phone Number**")
    col3.write(format_value(complaint.phone_number))

    st.divider()

    st.markdown("#### Complaint Information")

    col1, col2, col3 = st.columns(3)

    col1.write("**Product / Service**")
    col1.write(format_value(complaint.product_service))

    col2.write("**Complaint Category**")
    col2.write(complaint.complaint_category.value)

    col3.write("**Case Status**")
    col3.write(complaint.case_status.value)

    st.markdown("**Issue Description**")

    st.write(
        format_value(complaint.issue_description)
    )

    st.markdown("**Resolution / Action Provided**")

    st.write(
        format_value(complaint.resolution_provided)
    )

    st.divider()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Customer Complaint",
        format_value(complaint.is_complaint)
    )

    col2.metric(
        "Escalation Required",
        format_value(complaint.escalation_required)
    )

    col3.metric(
        "Supporting Document",
        format_value(
            complaint.supporting_document_available
        )
    )

    with st.expander("View raw structured JSON"):

        st.json(
            complaint.model_dump(mode="json")
        )

    st.download_button(
        label="Download Structured JSON",
        data=complaint.model_dump_json(indent=2),
        file_name=f"{Path(case.file_name).stem}.json",
        mime="application/json",
        key="download_case_json"
    )


def render_customer_email(
    case: CaseProcessingResult
):

    if case.customer_email is None:

        if (
            case.complaint_data is not None
            and not case.complaint_data.is_complaint
        ):

            st.info(
                "Email generation was skipped because "
                "this document is not a customer complaint."
            )

        else:

            st.warning(
                "Customer email is unavailable. "
                "Review the execution details."
            )

        return

    email = case.customer_email

    st.info(
        "AI-generated draft. Review before sending "
        "to the customer."
    )

    st.markdown("#### Email Subject")

    st.write(email.subject)

    st.markdown("#### Email Body")

    with st.container(border=True):

        st.text(email.body)

    st.download_button(
        label="Download Customer Email",
        data=email.to_text(),
        file_name=(
            f"{Path(case.file_name).stem}_email.txt"
        ),
        mime="text/plain",
        key="download_case_email"
    )


def render_management_summary(
    case: CaseProcessingResult
):

    if case.case_summary is None:

        st.warning(
            "Management summary is unavailable."
        )

        return

    summary = case.case_summary

    st.markdown("#### Case Overview")

    st.write(summary.case_overview)

    st.markdown("#### Key Issue")

    st.write(summary.key_issue)

    st.markdown("#### Actions Taken")

    st.write(summary.actions_taken)

    st.markdown("#### Current Status")

    st.write(summary.current_status.value)

    st.markdown("#### Recommended Next Action")

    st.info(summary.recommended_next_action)

    st.download_button(
        label="Download Management Summary",
        data=summary.to_text(),
        file_name=(
            f"{Path(case.file_name).stem}_summary.txt"
        ),
        mime="text/plain",
        key="download_case_summary"
    )


def render_execution_details(
    case: CaseProcessingResult
):

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "LLM Provider",
        case.provider.upper()
    )

    col2.metric(
        "Execution Mode",
        case.execution_mode.value
    )

    col3.metric(
        "Processing Time",
        f"{case.processing_time_seconds:.2f}s"
    )

    st.markdown("#### AI Task Execution")

    task_rows = []

    for task in case.task_results:

        task_rows.append({
            "Task": task.task_name,
            "Status": task.status.value,
            "Time (seconds)": task.processing_time_seconds,
            "Error Type": task.error_type or "",
            "Details": task.error_message or ""
        })

    st.dataframe(
        task_rows,
        hide_index=True,
        width="stretch"
    )

    if case.warnings:

        st.markdown("#### Workflow Warnings")

        for warning in case.warnings:

            st.warning(warning)

    st.caption(
        f"Processed at: {case.processed_at.isoformat()}"
    )


def render_case_explorer(
    batch_result: BatchProcessingResult
):

    st.divider()

    st.header("🔎 Individual Case Explorer")

    st.caption(
        "Explore AI-generated information and "
        "download individual case deliverables."
    )

    if not batch_result.cases:

        st.info(
            "No processed cases are available."
        )

        return

    case_options = list(
        range(len(batch_result.cases))
    )

    def case_label(index):

        case = batch_result.cases[index]

        customer_name = (
            case.complaint_data.customer_name
            if case.complaint_data is not None
            else None
        )

        return (
            f"{case.file_name} | "
            f"{customer_name or 'Unknown Customer'}"
        )

    selected_index = st.selectbox(
        "Select a customer case",
        options=case_options,
        format_func=case_label,
        key="case_explorer_selection"
    )

    case = batch_result.cases[selected_index]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Document Type",
        case.file_type.upper()
    )

    col2.metric(
        "Processing Status",
        case.processing_status.value
    )

    col3.metric(
        "Business Status",
        (
            case.complaint_data.case_status.value
            if case.complaint_data is not None
            else "Unknown"
        )
    )

    tab1, tab2, tab3, tab4 = st.tabs([
        "📋 Structured Data",
        "✉️ Customer Email",
        "📊 Management Summary",
        "⚙️ Execution Details"
    ])

    with tab1:

        render_structured_data(case)

    with tab2:

        render_customer_email(case)

    with tab3:

        render_management_summary(case)

    with tab4:

        render_execution_details(case)