import streamlit as st
from services.approval_service import ApprovalService

from ui.components.sidebar_filters import sidebar_filters
from ui.components.draft_list import draft_list
from ui.components.draft_viewer import draft_viewer
from ui.components.action_panel import action_panel

st.set_page_config(page_title="Email Draft Review", layout="wide")
st.title("Agentic Email Processor")
st.subheader("Draft Approval Dashboard")

# ---------------- LOAD SERVICE ----------------
service = ApprovalService()
queue = service.load_queue()

# ---------------- SIDEBAR FILTERS ----------------
status, search, refresh = sidebar_filters()

# Intent filter (NEW)
all_intents = sorted({d.get("intent", "Other") for d in queue})
intent_filter = st.sidebar.selectbox(
    "Filter by Intent",
    ["All Intents"] + all_intents,
    index=0
)

if refresh:
    st.rerun()


# ---------------- FILTER FUNCTION ----------------
def matches(draft):
    ds = draft.get("status", "pending")

    # Status filter
    if status == "Pending" and ds != "pending":
        return False
    if status == "Approved" and ds != "approved":
        return False

    # Intent filter
    if intent_filter != "All Intents" and draft.get("intent") != intent_filter:
        return False

    # Search filter
    if search:
        blob = (
            draft.get("intent", "")
            + draft.get("sub_intent", "")
            + draft.get("customer_data", {}).get("name", "")
            + draft.get("final_draft", "")
        ).lower()

        if search.lower() not in blob:
            return False

    return True


filtered = [d for d in queue if matches(d)]
filtered = sorted(filtered, key=lambda x: x.get("timestamp", ""), reverse=True)


# ---------------- HEADER SECTION ----------------
st.markdown("## Drafts")
st.markdown("---")

selected_id = draft_list(filtered)

if not selected_id:
    st.info("Select a draft to view.")
    st.stop()

draft = next(d for d in filtered if d["draft_id"] == selected_id)


# ---------------- HEADER ----------------
header_left, header_right = st.columns([3, 1.5])

with header_left:
    st.markdown(f"## {draft['intent']} → {draft['sub_intent']}")

with header_right:
    st.markdown("## Actions")


# ---------------- READ-ONLY IF APPROVED ----------------
is_read_only = draft.get("status") == "approved"
if is_read_only:
    st.info("This draft is approved — editing disabled.")


# ---------------- MAIN EDITOR + ACTION PANEL ----------------
editor_col, action_col = st.columns([3, 1.5], gap="large")

with editor_col:
    edited_text = draft_viewer(
        draft,
        read_only=is_read_only
    )

with action_col:
    if not is_read_only:
        action_panel(draft, edited_text, service, queue)
    else:
        st.write("No actions available for approved drafts.")

st.markdown("---")
