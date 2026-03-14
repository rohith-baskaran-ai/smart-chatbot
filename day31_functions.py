from groq import Groq
from dotenv import load_dotenv
import os
import json

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# ─── STEP 1: Define your real Python functions ──────────
def get_weather(city):
    # In real life this would call a weather API
    # For now we simulate it
    weather_data = {
        "chennai": "32°C, Sunny and humid",
        "mumbai": "28°C, Partly cloudy",
        "delhi": "22°C, Foggy",
        "bangalore": "25°C, Pleasant"
    }
    return weather_data.get(city.lower(), "Weather data not available")

def calculate_salary(current_salary, hike_percent):
    new_salary = current_salary + (current_salary * hike_percent / 100)
    return f"New salary after {hike_percent}% hike: ₹{new_salary:.2f} LPA"

# ─── STEP 2: Describe functions to the LLM ─────────────
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get current weather for a city in India",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "The city name e.g. Chennai, Mumbai"
                    }
                },
                "required": ["city"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_salary",
            "description": "Calculate new salary after a hike percentage",
            "parameters": {
                "type": "object",
                "properties": {
                    "current_salary": {
                        "type": "number",
                        "description": "Current salary in LPA"
                    },
                    "hike_percent": {
                        "type": "number",
                        "description": "Hike percentage"
                    }
                },
                "required": ["current_salary", "hike_percent"]
            }
        }
    }
]

# ─── STEP 3: The function calling loop ─────────────────
def chat_with_tools(user_message):
    print(f"\nUser: {user_message}")
    
    messages = [
        {"role": "system", "content": "You are a helpful assistant. Use tools when needed."},
        {"role": "user", "content": user_message}
    ]

    # First LLM call — let it decide if it needs a tool
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages,
        tools=tools,
        tool_choice="auto"  # LLM decides when to use tools
    )

    message = response.choices[0].message

    # Did the LLM want to call a function?
    if message.tool_calls:
        tool_call = message.tool_calls[0]
        function_name = tool_call.function.name
        arguments = json.loads(tool_call.function.arguments)

        print(f"LLM decided to call: {function_name}({arguments})")

        # Run the actual Python function
        if function_name == "get_weather":
            result = get_weather(**arguments)
        elif function_name == "calculate_salary":
            result = calculate_salary(**arguments)

        print(f"Function returned: {result}")

        # Send result back to LLM for final answer
        messages.append({"role": "assistant", "content": None, "tool_calls": message.tool_calls})
        messages.append({"role": "tool", "tool_call_id": tool_call.id, "content": result})

        final_response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages
        )
        print(f"Assistant: {final_response.choices[0].message.content}")

    else:
        # No tool needed — just answer directly
        print(f"Assistant: {message.content}")

# ─── TEST IT ────────────────────────────────────────────
chat_with_tools("What's the weather in ranchi?")
chat_with_tools("My current salary is 15 LPA and I got a 40% hike. What's my new salary?")
chat_with_tools("What is the capital of India?")  # No tool needed
chat_with_tools("What's the weather in Chennai and also what is 2+2?")