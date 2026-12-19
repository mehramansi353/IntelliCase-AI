import streamlit as st


def render_download_centre():

    if st.session_state.batch_result is None:

        return

    st.divider()

    st.header("📥 Download Centre")

    st.caption(
        "Download the generated business deliverables "
        "from the latest processing execution."
    )

    col1, col2 = st.columns(2)

    with col1:

        with st.container(border=True):

            st.subheader("📊 Consolidated CSV Report")

            st.write(
                "Complete customer case information, "
                "processing statuses and execution metrics."
            )

            if st.session_state.report_bytes is not None:

                st.download_button(
                    label="Download CSV Report",
                    data=st.session_state.report_bytes,
                    file_name="final_report.csv",
                    mime="text/csv",
                    type="primary",
                    key="download_batch_csv"
                )

    with col2:

        with st.container(border=True):

            st.subheader("📦 Complete Output Package")

            st.write(
                "All structured JSON files, customer "
                "emails, management summaries and "
                "the consolidated CSV report."
            )

            st.caption(
                f"Generated files: "
                f"{st.session_state.output_file_count}"
            )

            if st.session_state.output_zip is not None:

                st.download_button(
                    label="Download Complete ZIP",
                    data=st.session_state.output_zip,
                    file_name="IntelliCase_AI_Results.zip",
                    mime="application/zip",
                    type="primary",
                    key="download_batch_zip"
                )

    st.info(
        "Download your results before closing or "
        "refreshing the browser session. Dashboard "
        "results are maintained in session memory."
    )