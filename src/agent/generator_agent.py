# src/agent/generator_agent.py

import json
import os
import google.generativeai as genai
from dotenv import load_dotenv
from google.api_core.exceptions import ResourceExhausted

load_dotenv()

MODEL_NAME = "gemini-2.5-flash"

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

PROMPT_TEMPLATE = """
You are a SQL generation assistant.

Given:
1. Database schema
2. Canonical entities extracted from database
3. User natural language query

Generate a SAFE, READ-ONLY SQL query.

Rules:
- Only SELECT queries
- Use psycopg2 named parameters %(param)s
- Prefer ILIKE for text matching
- Do NOT hallucinate columns or tables
- Add ORDER BY / LIMIT when relevant

Return ONLY valid JSON with keys:
- sql
- params
- intent

Schema:
{schema}

Canonical entities:
{entities}

User query:
"{query}"
"""


class SQLGenerationQuotaError(Exception):
    pass


def generate_sql(user_query: str, schema: dict, entities: dict) -> dict:
    """
    Single responsibility:
    Natural language -> SQL + params + intent
    ONE LLM CALL ONLY
    """
    prompt = PROMPT_TEMPLATE.format(
        schema=json.dumps(schema),
        entities=json.dumps(entities),
        query=user_query,
    )

    model = genai.GenerativeModel(MODEL_NAME)
    try:
        response = model.generate_content(prompt)
    except ResourceExhausted as e:
        raise SQLGenerationQuotaError(
            "Gemini API quota exceeded. Please retry later or use a key/project with available quota."
        ) from e

    text = response.text.strip()
    text = text.replace("```json", "").replace("```", "").strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # Attempt recovery if model wrapped extra text
        start = text.find("{")
        end = text.rfind("}") + 1
        return json.loads(text[start:end])
