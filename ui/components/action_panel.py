# ui/components/action_panel.py
import streamlit as st

def action_panel(item, edited, approval_service, queue):
    st.subheader("Actions")

    sid = item["draft_id"]
    status = item.get("status", "pending")

    reviewer_key = f"reviewer__{sid}"
    note_key = f"note__{sid}"

    if reviewer_key not in st.session_state:
        st.session_state[reviewer_key] = item.get("reviewer", "")
    if note_key not in st.session_state:
        st.session_state[note_key] = ""

    st.text_input("Reviewer", key=reviewer_key)
    st.text_area("Review Note", height=100, key=note_key)

    # Disable status changes if approved or sent
    locked = status in ("approved", "sent")

    with st.form(key=f"actions_form_{sid}"):

        col1, col2, col3 = st.columns([1, 1, 1])

        save_btn = col1.form_submit_button("Save")

        approve_btn = col2.form_submit_button(
            "Approve",
            disabled=locked
        )

        reject_btn = col3.form_submit_button(
            "Reject",
            disabled=locked
        )

        review_btn = st.form_submit_button(
            "Send for Review",
            disabled=locked
        )

    reviewer = st.session_state[reviewer_key]
    note = st.session_state[note_key]

    try:
        if save_btn:
            approval_service.save_edited_message(queue, sid, edited)
            st.success("Saved.")
            st.rerun()

        if approve_btn:
            approval_service.save_edited_message(queue, sid, edited)
            approval_service.update_status(queue, sid, "approved", reviewer, note)
            st.success("Approved.")
            st.rerun()

        if reject_btn:
            approval_service.update_status(queue, sid, "rejected", reviewer, note)
            st.error("Rejected.")
            st.rerun()

        if review_btn:
            approval_service.update_status(queue, sid, "in_review", reviewer, note)
            st.info("Sent for Review.")
            st.rerun()

    except Exception as e:
        st.exception(e)

    st.markdown("---")
    st.caption(f"Status: {item.get('status','pending')}")
    st.caption(f"Reviewer: {item.get('reviewer','-')}")
    st.caption(f"Reviewed at: {item.get('reviewed_at','-')}")
