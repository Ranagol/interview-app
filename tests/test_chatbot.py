"""Tests for the chat logic: the whole history is sent on every turn, behind the HR system prompt."""

import pytest

from interview_app.chatbot_be import build_chat_messages, send_chat
from interview_app.shared.prompts_be import HR_CHAT_PROMPT

# A conversation after one full turn, plus the user's next question
HISTORY = [
    {"role": "user", "content": "How do I prepare for a PHP interview?"},
    {"role": "assistant", "content": "Start with the job ad."},
    {"role": "user", "content": "And what about salary questions?"},
]


def test_system_prompt_comes_first_then_the_history_in_order():
    messages = build_chat_messages(HISTORY)

    assert messages[0] == {"role": "system", "content": HR_CHAT_PROMPT}
    assert messages[1:] == HISTORY


def test_send_chat_sends_the_whole_history_and_returns_the_reply(fake_openrouter):
    fake_openrouter.content = "Research the salary range first."

    reply = send_chat(HISTORY)

    assert reply == "Research the salary range first."
    request = fake_openrouter.requests[0]
    assert request["model"] == "test-model"  # the default model from .env
    assert request["messages"] == [{"role": "system", "content": HR_CHAT_PROMPT}, *HISTORY]


def test_send_chat_raises_on_an_empty_reply(fake_openrouter):
    fake_openrouter.content = None

    with pytest.raises(RuntimeError, match="empty answer"):
        send_chat(HISTORY)
