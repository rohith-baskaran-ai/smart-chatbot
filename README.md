# Smart Chatbot

A CLI chatbot I built while learning LLM APIs. Uses Groq's free API with Llama3.

Started with a basic API call on Day 1 and ended up with something that actually
feels like a real chatbot — memory, tool use, streaming, the works.

## What it can do

- Remembers everything in the conversation
- Calls real functions when needed (weather, salary calculator)
- Streams responses word by word instead of dumping everything at once
- Retries automatically if the API fails
- Handles errors without crashing

## How to run it
```bash
pip install groq python-dotenv pydantic
```

Add a `.env` file with your Groq API key:
```
GROQ_API_KEY=your-key-here
```

Then run:
```bash
python day34_production.py
```

## Files

- `day29_basics.py` — first ever API call, just to see it work
- `day30_prompting.py` — experimenting with zero shot, few shot, chain of thought
- `day31_functions.py` — connecting the LLM to actual Python functions
- `day32_structured.py` — forcing JSON output with Pydantic validation
- `day33_chatbot.py` — first version of the chatbot
- `day34_production.py` — cleaner version with proper error handling

## Stack

Python 3.11 · Groq API · Llama3-70b