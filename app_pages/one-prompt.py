"""Page: the user picks languages and a difficulty, and gets 5 interview questions."""

import os

import streamlit as st
from openai import OpenAIError

from interview_app.constants import DIFFICULTIES, LANGUAGES, MODELS

# Import the models, the button options, the prompt, the pricing functions,
# and the function that calls the AI
from interview_app.models import CostBreakdown, ModelPricing
from interview_app.pricing import calculate_cost, fetch_model_pricing
from interview_app.prompts import ROLE_PROMPT
from interview_app.question_generator import send_request_to_llm


# The price list rarely changes, so it is downloaded at most once an hour.
# Errors are not cached: if the download fails, the next request tries again.
@st.cache_data(ttl=3600, show_spinner=False)
def cached_pricing(model: str) -> ModelPricing:
    return fetch_model_pricing(model)


# Badge color for each difficulty: easy is green, medium orange, hard red
DIFFICULTY_COLORS = {"Easy": "green", "Medium": "orange", "Hard": "red"}


st.title(":material/quiz: Interview question generator")
st.caption("Practice for your next web developer interview with 5 fresh questions.")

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
    languages = st.pills("Languages", LANGUAGES, selection_mode="multi", default=["PHP"])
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
    if not languages:
        st.warning("Please choose at least one language.", icon=":material/warning:")
    else:
        try:
            with st.spinner("Writing your questions..."):
                result = send_request_to_llm(languages, difficulty, ROLE_PROMPT, model=model)
        except RuntimeError as error:
            # Our own readable errors: missing settings or an empty answer
            st.error(str(error), icon=":material/error:")
        except OpenAIError:
            # Problems talking to OpenRouter: wrong key, unknown model, no internet, ...
            st.error("Could not reach OpenRouter.", icon=":material/error:")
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
                "languages": languages,
                "difficulty": difficulty,
                "model": result.model,
                "cost": cost,
            }

# Draw the saved questions on every run, so they stay until the next "Generate"
if "generated" in st.session_state:
    generated = st.session_state["generated"]
    st.subheader("Your questions")
    # Colored badges show the settings that produced the questions:
    # the difficulty in its traffic-light color, each language in blue
    badges = [f":{DIFFICULTY_COLORS[generated['difficulty']]}-badge[{generated['difficulty']}]"]
    badges += [f":blue-badge[{language}]" for language in generated["languages"]]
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
