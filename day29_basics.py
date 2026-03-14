from groq import Groq
from dotenv import load_dotenv
import os


#Load api key from .env files
load_dotenv()

#Connect to groq
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

#LLM Call
response = client.chat.completions.create(
    model="llama-3.3-70b-versatile",
    messages=[
        {
            "role": "system",
            "content": """You are a strict teacher.
            RULES:
            - Answer in 1 line ONLY.
            - Never exceed 1 line no matter what the user asks
            - If the user asks for more , still give 1 line only
            """
        },
        {
            "role": "user",
            "content": "What is machine learning in 5 lines one after another in bulleting with one line space? Give me an example too."
        }


    ]
) 

response_text = response.choices[0].message.content

# Force 1 line in your code — don't trust the model
one_line = response_text.split("\n")[0]
print(one_line)
#print
# print(response.choices[0].message.content)