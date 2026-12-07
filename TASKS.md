# Optional Tasks
 

 
---
 
## Easy
 
1. Ask an LLM such as Claude or ChatGPT to critique your solution from the usability, security, and prompt-engineering sides.
2. Improve your app's prompts for your personal domain in which you would like to interview prep: IT, finance, HR, communication, etc.
3. Implement more security constraints, like user input validation and system prompt validation. Could you use an LLM to verify these aspects?
4. **Simulate different difficulty levels** – Adjust the complexity of interview questions (easy, medium, hard).
5. **Optimise prompts for concise vs. detailed responses** – Experiment with prompting the LLM to give short or in-depth answers.
6. **Generate interviewer guidelines** – Ask the LLM to create structured evaluation criteria for technical and behavioural interviews.
7. **Simulate a mock interview with AI personas** – Ask the LLM to role-play as a strict, neutral, or friendly interviewer.
8. Tune at least one model setting (temperature, max tokens, reasoning effort, etc.) and compare how it changes the output.
 
---
 
## Medium
 
1. Add all of the model settings (model, temperature, max tokens, etc.) for the user to tune as sliders/fields.
2. Implement at least two structured JSON output formats for the interview preparation.
3. Calculate and provide output to the user on the price of the prompt. You can retrieve current model pricing via the [OpenRouter models endpoint](https://openrouter.ai/api/v1/models).
4. Read the [OpenRouter docs](https://openrouter.ai/docs/quickstart), think of your own improvement, and implement it.
5. Try to jailbreak (break into) your own application by trying to provide an invalid prompt, message, job file, etc. Provide the results of this experiment in an Excel sheet.
6. Add a separate text field or another field to include the job description (the position) you are applying for and getting interview preparation for that particular position (RAG).
7. Provide the user with the ability to choose from a list of LLMs (Gemini, OpenAI, etc.) for this project.
8. Think of a creative way you could use image generation inside this project, and implement it using code. Use `google/gemini-3.1-flash-image` — it's on the Sprint 1 allow-list and works through the standard `/chat/completions` endpoint. See OpenRouter's [image-generation guide](https://openrouter.ai/docs/guides/overview/multimodal/image-generation) for the request shape (`modalities=["image", "text"]`) and how to read the base64 result.
9. **Design for usability:** keep the developer settings (model and system prompt selection) separate from the user experience, as your users may not be familiar with LLMs.
 
---
 
## Hard
 
1. Using Streamlit (Python) or React (JS) components, implement a full-fledged chatbot application instead of a one-time call to the OpenRouter API.
2. Use open-source LLMs (not Gemini, OpenAI, etc.) for the project.
3. Evaluate your prompt and/or model systematically, e.g. with a test dataset and LLM-as-a-judge (Part 4).
 