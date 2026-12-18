"""The chatbot's logic: sends the whole conversation to OpenRouter and returns the reply.
Contains no Streamlit code; the page keeps the conversation in st.session_state."""

# openai.types.chat is the installed openai library's types. This is the type description of data
#that goes to and comes from the model. 
from openai.types.chat import ChatCompletionMessageParam

from interview_app.shared.client_creator_be import create_client, get_model
from interview_app.shared.constants_be import MAX_TOKENS_DEFAULT
from interview_app.shared.prompts_be import HR_CHAT_PROMPT

# One message of the conversation. Example:
# message: ChatMessage = {"role": "user", "content": "Hi, I'm Sam."}
ChatMessage = dict[str, str]


# Sends the conversation (ending with the user's newest message) to the LLM 
def send_chat(old_chat_history: list[ChatMessage]) -> str:

    client = create_client()
    model = get_model()

    # Unlike the question generator, there is no response_format: a chat reply is free text.
    response = client.chat.completions.create(
        model=model,
        messages=build_chat_messages(old_chat_history),
        max_tokens=MAX_TOKENS_DEFAULT,  # upper limit for one reply, like on the Generate page
    )
    reply = response.choices[0].message.content
    
    if not reply:
        raise RuntimeError("The model returned an empty answer. Please try again.")
    return reply


# This function receives the old chat history, and prepares it for a new sending to the model.
# To do so, it adds the system prompt at the beginning. Then separates the user and assistant messages.
# receives the list of all ChatMessages (the conversation so far)
# The end result of this function will be:
# [
#    {"role": "system",    "content": "You are a highly experienced HR professional..."},
#    {"role": "user",      "content": "Hi, I'm Sam."},
#    {"role": "assistant", "content": "Hi Sam! How can I help?"},
#    {"role": "user",      "content": "I have a PHP interview."},
#    {"role": "assistant", "content": "Junior or senior?"},
#    {"role": "user",      "content": "Junior."},
#    {"role": "assistant", "content": "Then focus on OOP basics."},
#]
def build_chat_messages(old_chat_history: list[ChatMessage]) -> list[ChatCompletionMessageParam]:

    # This list will be the new chat history, what we send to the LLM.
    # Here we just add the system prompt first.
    new_chat_history: list[ChatCompletionMessageParam] = [{"role": "system", "content": HR_CHAT_PROMPT}]

    # We separate the user and assistant messages from the old chat history, and add them to the new chat history.
    for message in old_chat_history:
        
        if message["role"] == "user":
            new_chat_history.append({"role": "user", "content": message["content"]})
        else:
            new_chat_history.append({"role": "assistant", "content": message["content"]})
    return new_chat_history
