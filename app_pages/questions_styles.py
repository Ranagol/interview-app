"""Page: the same request twice, with a concise and a detailed question style, side by side."""

import streamlit as st
from openai import OpenAIError

from components.review_note import show_review_note
from interview_app.questions import send_request_to_llm
from interview_app.shared.constants import DIFFICULTIES, LANGUAGES
from interview_app.shared.models import LLMResponse
from interview_app.shared.prompts import CONCISE_STYLE, DETAILED_STYLE, ROLE_PROMPT


# Shows one AI answer: the numbered questions, and under them how long they are
# and what that cost in tokens and time (this is the measurement of the experiment).
def show_questions(result: LLMResponse) -> None:

    # Extract the questions from the LLMResponse object
    questions = result.question_set.questions

    # number each question, turn each into a line like "1. question", join the lines with line breaks, and show the result as a Markdown numbered list.
    st.markdown("\n".join(f"{i}. {q}" for i, q in enumerate(questions, start=1)))

    words = sum(len(q.split()) for q in questions) / len(questions)
    tokens = f"{result.output_tokens:,}" if result.output_tokens is not None else "?"

    # Display the average number of words per question, the number of output tokens, and the response time in seconds.
    st.caption(
        f"{words:.1f} words per question · {tokens} output tokens · "
        f"{result.response_time:.1f} s"
    )


st.title(":material/short_text: Concise vs. detailed")
st.caption(
    "Send the same request twice: once asking for short, concise questions, once for detailed ones. "
    "Only one instruction in the prompt is different."
)

# Called here, not at the end of the file, so the note stays visible while the AI is writing
show_review_note("""
    - **Tasks:** Easy 5 (concise vs. detailed responses).
    - **Show:** click Generate both and compare words per question, tokens and time.
""")

# Display the language + difficulty + "Generate both" button
with st.container(border=True):
    # PHP starts selected, so one click on "Generate both" is enough; it can be unselected
    language = st.pills("Language", LANGUAGES, selection_mode="single", default="PHP")
    difficulty = st.segmented_control(
        "Difficulty", DIFFICULTIES, default="Medium", required=True
    )
    generate = st.button(
        "Generate both", type="primary", icon=":material/auto_awesome:", key="generate_styles"
    )


if generate and not language:
    st.warning("Please choose a language.", icon=":material/warning:")
elif generate and language:
    try:
        with st.spinner("Writing questions..."):

            # Here we send the concise and detailed requests to the LLM
            concise = send_request_to_llm(language, difficulty, f"{ROLE_PROMPT}\n\n{CONCISE_STYLE}")
            detailed = send_request_to_llm(language, difficulty, f"{ROLE_PROMPT}\n\n{DETAILED_STYLE}")

        # We save the LLMResponse objects in the session state
        st.session_state["comparison"] = {
            "language": language,
            "difficulty": difficulty,
            "concise": concise,
            "detailed": detailed,
        }
    except RuntimeError as error:
        st.error(str(error), icon=":material/error:")
    except OpenAIError as error:
        st.error(f"OpenRouter error: {error}", icon=":material/error:")

# comparison is initially None. Once the user clicks "Generate both", then we store here the LLMResponse 
comparison = st.session_state.get("comparison")

# And once we have LLM response, then we can display it...
if comparison:
    st.caption(f"Showing: {comparison['difficulty']} · {comparison['language']}")

    # st.columns(2) returns a list of 2 columns; the 1st goes into concise_column, the 2nd into detailed_column.
    concise_column, detailed_column = st.columns(2)

    with concise_column.container(border=True):
        st.subheader("Concise")
        show_questions(comparison["concise"])

    with detailed_column.container(border=True):
        st.subheader("Detailed")
        show_questions(comparison["detailed"])
