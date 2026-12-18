"""Page: you score question sets by pressing 1-5, then see your scores next to the judge's.

All the logic (which item is next, saving, comparing) is in evaluation/hand_scoring.py.
"""

import streamlit as st

from app_pages.components.review_note_fe import show_review_note
from app_pages.components.task_map_fe import HAND_SCORING
from evaluation.hand_scoring import (
    agreement_summary,
    compare_with_judge,
    criterion_texts,
    load_form,
    next_item,
    progress,
    save_score,
    undo_last_score,
)

st.title(":material/rate_review: Hand scoring")

show_review_note(HAND_SCORING)

form = load_form()
item = next_item(form)
scored, total = progress(form)
st.progress(scored / total, text=f"{scored} of {total}")

if item is not None:
    case_number, criterion = item
    case = form[case_number]

    st.subheader(f"{case['language']} · {case['difficulty']}")
    for number, question in enumerate(case["questions"], start=1):
        st.markdown(f"**Q{number}** {question}")

    st.markdown(criterion_texts()[criterion])

    # Pressing a number key (or clicking) saves the score; the page then shows the next item
    with st.container(horizontal=True):
        for score in range(1, 6):
            st.button(str(score), shortcut=str(score), on_click=save_score, args=(case_number, criterion, score))

# Back removes the last score, so a wrong key press can be fixed
st.button("Back", icon=":material/undo:", shortcut="Backspace", on_click=undo_last_score, disabled=scored == 0)

if item is None:
    rows = compare_with_judge(form)
    st.subheader("You vs the judge")
    st.table(agreement_summary(rows))
    st.dataframe(rows, hide_index=True)
