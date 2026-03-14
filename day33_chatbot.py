from groq import Groq
from dotenv import load_dotenv
import os
import json

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# hardcoded weather for now, will connect real API later
def get_weather(city):
    data = {
        "chennai": "32°C, Sunny and humid",
        "mumbai": "28°C, Partly cloudy",
        "delhi": "22°C, Foggy",
        "bangalore": "25°C, Pleasant"
    }
    return data.get(city.lower(), "Weather data not available")

def calculate_salary(current_salary, hike_percent):
    new_salary = current_salary + (current_salary * hike_percent / 100)
    return f"New salary after {hike_percent}% hike: ₹{new_salary:.2f} LPA"

# telling the LLM what functions exist and how to use them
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
                        "description": "city name like Chennai or Mumbai"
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
            "description": "Calculate new salary after hike",
            "parameters": {
                "type": "object",
                "properties": {
                    "current_salary": {
                        "type": "number",
                        "description": "current salary in LPA"
                    },
                    "hike_percent": {
                        "type": "number",
                        "description": "hike percentage"
                    }
                },
                "required": ["current_salary", "hike_percent"]
            }
        }
    }
]

# runs whichever function the LLM picked
def run_function(name, args):
    if name == "get_weather":
        return get_weather(**args)
    elif name == "calculate_salary":
        return calculate_salary(**args)
    return "function not found"

def chat(messages):
    try:
        # first call - let the model decide if it needs a tool
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )

        message = response.choices[0].message

        if message.tool_calls:
            tool_call = message.tool_calls[0]
            name = tool_call.function.name
            args = json.loads(tool_call.function.arguments)
            result = run_function(name, args)

            # add the tool exchange to history so model knows what happened
            messages.append({
                "role": "assistant",
                "content": None,
                "tool_calls": message.tool_calls
            })
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result
            })

            # second call with the tool result, stream the final reply
            print("\nAssistant: ", end="", flush=True)
            stream = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=messages,
                stream=True
            )

            full_response = ""
            for chunk in stream:
                token = chunk.choices[0].delta.content
                if token:
                    print(token, end="", flush=True)
                    full_response += token
            print()

        else:
            # no tool needed, just stream the answer directly
            print("\nAssistant: ", end="", flush=True)
            stream = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=messages,
                stream=True
            )

            full_response = ""
            for chunk in stream:
                token = chunk.choices[0].delta.content
                if token:
                    print(token, end="", flush=True)
                    full_response += token
            print()

        messages.append({
            "role": "assistant",
            "content": full_response
        })

    except Exception as e:
        err = str(e)

        if "rate_limit" in err.lower():
            print("\nAssistant: Too many requests, wait a bit and try again.")
        elif "401" in err:
            print("\nAssistant: API key looks wrong, check your .env file.")
        elif "400" in err:
            print("\nAssistant: Something went wrong with the request format.")
        else:
            print(f"\nAssistant: ran into an error - {err}")

        # drop the failed message so it doesn't mess up future turns
        if messages[-1]["role"] == "user":
            messages.pop()

    return messages


def main():
    print("=" * 50)
    print("Groq Chatbot - tool calling + streaming")
    print("type 'quit' to exit")
    print("=" * 50)

    messages = [
        {
            "role": "system",
            "content": "You are a helpful assistant. Answer clearly and to the point. You can check weather and calculate salaries if asked."
        }
    ]

    while True:
        try:
            user_input = input("\nYou: ").strip()
        except KeyboardInterrupt:
            print("\nbye!")
            break

        if not user_input:
            continue

        if user_input.lower() in ["quit", "exit", "bye"]:
            print("bye!")
            break

        messages.append({
            "role": "user",
            "content": user_input
        })

        messages = chat(messages)


if __name__ == "__main__":
    main()