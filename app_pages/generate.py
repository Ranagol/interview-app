"""Page: the user picks languages and a difficulty, and gets 5 interview questions."""

import streamlit as st
from openai import OpenAIError

# Import the models, the button options, the prompt, the pricing functions,
# and the function that calls the AI
from interview_app.models import CostBreakdown, ModelPricing
from interview_app.options import DIFFICULTIES, LANGUAGES
from interview_app.pricing import calculate_cost, fetch_model_pricing
from interview_app.prompts import ROLE_PROMPT
from interview_app.question_generator import run_generation


# The price list rarely changes, so it is downloaded at most once an hour.
# Errors are not cached: if the download fails, the next request tries again.
@st.cache_data(ttl=3600, show_spinner=False)
def cached_pricing(model: str) -> ModelPricing:
    return fetch_model_pricing(model)


st.title(":material/quiz: Interview question generator")
st.caption("Practice for your next web developer interview with 5 fresh questions.")

with st.container(border=True):
    languages = st.pills("Languages", LANGUAGES, selection_mode="multi")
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
                result = run_generation(languages, difficulty, ROLE_PROMPT)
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
                "answer": result.answer,
                "languages": languages,
                "difficulty": difficulty,
                "cost": cost,
            }

# Draw the saved questions on every run, so they stay until the next "Generate"
if "generated" in st.session_state:
    generated = st.session_state["generated"]
    # Display the questions in a subheader and a numbered markdown list
    st.subheader(f"{generated['difficulty']} questions: {', '.join(generated['languages'])}")
    st.markdown(
        "\n".join(f"{i}. {q}" for i, q in enumerate(generated["answer"].questions, start=1))
    )
    # The cost of the request, in dollars with 7 decimals (the amounts are tiny).
    # "\$" because in Streamlit's Markdown, text between two "$" signs becomes a math formula.
    cost = generated["cost"]
    if cost:
        st.caption(
            f"{cost.input_tokens:,} input tokens · \\${cost.input_cost:.7f}  ·  "
            f"{cost.output_tokens:,} output tokens · \\${cost.output_cost:.7f}  ·  "
            f"**Total: \\${cost.total:.7f}**"
        )
    else:
        st.caption("Price unavailable")
