import pandas as pd
import plotly.express as px
import streamlit as st

from models.workflow_model import BatchProcessingResult


CATEGORY_COLORS = [
    "#4F46E5",
    "#0EA5E9",
    "#14B8A6",
    "#8B5CF6",
    "#F59E0B",
    "#EC4899",
    "#6366F1",
    "#64748B",
    "#10B981",
    "#F97316"
]


CASE_STATUS_COLORS = {
    "Open": "#3B82F6",
    "Pending": "#F59E0B",
    "In Progress": "#8B5CF6",
    "Escalated": "#EF4444",
    "Resolved": "#10B981",
    "Closed": "#64748B",
    "Unknown": "#94A3B8"
}


def render_business_metrics(
    batch_result: BatchProcessingResult
):

    complaints = [
        case.complaint_data
        for case in batch_result.cases
        if case.complaint_data is not None
    ]

    escalation_count = sum(
        complaint.escalation_required is True
        for complaint in complaints
    )

    resolved_count = sum(
        complaint.case_status.value == "Resolved"
        for complaint in complaints
    )

    active_count = sum(
        complaint.case_status.value in {
            "Open",
            "Pending",
            "In Progress",
            "Escalated"
        }
        for complaint in complaints
    )

    inquiry_count = sum(
        not complaint.is_complaint
        for complaint in complaints
    )

    st.subheader("Business Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Active Cases",
        active_count
    )

    col2.metric(
        "Resolved Cases",
        resolved_count
    )

    col3.metric(
        "Escalation Required",
        escalation_count
    )

    col4.metric(
        "Non-Complaint Cases",
        inquiry_count
    )


def render_category_chart(
    dataframe: pd.DataFrame
):

    complaints = dataframe[
        dataframe["Complaint"].eq(True)
    ]

    if complaints.empty:

        st.info(
            "No complaint category data available."
        )

        return

    category_counts = (
        complaints["Category"]
        .value_counts()
        .rename_axis("Category")
        .reset_index(name="Count")
    )

    figure = px.bar(
        category_counts,
        x="Count",
        y="Category",
        orientation="h",
        color="Category",
        color_discrete_sequence=CATEGORY_COLORS,
        text="Count",
        title="Complaint Category Distribution"
    )

    figure.update_traces(
        textposition="outside"
    )

    figure.update_layout(
        showlegend=False,
        height=380,
        xaxis_title="Number of Complaints",
        yaxis_title=None,
        yaxis={
            "categoryorder": "total ascending"
        },
        margin=dict(
            l=20,
            r=30,
            t=60,
            b=20
        )
    )

    figure.update_xaxes(dtick=1)

    st.plotly_chart(
        figure,
        width="stretch"
    )


def render_case_status_chart(
    dataframe: pd.DataFrame
):

    if dataframe.empty:

        st.info(
            "No case status data available."
        )

        return

    status_counts = (
        dataframe["Case Status"]
        .value_counts()
        .rename_axis("Status")
        .reset_index(name="Count")
    )

    figure = px.pie(
        status_counts,
        names="Status",
        values="Count",
        hole=0.60,
        color="Status",
        color_discrete_map=CASE_STATUS_COLORS,
        title="Case Status Distribution"
    )

    figure.update_traces(
        textposition="inside",
        textinfo="percent+label"
    )

    figure.update_layout(
        height=380,
        legend_title_text="Case Status",
        margin=dict(
            l=20,
            r=20,
            t=60,
            b=20
        )
    )

    st.plotly_chart(
        figure,
        width="stretch"
    )


def render_escalation_chart(
    dataframe: pd.DataFrame
):

    if dataframe.empty:

        st.info(
            "No escalation data available."
        )

        return

    escalation_labels = (
        dataframe["Escalation Required"]
        .map({
            True: "Required",
            False: "Not Required"
        })
        .fillna("Unknown")
    )

    escalation_counts = (
        escalation_labels
        .value_counts()
        .rename_axis("Escalation")
        .reset_index(name="Count")
    )

    figure = px.pie(
        escalation_counts,
        names="Escalation",
        values="Count",
        hole=0.60,
        color="Escalation",
        color_discrete_map={
            "Required": "#EF4444",
            "Not Required": "#10B981",
            "Unknown": "#94A3B8"
        },
        title="Escalation Analysis"
    )

    figure.update_traces(
        textinfo="percent+label"
    )

    figure.update_layout(
        height=380,
        margin=dict(
            l=20,
            r=20,
            t=60,
            b=20
        )
    )

    st.plotly_chart(
        figure,
        width="stretch"
    )


def render_processing_time_chart(
    dataframe: pd.DataFrame
):

    timing_data = dataframe.dropna(
        subset=["Processing Time (s)"]
    )

    if timing_data.empty:

        st.info(
            "No processing time data available."
        )

        return

    figure = px.bar(
        timing_data,
        x="Document",
        y="Processing Time (s)",
        color_discrete_sequence=["#4F46E5"],
        title="Processing Time by Document",
        text_auto=".2f"
    )

    figure.update_layout(
        height=380,
        xaxis_title=None,
        yaxis_title="Time (seconds)",
        margin=dict(
            l=20,
            r=20,
            t=60,
            b=20
        )
    )

    figure.update_traces(
        textposition="outside"
    )

    st.plotly_chart(
        figure,
        width="stretch"
    )


def render_business_analytics(
    batch_result: BatchProcessingResult,
    dataframe: pd.DataFrame
):

    st.divider()

    st.header("📈 Business Intelligence")

    st.caption(
        "Business insights derived from the "
        "latest document processing execution."
    )

    render_business_metrics(batch_result)

    col1, col2 = st.columns(2)

    with col1:

        render_category_chart(dataframe)

    with col2:

        render_case_status_chart(dataframe)

    col3, col4 = st.columns(2)

    with col3:

        render_escalation_chart(dataframe)

    with col4:

        render_processing_time_chart(dataframe)