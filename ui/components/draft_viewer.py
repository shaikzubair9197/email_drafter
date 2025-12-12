import streamlit as st

def draft_viewer(item, read_only=False):
    """
    Displays a draft.
    - If read_only=True → final draft is shown but not editable
    - Otherwise → final draft is editable
    """

    sid = item["draft_id"]
    edit_key = f"edited__{sid}"

    # Initialize edited text only once
    if edit_key not in st.session_state:
        st.session_state[edit_key] = item.get("final_draft", "")

    # -----------------------------
    # READ-ONLY MODE (Approved)
    # -----------------------------
    if read_only:
        st.text_area(
            "Final Draft",
            st.session_state[edit_key],
            height=260,
            disabled=True
        )

        # Only attachments shown
        st.markdown("### Attachments")
        attachments = item.get("attachments", [])
        if attachments:
            for a in attachments:
                st.write(f"- {a}")
        else:
            st.write("_No attachments_")

        return st.session_state[edit_key]

    # -----------------------------
    # EDITABLE MODE
    # -----------------------------
    edited = st.text_area(
        "Edit Draft",
        key=edit_key,
        height=260
    )

    # Attachments
    st.markdown("### Attachments")
    attachments = item.get("attachments", [])
    if attachments:
        for a in attachments:
            st.write(f"- {a}")
    else:
        st.write("_No attachments_")

    return edited
