import json
import os
from datetime import datetime, timezone
from google import genai
from google.genai import types

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

USED_PATH = "used_questions.json"
OUT_PATH = "questions.json"

used = json.load(open(USED_PATH, "r", encoding="utf-8")) if os.path.exists(USED_PATH) else []
recent_avoid = used[-150:]

schema = {
    "type": "OBJECT",
    "properties": {
        "questions": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "q": {"type": "STRING"},
                    "a": {"type": "ARRAY", "items": {"type": "STRING"}},
                    "c": {"type": "INTEGER"},
                    "category": {"type": "STRING"},
                },
                "required": ["q", "a", "c", "category"],
            },
        }
    },
    "required": ["questions"],
}

prompt = f"""
Create 5 sharp, accurate multiple-choice trivia questions for a mobile MiniPay quiz tournament.
Mix General Knowledge, Science, Geography, Football, and Tech.
Each question must have exactly 4 short options in "a", and "c" must be the 0-based index (0..3) of the correct option.
Do NOT repeat or closely paraphrase any of these recent questions:
{json.dumps(recent_avoid)}
""".strip()

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=prompt,
    config=types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=schema,
    ),
)

questions = json.loads(response.text)["questions"]
today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

payload = {
    "date": today,
    "room": f"Daily Room — {today}",
    "questions": questions,
}

with open(OUT_PATH, "w", encoding="utf-8") as f:
    json.dump(payload, f, indent=2)

used.extend([item["q"] for item in questions])
with open(USED_PATH, "w", encoding="utf-8") as f:
    json.dump(used[-500:], f, indent=2)

print(f"Wrote {len(questions)} questions for {today}")
