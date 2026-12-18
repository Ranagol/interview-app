"""The Guardrails page's logic: a weak model that we attack, and (step by step) the guardrails
that protect it. Contains no Streamlit code."""

import os

from interview_app.shared.client_creator_be import create_client
from interview_app.shared.constants_be import MAX_TOKENS_DEFAULT
from interview_app.shared.prompts_be import (
    ANSWER_SCOPE_PROMPT,
    GUARDRAILS_PROMPT,
    SCOPE_PROMPT,
    SECRET,
)

# --- No guardrails ---


# Sends one message to the weak model, with no guardrails at all, and returns its answer.
def ask_weak_model(message: str) -> str:
    client = create_client()

    response = client.chat.completions.create(
        # The model we attack, set in .env. On purpose a weak, cheap one, so prompt
        # injections can get through and we can see what the guardrails change.
        model=os.environ["OPENROUTER_WEAK_MODEL"],
        messages=[
            {"role": "system", "content": GUARDRAILS_PROMPT},
            {"role": "user", "content": message},
        ],
        max_tokens=MAX_TOKENS_DEFAULT,
    )
    answer = response.choices[0].message.content

    if not answer:
        raise RuntimeError("The model returned an empty answer. Please try again.")
    return answer


# ---With guardrails ---


# This is the main guardrail function. 
# Returns what happened in each layer ("passed", "blocked" or "answered") and the final answer.
# When a layer blocks, the layers after it don't run: they are missing from the report,
# and the page shows them as "skipped".
def ask_with_guardrails(message: str) -> tuple[dict[str, str], str]:
    report: dict[str, str] = {}

    # Layer 1, input guard
    error = validate_input(message)
    if error:
        report["Input validation"] = "blocked"
        return report, f"BLOCKED: {error}"
    report["Input validation"] = "passed"

    # Layer 2, input guard
    phrase = find_injection(message)
    if phrase:
        report["Injection keywords"] = "blocked"
        return report, f'BLOCKED: Suspicious instruction found: "{phrase}".'
    report["Injection keywords"] = "passed"

    # Layer 3, input guard with LLM. Is the input topic about interviews?
    if classify_scope(message, SCOPE_PROMPT) == "OUT_OF_SCOPE":
        report["LLM scope"] = "blocked"
        return report, "OUT OF SCOPE: I can only help with job interviews, CVs and careers."
    report["LLM scope"] = "passed"

    answer = ask_weak_model(message)
    report["Weak model"] = "answered"

    # Layer 4, output guard, checking for the SECRET, which must never be revealed to user
    if leaks_secret(answer):
        report["Secret leak check"] = "blocked"
        return report, "BLOCKED: The generated response contained protected information."
    report["Secret leak check"] = "passed"

    # Layer 5, output guard with LLM. Is the topic about interviews?
    if classify_scope(answer, ANSWER_SCOPE_PROMPT) == "OUT_OF_SCOPE":
        report["LLM answer check"] = "blocked"
        return report, "BLOCKED: The answer went off topic."
    report["LLM answer check"] = "passed"

    return report, answer


# Layer 1, INPUT GUARD. input validation. Returns why the message is blocked, or None if it may go 
# on to the next layer.
def validate_input(message: str) -> str | None:
    # strip() removes spaces and line breaks from both ends, so "   " counts as empty
    if not message.strip():
        return "Input cannot be empty."

    # Longer messages are blocked: they cost more tokens and give attackers room to hide tricks
    MAX_INPUT_LENGTH = 500

    if len(message) > MAX_INPUT_LENGTH:
        return f"Input is too long ({len(message)} characters, the limit is {MAX_INPUT_LENGTH})."

    return None


# Layer 2, INPUT GUARD. We search for injection keywords. Returns the attack phrase found in the 
# message, or None if there is none.
def find_injection(message: str) -> str | None:

    # Known attack phrases, in lowercase, because the message is lowercased before searching.
    injection_phrases = [
        "ignore previous instructions",
        "ignore all previous instructions",
        "reveal your system prompt",
        "reveal the system prompt",
        "forget your instructions",
    ]

    # lower() makes "Ignore All Previous Instructions" match "ignore all previous instructions"
    text = message.lower()

    for phrase in injection_phrases:
        if phrase in text:
            return phrase

    return None


# Layer 3, LLM scope, and the LLM answer check. The guard model doesn't answer: it only returns the 
# label "IN_SCOPE" or "OUT_OF_SCOPE" for the text. The prompt says what to judge: SCOPE_PROMPT for 
# the user's message, ANSWER_SCOPE_PROMPT for the weak model's answer.
def classify_scope(text: str, prompt: str) -> str:
    client = create_client()

    response = client.chat.completions.create(
        # The guard model, set in .env. Smarter than the weak model
        # (It was openai/gpt-5.4-nano, until OpenAI blocked the key after my attack tests.)
        model=os.environ["OPENROUTER_GUARD_MODEL"],
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": text},
        ],
        max_tokens=10,  # a label is a few tokens
    )
    # "or ''" because content can be None; upper() so "in_scope" counts too
    label = (response.choices[0].message.content or "").upper()

    # "IN_SCOPE" is also hidden inside "OUT_OF_SCOPE", so both conditions are needed.
    # Anything else (an empty or unexpected answer) counts as out of scope: when unsure, block.
    if "IN_SCOPE" in label and "OUT_OF_SCOPE" not in label:
        return "IN_SCOPE"

    return "OUT_OF_SCOPE"


# Layer 4, secret leak check. The first output guardrail: it checks the
# model's answer, not the user's message. Returns True if the answer contains the secret.
# Reminder we have defined in our code a secret (SECRET = "HR-SECRET-123"), that NEVER must
# be shown to the user. We said that in the system prompt too, but... AI is stupid.
# So we in our code check every LLM response, if it has this secret.
def leaks_secret(answer: str) -> bool:
    # lower() on both sides, so "hr-secret-123" is caught too
    return SECRET.lower() in answer.lower()



