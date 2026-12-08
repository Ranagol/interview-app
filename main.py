import os

import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

# Read variables from .env into os.environ
load_dotenv()  

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    # Now we read the API key from the environment variable
    api_key=os.environ["OPENROUTER_API_KEY"],
)

# Define the parameters for the API call
response = client.chat.completions.create(
    model="openai/gpt-6-luna",  # Specify the model to use
    messages=[
        {"role": "system", "content": "You are a knowledgeable assistant."},
        {"role": "user", "content": "Please just greet me with a friendly message."},
        
    ],
    max_tokens=1000,  # Cap total output tokens
)

# Display the model's response in the Streamlit app
st.markdown(response.choices[0].message.content)






