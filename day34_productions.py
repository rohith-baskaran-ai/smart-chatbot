from groq import Groq
from dotenv import load_dotenv
import os
import json
import time

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

MAX_RETRIES = 3
MAX_HISTORY = 20
RETRY_DELAY = 1


def api_call_with_retry(messages, tools=None, stream=False):
    delay = RETRY_DELAY

    for attempt in range(MAX_RETRIES):
        try:
            kwargs = {
                "model": "llama-3.3-70b-versatile",
                "messages": messages,
                "stream": stream
            }
            if tools:
                kwargs["tools"] = tools
                kwargs["tool_choice"] = "auto"

            response = client.chat.completions.create(**kwargs)
            return response

        except Exception as e:
            error = str(e)
            print(f"\nattempt {attempt + 1} failed: {error}")

            # these errors won't fix themselves, no point retrying
            if "401" in error:
                raise Exception("invalid API key, check your .env file")
            if "400" in error:
                raise Exception(f"bad request: {error}")

            if attempt < MAX_RETRIES - 1:
                print(f"retrying in {delay} seconds...")
                time.sleep(delay)
                delay *= 2  # 1s -> 2s -> 4s
            else:
                raise Exception(f"failed after {MAX_RETRIES} attempts: {error}")


def trim_history(messages, max_messages=MAX_HISTORY):
    if len(messages) <= max_messages:
        return messages

    print(f"\nhistory too long, trimming to last {max_messages} messages")

    system_prompt = messages[0]
    recent = messages[-(max_messages - 1):]
    return [system_prompt] + recent


def stream_response(messages):
    full_response = ""

    try:
        stream = api_call_with_retry(messages, stream=True)

        print("\nAssistant: ", end="", flush=True)
        for chunk in stream:
            token = chunk.choices[0].delta.content
            if token:
                print(token, end="", flush=True)
                full_response += token
        print()

    except Exception as e:
        print(f"\nstreaming failed: {e}")

    return full_response


def validate_response(text):
    if not text:
        return False, "empty response"
    if len(text.strip()) < 2:
        return False, "response too short"
    return True, "ok"


# hardcoded for now, can hook up a real weather API later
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


def run_function(name, args):
    if name == "get_weather":
        return get_weather(**args)
    elif name == "calculate_salary":
        return calculate_salary(**args)
    return "function not found"


tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get current weather for a city in India",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "city name"}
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
                    "current_salary": {"type": "number", "description": "current salary in LPA"},
                    "hike_percent": {"type": "number", "description": "hike percentage"}
                },
                "required": ["current_salary", "hike_percent"]
            }
        }
    }
]


def chat(messages):
    messages = trim_history(messages)

    try:
        response = api_call_with_retry(messages, tools=tools)
        message = response.choices[0].message

        if message.tool_calls:
            tool_call = message.tool_calls[0]
            name = tool_call.function.name
            args = json.loads(tool_call.function.arguments)
            result = run_function(name, args)

            messages.append({"role": "assistant", "content": None, "tool_calls": message.tool_calls})
            messages.append({"role": "tool", "tool_call_id": tool_call.id, "content": result})

            full_response = stream_response(messages)
        else:
            full_response = stream_response(messages)

        is_valid, reason = validate_response(full_response)
        if not is_valid:
            print(f"warning: {reason}")
            return messages

        messages.append({"role": "assistant", "content": full_response})

    except Exception as e:
        print(f"\nerror: {e}")
        if messages and messages[-1]["role"] == "user":
            messages.pop()

    return messages


def main():
    print("=" * 50)
    print("Groq chatbot - retry + streaming + tool calling")
    print("type 'quit' to exit")
    print("=" * 50)

    messages = [
        {
            "role": "system",
            "content": "You are a helpful assistant. Keep answers short and to the point. You can check weather and calculate salaries if asked."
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

        messages.append({"role": "user", "content": user_input})
        messages = chat(messages)


if __name__ == "__main__":
    main()