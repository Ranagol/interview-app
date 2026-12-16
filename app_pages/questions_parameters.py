"""Page: the same request twice, with default and with custom LLM settings, side by side."""

import streamlit as st
from openai import OpenAIError

from components.review_note import show_review_note
from interview_app.questions import send_request_to_llm
from interview_app.shared.constants import (
    DIFFICULTIES,
    LANGUAGES,
    MAX_TOKENS_DEFAULT,
    MAX_TOKENS_HIGHEST,
    MAX_TOKENS_LOWEST,
    REASONING_EFFORTS,
    VERBOSITIES,
)
from interview_app.shared.models import LLMResponse, ModelSettings
from interview_app.shared.prompts import ROLE_PROMPT

st.title(":material/tune: Tune parameters")
st.caption(
    "Send the same request twice: once with the model's default settings, once with your own. "
    "Both use the same prompt as the Generate page."
)

# Called here, not at the end of the file, so the note stays visible while the AI is writing
show_review_note("""
    - **Tasks:** Easy 8 (tune a setting and compare), Medium 1 (all settings, partly).
    - **Show:** set reasoning effort to high, click Generate both, and compare the tokens and the time.
""")



# Filled in further down, once we know what is being shown
showing = st.empty()

left, right = st.columns(2)
default_card = left.container(border=True)
custom_card = right.container(border=True)

with default_card:
    st.subheader("Default settings")
    st.caption(f"No settings sent: the model uses its own defaults (max tokens {MAX_TOKENS_DEFAULT}).")

with custom_card:
    st.subheader("Custom settings")
    reasoning_effort = st.segmented_control(
        "Reasoning effort", REASONING_EFFORTS, default="medium", required=True,
        key="reasoning_effort", help="How much the model thinks before answering.",
    )
    max_tokens = st.slider(
        "Max tokens", min_value=MAX_TOKENS_LOWEST, max_value=MAX_TOKENS_HIGHEST,
        value=MAX_TOKENS_DEFAULT, step=100, key="max_tokens",
        help="Upper limit for the answer, including the model's hidden reasoning. "
        "Too low and the answer is cut off.",
    )
    verbosity = st.segmented_control(
        "Verbosity", VERBOSITIES, default="medium", required=True,
        key="verbosity", help="How detailed and wordy the answer is.",
    )
    use_seed = st.checkbox(
        "Fixed seed", key="use_seed", help="The same seed gives (nearly) the same questions."
    )
    seed = st.number_input("Seed", min_value=0, value=42, step=1, key="seed", disabled=not use_seed)

# Pydantic checks the chosen values (model_validate takes the widgets' plain values)
settings = ModelSettings.model_validate({
    "reasoning_effort": reasoning_effort,
    "max_tokens": max_tokens,
    "verbosity": verbosity,
    "seed": int(seed) if use_seed else None,
})


# The inputs are created here, after the two cards, so they appear BELOW them on the page.
# But their code runs BEFORE the results code further down: Streamlit runs the script top to
# bottom, and a click must be saved before the results are drawn, or nothing would appear.
with st.container(border=True):
    # PHP starts selected, so one click on the button is enough; it can be unselected
    language = st.pills("Language", LANGUAGES, selection_mode="single", default="PHP")
    difficulty = st.segmented_control(
        "Difficulty", DIFFICULTIES, default="Medium", required=True
    )
    generate = st.button(
        "Generate both", type="primary", icon=":material/auto_awesome:", key="generate_both"
    )

if generate and not language:
    st.warning("Please choose a language.", icon=":material/warning:")

# Streamlit reruns this whole script on every click, and the button is only True in the
# one rerun caused by clicking it. So the experiment is saved in st.session_state (which
# survives reruns): the request, the settings used, and the two results. Every rerun draws
# from there, so the results stay until the next "Generate both".
if generate and language:
    st.session_state["tuned"] = {
        "language": language,
        "difficulty": difficulty,
        "settings": settings,
        "results": {},  # "default" / "custom" -> LLMResponse, or an error message (str)
    }

tuned = st.session_state.get("tuned")
if tuned:
    showing.caption(f"Showing: {tuned['difficulty']} · {tuned['language']}")
    used: ModelSettings = tuned["settings"]
    columns = [
        ("default", default_card, None, f"Used: the model's defaults · max tokens {MAX_TOKENS_DEFAULT}"),
        (
            "custom",
            custom_card,
            used,
            (
                f"Used: effort {used.reasoning_effort} · max tokens {used.max_tokens} · "
                f"verbosity {used.verbosity} · seed {used.seed if used.seed is not None else 'off'}"
            ),
        ),
    ]
    # The two requests run one after the other; each column shows its result when it's ready
    for key, card, column_settings, used_label in columns:
        with card:
            results = tuned["results"]
            # Ask the AI only if this column has no saved result yet. Errors are saved too,
            # so a failed call is not repeated on every click; the next "Generate both" retries.
            if key not in results:
                try:
                    with st.spinner("Writing questions..."):
                        results[key] = send_request_to_llm(
                            tuned["language"], tuned["difficulty"], ROLE_PROMPT, column_settings
                        )
                except RuntimeError as error:
                    results[key] = str(error)
                except OpenAIError as error:
                    results[key] = f"OpenRouter error: {error}"

            st.caption(used_label)
            result: LLMResponse | str = results[key]
            if isinstance(result, str):
                st.error(result, icon=":material/error:")
            else:
                st.markdown(
                    "\n".join(f"{i}. {q}" for i, q in enumerate(result.question_set.questions, start=1))
                )
                tokens = f"{result.output_tokens:,}" if result.output_tokens is not None else "?"
                st.caption(f"{tokens} output tokens · {result.response_time:.1f} s")
