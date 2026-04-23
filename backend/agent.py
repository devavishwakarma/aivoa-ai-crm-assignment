import os
from dotenv import load_dotenv
from groq import Groq
import json

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def extract_interaction(text):
    chat = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "user",
                "content": f"""
Return ONLY valid JSON. No explanation.

{{
  "hcp_name": "",
  "interaction_type": "",
  "discussion": "",
  "sentiment": "",
  "follow_up": ""
}}

Text: {text}
"""
            }
        ]
    )

    return chat.choices[0].message.content.strip()


def summarize_text(text):
    chat = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "user",
                "content": f"Summarize this doctor interaction professionally:\n{text}"
            }
        ]
    )
    return chat.choices[0].message.content

def detect_sentiment(text):
    chat = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "user",
                "content": f"Reply only one word: Positive, Neutral, or Negative for this doctor interaction:\n{text}"
            }
        ]
    )
    return chat.choices[0].message.content


def generate_followup(text):
    chat = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "user",
                "content": f"Suggest smart follow-up actions for:\n{text}"
            }
        ]
    )
    return chat.choices[0].message.content

def correct_interaction(current_data, instruction):
    chat = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "user",
                "content": f"""
You are editing CRM form data.

Current JSON:
{current_data}

Instruction:
{instruction}

Return ONLY updated valid JSON with same keys:
{{
  "hcp_name": "",
  "interaction_type": "",
  "discussion": "",
  "sentiment": "",
  "follow_up": ""
}}
"""
            }
        ]
    )

    return chat.choices[0].message.content.strip()    