
import streamlit as st
import requests

from api_client import (
    get_tickets,
    get_ticket,
    get_ticket_stats,
    update_ticket_status,
    run_triage,
    get_triage,
    generate_rag_draft,
    get_rag_draft
)

st.set_page_config(
    page_title="TrustDesk Enterprise",
    page_icon="🎧",
    layout="wide"
)


st.title("TrustDesk Enterprise")

st.caption(
    "AI-powered Customer Support Operations"
)


# Dashboard statistics

try:

    stats = get_ticket_stats()

except requests.RequestException as exc:

    st.error(f"Unable to connect to TrustDesk API: {exc}")

    st.stop()


col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Tickets",
    stats["total"]
)

col2.metric(
    "Open",
    stats["open"]
)

col3.metric(
    "In Progress",
    stats["in_progress"]
)

col4.metric(
    "Resolved",
    stats["resolved"]
)


st.divider()


# Ticket filters

filter1, filter2 = st.columns([1, 3])

with filter1:

    status = st.selectbox(
        "Filter by status",
        [
            "all",
            "open",
            "in_progress",
            "pending",
            "resolved",
            "closed"
        ]
    )

with filter2:

    search = st.text_input(
        "Search tickets",
        placeholder="Ticket ID, subject or description"
    )


# Retrieve ticket list

try:

    tickets = get_tickets(
        status=None if status == "all" else status,
        search=search or None
    )

except requests.RequestException as exc:

    st.error(f"Unable to retrieve tickets: {exc}")

    st.stop()


if not tickets:

    st.info("No tickets found.")

    st.stop()


# Ticket selection

left, right = st.columns([1, 2])


with left:

    st.subheader("Support Tickets")

    st.caption(f"{len(tickets)} tickets found")

    ticket_map = {
        ticket["ticket_id"]: ticket
        for ticket in tickets
    }

    selected_ticket_id = st.radio(
        "Select a ticket",
        options=list(ticket_map.keys()),
        format_func=lambda ticket_id: (
            f"{ticket_id} | "
            f"{ticket_map[ticket_id]['subject']}"
        ),
        label_visibility="collapsed"
    )


# Retrieve selected ticket details

try:

    ticket = get_ticket(selected_ticket_id)

except requests.RequestException as exc:

    st.error(f"Unable to retrieve ticket: {exc}")

    st.stop()


with right:

    st.subheader(ticket["subject"])

    st.caption(
        f"{ticket['ticket_id']} | "
        f"{ticket['channel']} | "
        f"{ticket['created_at']}"
    )

    st.write("**Status:**", ticket["status"])

    st.info(ticket["body"])

    customer = ticket["customer"]

    order = ticket["order"]


    # Customer and order information

    customer_col, order_col = st.columns(2)


    with customer_col:

        with st.container(border=True):

            st.markdown("#### Customer Details")

            st.write("**Name:**", customer["name"])

            st.write("**Customer ID:**", customer["customer_id"])

            st.write("**Email:**", customer["email"])

            st.write("**Tier:**", customer["tier"])

            st.write("**Country:**", customer["country"])

            if customer["verified"]:

                st.success("Verified Customer")

            else:

                st.warning("Unverified Customer")


    with order_col:

        with st.container(border=True):

            st.markdown("#### Order Details")

            if order:

                st.write("**Order ID:**", order["order_id"])

                st.write("**Status:**", order["status"])

                st.write(
                    "**Total:**",
                    f"{order['currency']} {order['total']}"
                )

                st.write(
                    "**Payment:**",
                    order["payment_status"]
                )

                st.write(
                    "**Tracking:**",
                    order["tracking_number"] or "N/A"
                )

                st.write(
                    "**Return eligible until:**",
                    order["eligible_return_until"] or "N/A"
                )

            else:

                st.info("No associated order")


    # Order items

    if order and order["items"]:

        st.markdown("#### Order Items")

        st.dataframe(
            order["items"],
            hide_index=True,
            use_container_width=True
        )


    # Ticket status update

    st.markdown("#### Update Ticket Status")

    statuses = [
        "open",
        "in_progress",
        "pending",
        "resolved",
        "closed"
    ]

    new_status = st.selectbox(
        "Ticket status",
        statuses,
        index=statuses.index(ticket["status"]),
        key=f"status_{selected_ticket_id}"
    )

    if st.button(
        "Update Status",
        key=f"update_{selected_ticket_id}"
    ):

        try:

            update_ticket_status(
                selected_ticket_id,
                new_status
            )

            st.rerun()

        except requests.RequestException as exc:

            st.error(f"Status update failed: {exc}")


    st.divider()


    # AI triage placeholder

    # with st.container(border=True):

    #     st.subheader("AI Ticket Triage")

    #     t1, t2, t3, t4 = st.columns(4)

    #     t1.metric("Category", "—")
    #     t2.metric("Priority", "—")
    #     t3.metric("Sentiment", "—")
    #     t4.metric("Escalation", "—")

    #     st.button(
    #         "Run AI Triage",
    #         type="primary",
    #         disabled=True
    #     )

    #     st.caption(
    #         "AI triage will be enabled in the next module."
    #     )

    # AI Ticket Triage

    with st.container(border=True):

        st.subheader("AI Ticket Triage")

        triage = None

        try:

            triage = get_triage(selected_ticket_id)

        except requests.RequestException as exc:

            st.error(f"Unable to load triage: {exc}")


        if st.button(
            "Run AI Triage",
            type="primary",
            key=f"triage_{selected_ticket_id}"
        ):

            with st.spinner(
                "Gemini is analysing the ticket..."
            ):

                try:

                    run_triage(selected_ticket_id)

                    st.rerun()

                except requests.RequestException as exc:

                    st.error(f"AI triage failed: {exc}")


        if triage:

            t1, t2, t3, t4 = st.columns(4)

            t1.metric(
                "Category",
                triage["category"]
                .replace("_", " ")
                .title()
            )

            t2.metric(
                "Priority",
                triage["priority"].title()
            )

            t3.metric(
                "Sentiment",
                triage["sentiment"].title()
            )

            t4.metric(
                "Escalation",
                "Yes" if triage["requires_escalation"]
                else "No"
            )


            if triage["prompt_injection_detected"]:

                st.error(
                    "Potential prompt injection detected."
                )


            if triage["requires_escalation"]:

                st.warning(
                    "Human review is required."
                )

            else:

                st.success(
                    "No immediate escalation required."
                )


            st.markdown("**AI Explanation**")

            st.write(triage["reasoning"])

            st.caption(
                f"Model: {triage['model_name']} | "
                f"Processed: {triage['created_at']}"
            )

        else:

            st.info(
                "This ticket has not been triaged yet."
            )


    # RAG placeholder

    # with st.container(border=True):

    #     st.subheader("Policy Retrieval")

    #     st.button(
    #         "Retrieve Relevant Policies",
    #         disabled=True
    #     )

    #     st.subheader("AI Suggested Answer")

    #     st.info(
    #         "Policy-grounded answers will be available "
    #         "after implementing the RAG pipeline."
    #     )


    # Policy Retrieval and RAG Answer

    with st.container(border=True):

        st.subheader("AI Recommended Resolution")

        draft = None

        try:

            draft = get_rag_draft(
                selected_ticket_id
            )

        except requests.RequestException as exc:

            st.error(
                f"Unable to load draft: {exc}"
            )

        if st.button(
            "Generate AI Reply",
            type="primary",
            disabled=triage is None,
            key=f"rag_{selected_ticket_id}"
        ):

            with st.spinner(
                "Retrieving policies and generating reply..."
            ):

                try:

                    generate_rag_draft(
                        selected_ticket_id
                    )

                    st.rerun()

                except requests.RequestException as exc:

                    st.error(
                        f"RAG generation failed: {exc}"
                    )

        if triage is None:

            st.info(
                "Run AI triage before generating a reply."
            )

        if draft:

            c1, c2 = st.columns(2)

            c1.metric(
                "Policy Evidence",
                "Sufficient"
                if draft["sufficient_evidence"]
                else "Insufficient"
            )

            c2.metric(
                "Escalation",
                "Required"
                if draft["requires_escalation"]
                else "Not Required"
            )

            if draft["requires_escalation"]:

                st.warning(
                    "Human review is required."
                )

            st.markdown("#### Suggested Customer Reply")

            st.text_area(
                "Draft reply",
                value=draft["answer"],
                height=180,
                key=(
                    f"draft_{selected_ticket_id}_"
                    f"{draft['id']}"
                )
            )

            st.markdown("#### Policy Citations")

            if draft["citations"]:

                for citation in draft["citations"]:

                    with st.expander(
                        citation["document_id"]
                        + " | Chunk "
                        + str(citation["chunk_id"])
                    ):

                        st.write(
                            citation["supporting_quote"]
                        )

            else:

                st.info(
                    "No supporting policy citations."
                )

            st.markdown("#### Recommended Actions")

            for action in draft["recommended_actions"]:

                st.write(
                    action.replace("_", " ").title()
                )

                if action != "escalate_to_human":

                    st.warning(
                        "Human approval required. "
                        "Action has not been executed."
                    )

            with st.expander("AI Execution Details"):

                st.write(
                    "Reasoning:",
                    draft["reasoning"]
                )

                st.write(
                    "Retrieved documents:",
                    draft["retrieved_documents"]
                )

                st.write(
                    "Guardrail:",
                    draft["guardrail_status"]
                )

                st.write(
                    "Model:",
                    draft["model_name"]
                )

                st.write(
                    "Created:",
                    draft["created_at"]
                )

        elif triage:

            st.info(
                "No AI reply has been generated yet."
            )
