"""Page: the user picks a language and a difficulty, and gets 5 interview questions."""

import os

import streamlit as st
from openai import OpenAIError

from components.review_note import show_review_note
from interview_app.questions import send_request_to_llm
from interview_app.shared.constants import DIFFICULTIES, LANGUAGES, MODELS

# Import the models, the button options, the prompt, the pricing functions,
# and the function that calls the AI
from interview_app.shared.models import CostBreakdown, ModelPricing
from interview_app.shared.pricing import calculate_cost, fetch_model_pricing
from interview_app.shared.prompts import ROLE_PROMPT


# The price list rarely changes, so it is downloaded at most once an hour.
# Errors are not cached: if the download fails, the next request tries again.
@st.cache_data(ttl=3600, show_spinner=False)
def cached_pricing(model: str) -> ModelPricing:
    return fetch_model_pricing(model)


# Badge color for each difficulty: easy is green, medium orange, hard red
DIFFICULTY_COLORS = {"Easy": "green", "Medium": "orange", "Hard": "red"}


st.title(":material/quiz: Interview question generator")
st.caption("Practice for your next web developer interview with 5 fresh questions.")

# Called here, not at the end of the file, so the note stays visible while the AI is writing
show_review_note("""
    - **Tasks:** required: an allowed OpenRouter model. Easy 2 (my domain), Easy 4 (difficulty levels), Medium 3 (price),
      Medium 4 (OpenRouter improvement, partly), Medium 7 (choose an LLM), Hard 4 (open-source LLMs, partly).
    - **Show:** generate Easy, then Hard. Point at the Model list and the cost line.
""")

# The dropdown starts on the model from .env. If that model is not in the list, it is added
# at the top, so the default still works.
env_model = os.environ.get("OPENROUTER_MODEL")
model_options = [env_model] + MODELS if env_model and env_model not in MODELS else MODELS

with st.container(border=True):
    model = st.selectbox(
        "Model",
        model_options,
        index=model_options.index(env_model) if env_model else 0,
        key="model",
        help="Which OpenRouter model writes the questions. Starts on the model from .env.",
    )
    # PHP starts selected, so one click on the button is enough; it can be unselected
    language = st.pills("Language", LANGUAGES, selection_mode="single", default="PHP")
    difficulty = st.segmented_control(
        "Difficulty", DIFFICULTIES, default="Medium", required=True
    )
    generate = st.button("Generate questions", type="primary", icon=":material/auto_awesome:")

# Streamlit reruns this whole script on every click, and the button is only True in the
# one rerun caused by clicking it. So the result is saved in st.session_state (which survives
# reruns, one per browser tab) and drawn from there on every run, not only after the click.
if generate:
    # A new attempt replaces the previous questions
    st.session_state.pop("generated", None)
    if not language:
        st.warning("Please choose a language.", icon=":material/warning:")
    else:
        try:
            with st.spinner("Writing your questions..."):
                result = send_request_to_llm(language, difficulty, ROLE_PROMPT, model=model)
        except RuntimeError as error:
            # Our own readable errors: missing settings or an empty answer
            st.error(str(error), icon=":material/error:")
        except OpenAIError as error:
            # Problems talking to OpenRouter: wrong key, unknown model, no internet, ...
            st.error(f"OpenRouter error: {error}", icon=":material/error:")
        else:
            # What the request cost: tokens used × the model's price per token.
            # If the price list can't be loaded, the questions are still shown, without a price.
            cost: CostBreakdown | None = None
            if result.input_tokens is not None and result.output_tokens is not None:
                try:
                    pricing = cached_pricing(result.model)
                    cost = calculate_cost(result.input_tokens, result.output_tokens, pricing)
                except RuntimeError:
                    pass
            # Save the questions together with the settings that produced them, and the cost
            st.session_state["generated"] = {
                "question_set": result.question_set,
                "language": language,
                "difficulty": difficulty,
                "model": result.model,
                "cost": cost,
            }

# Draw the saved questions on every run, so they stay until the next "Generate"
if "generated" in st.session_state:
    generated = st.session_state["generated"]
    st.subheader("Your questions")
    # Colored badges show the settings that produced the questions:
    # the difficulty in its traffic-light color, the language in blue
    badges = [f":{DIFFICULTY_COLORS[generated['difficulty']]}-badge[{generated['difficulty']}]"]
    badges.append(f":blue-badge[{generated['language']}]")
    st.markdown(" ".join(badges))
    # One bordered card per question, so each reads like a separate practice card
    for i, question in enumerate(generated["question_set"].questions, start=1):
        with st.container(border=True):
            st.caption(f"Question {i}")
            st.markdown(question)
    # The cost of the request, in dollars with 7 decimals (the amounts are tiny).
    # "\$" because in Streamlit's Markdown, text between two "$" signs becomes a math formula.
    # The model is named too: the questions stay on screen after another model is picked.
    cost = generated["cost"]
    written_by = f"Written by {generated['model']}"
    if cost:
        st.caption(
            f"{written_by}  ·  "
            f"{cost.input_tokens:,} input tokens · \\${cost.input_cost:.7f}  ·  "
            f"{cost.output_tokens:,} output tokens · \\${cost.output_cost:.7f}  ·  "
            f"**Total: \\${cost.total:.7f}**"
        )
    else:
        st.caption(f"{written_by}  ·  Price unavailable")
