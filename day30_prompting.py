from groq import Groq
from dotenv import load_dotenv
import os

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def ask(system, user):
    response = client.chat.completions.create(
        model = "llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user}
        ]
    )

    return response.choices[0].message.content 


#1 ZERO SHOT
print("="*50)
print("1.ZERO SHOT")
print("="*50)


result = ask(
    system="You are a sentiment classifier.",
    user="Classify this reveiw: 'The product broke after one day. Terrible quality.' "
)

print(result)

#2 FEW SHOT
print("\n", "="*50)
print("2. FEW SHOT")
print("\n", "="*50)

result = ask(
    system = "You are a sentiment classifier.",
    user="""
    Classify reviews as positive, negative or neutral.
    Review: 'Absolutely love this product!' -> Positive
    Review: 'Worst purchase I ever made'    -> Negative
    Review: 'It works as described'         -> Neutral

    Review: 'The product broke after one day. Terrible quality.' -> ???
"""
)


print(result)


#3 CHAIN OF THOUGHT

print("\n" + "="*50)
print("3. Chain of Thought")
print("=" * 50 )

result = ask(
    system ="You are a helpful assistant. Always think step by step.",
    user = """A data sceintist earns Rs.15 LPA.
    After switching to AI Developer role they get a 40% hike.
    After 2 years they get another 25% hike on the new salary.
    What is the final salary? Think step by step.
    """


)


print(result)


#4. Role Prompting
print("\n"+"="*50)
print("4. ROLE PROMPTING")
print("=" * 50)

result = ask(
    
    system = """
    You are a senior AI Engineer who has hired 50+ AI developers. 
    You know exactly what separates candidates who get hired in 2025 from those who don't. 
    Be brutally direct. No generic advice.
""",
    user="I'm an analyst switching to AI Developer. What are the top 3 things I must focus on?"
)

print(result)

