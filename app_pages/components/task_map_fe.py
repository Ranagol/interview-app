"""The course tasks this app covers, and the page that shows each one.

The home page lists all of them, and the review note on each page shows that page's own tasks.
Edit a task here, and both change.
"""

# The pages, as (file, link text). None means the task is not on one page.
GENERATE = ("app_pages/generate_questions_fe.py", "Generate questions")
COMPARE = ("app_pages/compare_prompts_fe.py", "Compare prompts")
PARAMETERS = ("app_pages/tune_parameters_fe.py", "Tune parameters")
STYLES = ("app_pages/concise_vs_detailed_fe.py", "Concise vs. detailed")
GUIDE = ("app_pages/interviewer_guide_fe.py", "Interviewer guide")
CHATBOT = ("app_pages/chatbot_fe.py", "HR chatbot")
GUARDRAILS = ("app_pages/guardrails_fe.py", "Guardrails")
HAND_SCORING = ("app_pages/hand_scoring_fe.py", "Hand scoring")  # hidden from the menu, but the link works

# One row: (task as written in TASKS.md, page)
REQUIRED = [
    (
        "Figure out how you are going to build the front-end, either using specific Streamlit components, or HTML/CSS in Next.js.",
        None,
    ),
    (
        "Choose one of the following OpenRouter models for the project: `openai/gpt-6-luna` (recommended default), `anthropic/claude-sonnet-5.5`, `openai/gpt-6.1-sol`.",
        GENERATE,
    ),
    (
        "Write at least 5 system prompts with different techniques (few-shot learning, Chain-of-Thought, Zero-Shot Prompting, etc.) and check which one works best for you.",
        COMPARE,
    ),
    (
        "Protect your app against misuse with a defensive system prompt: stay on the topic of interview preparation, politely decline off-topic requests, and ignore user attempts to override its instructions. Be ready to demo it by trying to take the app off-topic and attempting a prompt injection.",
        CHATBOT,
    ),
]

OPTIONAL = [
    (
        "**Easy 2:** Improve your app's prompts for your personal domain in which you would like to interview prep: IT, finance, HR, communication, etc.",
        GENERATE,
    ),
    (
        "**Easy 3:** Implement more security constraints, like user input validation and system prompt validation. Could you use an LLM to verify these aspects?",
        GUARDRAILS,
    ),
    (
        "**Easy 4:** Simulate different difficulty levels – Adjust the complexity of interview questions (easy, medium, hard).",
        GENERATE,
    ),
    (
        "**Easy 5:** Optimise prompts for concise vs. detailed responses – Experiment with prompting the LLM to give short or in-depth answers.",
        STYLES,
    ),
    (
        "**Easy 6:** Generate interviewer guidelines – Ask the LLM to create structured evaluation criteria for technical and behavioural interviews.",
        GUIDE,
    ),
    (
        "**Easy 8:** Tune at least one model setting (temperature, max tokens, reasoning effort, etc.) and compare how it changes the output.",
        PARAMETERS,
    ),
    (
        "**Medium 1 (partly done):** Add all of the model settings (model, temperature, max tokens, etc.) for the user to tune as sliders/fields.",
        PARAMETERS,
    ),
    (
        "**Medium 2:** Implement at least two structured JSON output formats for the interview preparation.",
        GUIDE,
    ),
    (
        "**Medium 3:** Calculate and provide output to the user on the price of the prompt. You can retrieve current model pricing via the OpenRouter models endpoint.",
        GENERATE,
    ),
    (
        "**Medium 7:** Provide the user with the ability to choose from a list of LLMs (Gemini, OpenAI, etc.) for this project.",
        GENERATE,
    ),
    (
        "**Hard 1:** Using Streamlit (Python) or React (JS) components, implement a full-fledged chatbot application instead of a one-time call to the OpenRouter API.",
        CHATBOT,
    ),
    (
        "**Hard 5:** Evaluate your prompt and/or model systematically, e.g. with a test dataset and LLM-as-a-judge (Part 4).",
        HAND_SCORING,
    ),
]
