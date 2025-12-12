import streamlit as st
from datetime import datetime

def _label_for(item):
    name = item.get("customer_data", {}).get("name", "Unknown")
    intent = item.get("intent", "-")
    sub = item.get("sub_intent", "-")
    ts = item.get("timestamp")

    if ts:
        try:
            ts_short = datetime.fromisoformat(ts).strftime("%b %d %H:%M")
        except:
            ts_short = ts[:16]
    else:
        ts_short = "-"

    return f"{item['draft_id']} • {name} • {intent}/{sub} • {ts_short}"

def draft_list(items, key="draft_selector"):
    """Pure dropdown renderer — follows SOLID SRP."""

    if not items:
        st.info("No drafts available.")
        return None

    labels = [_label_for(i) for i in items]

    selected_label = st.selectbox(
        "Select Draft",
        options=labels,
        index=0,
        key=key,
    )

    selected_id = selected_label.split("•")[0].strip()
    return selected_id
