"""Component: a foldable note, pinned to the bottom of the screen, that says what a page demonstrates."""

import streamlit as st


def show_review_note(text: str) -> None:
    """Show the note, folded. Each page passes its own text (Markdown works)."""
    with st.bottom, st.expander("What this page demonstrates", icon=":material/info:"):
        st.markdown(text)
