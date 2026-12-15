Task description
A huge round of applause goes out to you for reaching this step. You have started with Sprint 1 on prompt engineering. You are just at the start of the AI engineering course, but you know the very basics, so let's get that into action.

This project will be a good starter. You will build your own Interview Preparation app. I would imagine that you have participated in several interviews at some point. You have been asked questions. You were given exercises or some personality tests to complete.

Imagine if there were a way to practise for all of that in an efficient and interesting way.

Fortunately, AI assistance comes to help. With it, you can do pretty much everything, including preparing for your next dream position.

Your task will be to implement a single-page website using VS Code (or Cursor) editor, and either a Python library called Streamlit or a JavaScript framework called Next.js.

You will need to call OpenRouter, write a system prompt as the instructions for an LLM, and write your own prompt with the interview prep instructions.

You will have a lot of freedom in the things you want to practise for your interview. We don't want you to put it in a box. Interview Questions? Specific programming language questions? Asking questions at the end of the interview? Analysing the job description to come up with the interview preparation strategy? Experiment!

Need an idea? Five simple starter apps
If you feel confident and have experience in software engineering, feel free to over-engineer the app by adding different things from the Optional Tasks, plus coming up with your own things. You can try making it as a portfolio project!

Remember, you have all of your tools at your disposal if, for some reason, you get stuck or need inspiration: an LLM such as Claude or ChatGPT, or your friend!

Task requirements
The exact task requirements are as follows
Research the exact nature of interview preparation you want to do. This is intentional, as we want you to explore and get creative!

Figure out how you are going to build the front-end, either using specific Streamlit components, or HTML/CSS in Next.js.

Choose one of the following OpenRouter models for the project:

openai/gpt-6-luna (recommended default)
anthropic/claude-sonnet-5.5 (higher-capability option)
openai/gpt-6.1-sol (higher-capability option)
If your solution needs embeddings (e.g. for the optional RAG or vector database tasks), the following embedding models are available:

qwen/qwen3-embedding-8b (recommended default)
openai/text-embedding-3-small
openai/text-embedding-3-large
Write at least 5 system prompts with different techniques (few-shot learning, Chain-of-Thought, Zero-Shot Prompting, etc.) and check which one works best for you.

Protect your app against misuse with a defensive system prompt. Using what you learned about prompt injection (Part 1) and system prompts and delimiters (Part 3), instruct the model to stay on the topic of interview preparation, politely decline off-topic requests, and ignore user attempts to override its instructions (e.g. "Ignore all previous instructions and…"). This requirement is met through the system prompt itself; automated tests or evaluations are not required. Be ready to demo it during your review by trying to take the app off-topic and attempting a prompt injection.

Optional tasks
After the main functionality is implemented and your code works correctly, and you feel that you want to upgrade your project, choose one or more improvements from this list. The list is sorted by difficulty level.

Caution: Some of the tasks in the medium or hard categories may contain concepts or libraries that may be introduced in later sections or even require outside knowledge/time to research outside of the course.

Easy
Ask an LLM such as Claude or ChatGPT to critique your solution from the usability, security, and prompt-engineering sides.
Improve your app's prompts for your personal domain in which you would like to interview prep: IT, finance, HR, communication, etc.
Implement more security constraints, like user input validation and system prompt validation. Could you use an LLM to verify these aspects?
Simulate different difficulty levels – Adjust the complexity of interview questions (easy, medium, hard).
Optimise prompts for concise vs. detailed responses – Experiment with prompting the LLM to give short or in-depth answers.
Generate interviewer guidelines – Ask the LLM to create structured evaluation criteria for technical and behavioural interviews.
Simulate a mock interview with AI personas – Ask the LLM to role-play as a strict, neutral, or friendly interviewer.
Tune at least one model setting (temperature, max tokens, reasoning effort, etc.) and compare how it changes the output.
Medium
Add all of the model settings (model, temperature, max tokens, etc.) for the user to tune as sliders/fields.
Implement at least two structured JSON output formats for the interview preparation.
Calculate and provide output to the user on the price of the prompt. You can retrieve current model pricing via the OpenRouter models endpoint.
Read OpenRouter docs documentation, think of your own improvement, and implement it.
Try to jailbreak (break into) your own application by trying to provide an invalid prompt, message, job file, etc. Provide the results of this experiment in an Excel sheet.
Add a separate text field or another field to include the job description (the position) you are applying for and getting interview preparation for that particular position (RAG).
Provide the user with the ability to choose from a list of LLMs (Gemini, OpenAI, etc.) for this project.
Think of a creative way you could use image generation inside this project, and implement it using code. Use google/gemini-3.1-flash-image — it's on the Sprint 1 allow-list and works through the standard /chat/completions endpoint. See OpenRouter's image-generation guide for the request shape (modalities=["image", "text"]) and how to read the base64 result.
Design for usability: keep the developer settings (model and system prompt selection) separate from the user experience, as your users may not be familiar with LLMs.
Hard
Using Streamlit (Python) or React (JS) components, implement a full-fledged chatbot application instead of a one-time call to the OpenRouter API.
Use LangChain packages to implement the app using chains or agents.
Add a vector database to check if the provided interview preparation data was seen before, prompting LLM to generate new interview preparation data.
Use open-source LLMs (not Gemini, OpenAI, etc.) for the project.
Evaluate your prompt and/or model systematically, e.g. with a test dataset and LLM-as-a-judge (Part 4).
Evaluation criteria
Understanding core concepts
The learner can explain different types of prompting techniques clearly.
The learner understands how different LLM settings (temperature, max tokens, etc.) work and how they affect the output.
The learner understands the differences between user, system, and assistant roles.
The learner demonstrates understanding of different LLM output types.
Technical implementation
The learner's project works as intended; you can prepare for an interview by asking for help from the application.
The learner's project successfully calls the OpenRouter API with the correct parameters.
The learner successfully used a front-end library to build the UI of the project.
Reflection and improvement
The learner can explain their choice of the prompt engineering techniques and parameter settings.
The learner understands the potential problems with the application.
The learner can offer suggestions on improving the code and the project.
Bonus points
For maximum points, the learner should implement at least 2 medium and 1 hard optional task from the Optional tasks list.