import os
import json
from dotenv import load_dotenv
from google import genai


load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODEL_NAME = "models/gemini-3-flash-preview"

def generate_learning_material(transcript: str):
    prompt = f"""
You are an expert educational assistant.

From the transcript below:
1. Create a concise summary in bullet points.
2. Create a step-by-step learning roadmap.
3. Create 5 flashcards in question–answer format.

Rules:
- Return ONLY valid JSON
- Do NOT include explanations or extra text
- Follow this JSON structure exactly:

{{
  "summary": [],
  "roadmap": [
    {{ "step": 1, "title": "", "description": "" }}
  ],
  "flashcards": [
    {{ "question": "", "answer": "" }}
  ]
}}

Transcript:
{transcript}
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    return json.loads(response.text)
