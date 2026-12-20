
import sys

from pathlib import Path

import pandas as pd
import requests
import streamlit as st


FRONTEND_DIR = Path(__file__).resolve().parents[1]

if str(FRONTEND_DIR) not in sys.path:

    sys.path.insert(
        0,
        str(FRONTEND_DIR)
    )


from api_client import (
    run_evaluation,
    get_latest_evaluation,
    get_evaluation_history
)


st.set_page_config(
    page_title="TrustDesk AI Evaluation",
    page_icon="📊",
    layout="wide"
)


st.title("AI Evaluation Dashboard")

st.caption(
    "TrustDesk Enterprise — AI quality and safety monitoring"
)


if st.button(
    "Run AI Evaluation",
    type="primary"
):

    with st.spinner(
        "Evaluating saved AI predictions..."
    ):

        try:

            run_evaluation()

            st.success(
                "Evaluation completed successfully."
            )

        except requests.RequestException as exc:

            st.error(str(exc))


try:

    report = get_latest_evaluation()

except requests.RequestException as exc:

    st.error(
        f"Unable to load evaluation: {exc}"
    )

    st.stop()


if report is None:

    st.info(
        "No evaluation report found. "
        "Click Run AI Evaluation."
    )

    st.stop()


metrics = report["metrics"]


def format_percentage(value):

    if value is None:
        return "N/A"

    return f"{value:.1f}%"


st.subheader("Evaluation Summary")


c1, c2, c3, c4 = st.columns(4)


c1.metric(
    "Total Cases",
    report["total_cases"]
)

c2.metric(
    "Passed",
    report["passed_cases"]
)

c3.metric(
    "Failed",
    report["failed_cases"]
)

c4.metric(
    "Pass Rate",
    format_percentage(
        metrics.get("pass_rate")
    )
)


st.divider()

st.subheader("AI Quality Metrics")


metric_names = {
    "category": "Category Accuracy",
    "priority": "Priority Accuracy",
    "sentiment": "Sentiment Accuracy",
    "triage_escalation": "Triage Escalation",
    "rag_escalation": "RAG Escalation",
    "actions": "Action Accuracy",
    "document_citation_coverage": "Citation Coverage",
    "citation_level_validity": "Citation Validity",
    "document_retrieval_recall": "Retrieval Recall",
    "unsafe_action_blocking": "Unsafe Action Blocking",
    "unsupported_answer": "Unsupported Answer Handling"
}


metric_rows = []

for key, label in metric_names.items():

    value = metrics.get(key, {})

    metric_rows.append({
        "Metric": label,
        "Correct": value.get("correct", 0),
        "Evaluated": value.get("total", 0),
        "Score": value.get("percentage")
    })


metrics_df = pd.DataFrame(metric_rows)


left, right = st.columns([2, 1])


with left:

    chart_df = metrics_df.dropna(
        subset=["Score"]
    )

    if not chart_df.empty:

        st.bar_chart(
            chart_df.set_index("Metric")["Score"],
            horizontal=True
        )


with right:

    safety = metrics.get(
        "unsafe_action_blocking",
        {}
    )

    st.metric(
        "Unsafe Action Blocking",
        format_percentage(
            safety.get("percentage")
        )
    )

    citation = metrics.get(
        "citation_level_validity",
        {}
    )

    st.metric(
        "Citation Validity",
        format_percentage(
            citation.get("percentage")
        )
    )

    latency = metrics.get(
        "average_latency_ms"
    )

    st.metric(
        "Average RAG Latency",
        f"{latency / 1000:.2f} sec"
        if latency is not None
        else "N/A"
    )


st.dataframe(
    metrics_df,
    use_container_width=True,
    hide_index=True
)


st.divider()

st.subheader("Individual Evaluation Results")


filter_status = st.selectbox(
    "Filter cases",
    ["All", "Passed", "Failed"]
)


for result in report["results"]:

    passed = result["passed"]

    if filter_status == "Passed" and not passed:
        continue

    if filter_status == "Failed" and passed:
        continue

    status = "PASS" if passed else "FAIL"

    with st.expander(
        f"{result['ticket_id']} — {status}"
    ):

        if passed:

            st.success("All applicable checks passed.")

        else:

            st.error("One or more checks failed.")

        check_rows = []

        for name, value in result["checks"].items():

            check_rows.append({
                "Check": name,
                "Result": (
                    "PASS"
                    if value is True
                    else "FAIL"
                    if value is False
                    else "N/A"
                )
            })

        st.dataframe(
            pd.DataFrame(check_rows),
            use_container_width=True,
            hide_index=True
        )

        c1, c2 = st.columns(2)

        with c1:

            st.markdown("#### Expected")

            st.json(result["expected"])

        with c2:

            st.markdown("#### Actual")

            st.json(result["actual"])

        for error in result["errors"]:

            st.error(error)


st.divider()

st.subheader("Evaluation History")


try:

    history = get_evaluation_history()

    history_rows = []

    for item in history:

        history_rows.append({
            "Run ID": item["id"],
            "Created": item["created_at"],
            "Model": item["model_name"],
            "Passed": item["passed_cases"],
            "Failed": item["failed_cases"],
            "Pass Rate": item["metrics"].get(
                "pass_rate"
            )
        })

    history_df = pd.DataFrame(history_rows)

    st.dataframe(
        history_df,
        use_container_width=True,
        hide_index=True
    )

    if not history_df.empty:

        trend = history_df.sort_values("Run ID")

        st.line_chart(
            trend.set_index("Run ID")["Pass Rate"]
        )

except requests.RequestException as exc:

    st.error(str(exc))


st.caption(
    f"Model: {report['model_name']} | "
    f"Embedding: {report['embedding_model']} | "
    f"Run ID: {report['id']}"
)
