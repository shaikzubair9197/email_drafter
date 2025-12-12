import streamlit as st

def sidebar_filters():
    st.sidebar.title("Filters")

    status = st.sidebar.radio(
        "Show drafts with status:",
        ["Pending", "Approved", "All"],
        index=0
    )

    search = st.sidebar.text_input("Search drafts")

    refresh = st.sidebar.button("Refresh")

    return status, search, refresh
