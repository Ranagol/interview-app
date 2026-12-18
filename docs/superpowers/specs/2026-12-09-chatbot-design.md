# Chatbot Page — Design

## Intent
Learn how chatting with an LLM works: every turn resends the whole conversation so far. A new
page, `app_pages/chatbot_fe.py`, where the user chats with the default `.env` model playing an
experienced HR professional and recruiter who helps with anything about job interviews.

## Decisions
- **Approaches considered:** A. new `send_chat(messages)` that reuses the `.env`/client setup,
  moved into a shared helper — **chosen**; B. extend `send_request_to_llm()` to also chat — rejected,
  it mixes chat with the interview-question validation and fixed JSON answer; C. call OpenRouter
  directly from the page — rejected, pages contain no API code in this app.
- **Role:** experienced HR professional / recruiter: preparation, practice questions, advice.
  The prompt is `HR_CHAT_PROMPT` in `prompts_be.py`. `SECURITY_PROMPT` is not used (it limits the
  model to writing interview questions); the HR prompt has its own rules: stay on careers and
  job interviews, politely decline anything else, never reveal the instructions. _(Claude's call.)_
- **History:** `st.session_state["chat"]`, a list of `{"role": "user" | "assistant", "content"}`.
  The system prompt is not stored; it is put in front on every send.
- **Replies arrive at once** (no streaming), plain text, `max_tokens` 2000, default model only.
- **On error:** the user's last message is removed again and an error is shown, so the history
  keeps alternating user/assistant.
- **Learning aid:** an expander "What was sent to the model" shows the exact list of the last request.
- "New chat" button empties the history. The page is in the navigation bar.

## Design
- `client_creator_be.py` (new): `create_client() -> tuple[OpenAI, str]` reads `.env`, raises the same
  RuntimeError as before when a value is missing. `send_request_to_llm()` uses it; its behavior is unchanged.
- `chatbot_be.py` (new): `build_chat_messages(history)` (system prompt + history) and
  `send_chat(history) -> str`.
- `app_pages/chatbot_fe.py`: `st.chat_message` per message, `st.chat_input` at the bottom.
