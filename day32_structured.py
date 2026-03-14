from groq import Groq
from dotenv import load_dotenv
from pydantic import BaseModel
from typing import List
import os
import json

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# ─── METHOD 1: Prompt Only ──────────────────────────────
print("=" * 50)
print("METHOD 1: Prompt Only")
print("=" * 50)

response = client.chat.completions.create(
    model="llama-3.3-70b-versatile",
    messages=[
        {
            "role": "system",
            "content": "You are a data extractor. Always reply in JSON format only. No extra text."
        },
        {
            "role": "user",
            "content": "Extract info from this: 'Rohith is a 25 year old data analyst from Chennai'"
        }
    ]
)

raw = response.choices[0].message.content
print("Raw output:", raw)
print("Type:", type(raw))  # Still a string!

# Try to parse it
try:
    parsed = json.loads(raw)
    print("Parsed:", parsed)
    print("Name:", parsed.get("name"))
except:
    print("Failed to parse — model didn't return valid JSON")

# ─── METHOD 2: JSON Mode ────────────────────────────────
print("\n" + "=" * 50)
print("METHOD 2: JSON Mode")
print("=" * 50)

response = client.chat.completions.create(
    model="llama-3.3-70b-versatile",
    messages=[
        {
            "role": "system",
            "content": "You are a data extractor. Extract name, age, and city from the text. Return as json."
        },
        {
            "role": "user",
            "content": "Extract info from this: 'Rohith is a 25 year old data analyst from Chennai'"
        }
    ],
    response_format={"type": "json_object"}  # Force JSON
)

raw = response.choices[0].message.content
print("Raw output:", raw)

parsed = json.loads(raw)  # Safe to parse now
print("Name:", parsed.get("name"))
print("Age:", parsed.get("age"))
print("City:", parsed.get("city"))

# ─── METHOD 3: Pydantic Validation ─────────────────────
print("\n" + "=" * 50)
print("METHOD 3: Pydantic Validation")
print("=" * 50)

# Define exact schema you expect
class PersonInfo(BaseModel):
    name: str
    age: int
    city: str
    profession: str

class JobPosting(BaseModel):
    title: str
    company: str
    skills: List[str]
    salary_range: str

# Extract person info
response = client.chat.completions.create(
    model="llama-3.3-70b-versatile",
    messages=[
        {
            "role": "system",
            "content": f"""Extract information and return as JSON.
Use exactly these fields: {PersonInfo.model_json_schema()}"""
        },
        {
            "role": "user",
            "content": "Extract: 'Rohith is a 25 year old data analyst from Chennai'"
        }
    ],
    response_format={"type": "json_object"}
)

raw = json.loads(response.choices[0].message.content)

# Validate with Pydantic
try:
    person = PersonInfo(**raw)
    print("Validated Person:")
    print(f"  Name: {person.name}")
    print(f"  Age:  {person.age}")
    print(f"  City: {person.city}")
    print(f"  Job:  {person.profession}")
except Exception as e:
    print(f"Validation failed: {e}")

# Extract job posting
response = client.chat.completions.create(
    model="llama-3.3-70b-versatile",
    messages=[
        {
            "role": "system",
            "content": f"""Extract job information and return as JSON.
Use exactly these fields: {JobPosting.model_json_schema()}"""
        },
        {
            "role": "user",
            "content": """Extract: 'We are hiring a Senior AI Engineer at TechCorp. 
            Must know Python, LangChain, and RAG systems. 
            Salary: 25-40 LPA'"""
        }
    ],
    response_format={"type": "json_object"}
)

raw = json.loads(response.choices[0].message.content)

try:
    job = JobPosting(**raw)
    print("\nValidated Job Posting:")
    print(f"  Title:   {job.title}")
    print(f"  Company: {job.company}")
    print(f"  Skills:  {job.skills}")
    print(f"  Salary:  {job.salary_range}")
except Exception as e:
    print(f"Validation failed: {e}")