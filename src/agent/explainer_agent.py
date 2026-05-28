import json
import os
from typing import List, Dict, Tuple

import google.generativeai as genai
from dotenv import load_dotenv
from google.api_core.exceptions import ResourceExhausted

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
EXPLAINER_MODEL_NAME = os.getenv("EXPLAINER_MODEL_NAME", "gemini-2.5-flash")


# =====================================================
# Tier 1 — Rule-Based Explainer (SINGLE ROW ONLY)
# =====================================================
def rule_explain(
    user_query: str,
    intent: str,
    rows: List[Dict],
    context: Dict | None = None,
) -> Tuple[str | None, float]:
    """
    Intent-aware explanations for SINGLE-row results only.
    """

    if not rows or len(rows) != 1:
        return None, 0.0

    q = user_query.lower()
    row = rows[0]

    name = (
        row.get("client_name")
        or (context.get("client_name") if context else None)
        or "The client"
    )

    # ---- Address / Living (English + common transliterated + Telugu/Hindi/Marathi tokens) ----
    if any(w in q for w in [
        "address", "live", "lives", "stays", "resides",
        "pata", "patta", "cha address", "ka address",
        "చిరునామా", "చిరునామ", "पता", "पत्ता", "पत्ता", "पता",
    ]):
        address = row.get("address_line")
        zipcode = row.get("zipcode")

        if address and zipcode:
            return f"{name} lives at {address} ({zipcode}).", 0.95
        if address:
            return f"{name} lives at {address}.", 0.9

    # ---- Zipcode / Pincode ----
    if any(w in q for w in ["zip", "zipcode", "pincode", "pin", "postal"]):
        if "zipcode" in row:
            return f"The zipcode for {name} is {row['zipcode']}.", 0.95

    # ---- City ----
    if "city" in q and "city" in row:
        return f"{name} lives in {row['city']}.", 0.9

    return None, 0.0


# =====================================================
# Tier 2 — Pattern-Based Explainer (MULTI-ROW SAFE)
# =====================================================
def pattern_explain(
    user_query: str,
    rows: List[Dict],
) -> Tuple[str | None, float]:
    """
    Schema-driven explanations.
    Handles lists, searches, filters, aggregates.
    """

    if not rows:
        return "No matching data was found.", 0.9

    q = user_query.lower()
    columns = set(rows[0].keys())
    row_count = len(rows)

    # ---- Single person in a location ----
    if columns == {"client_name"} and row_count == 1:
        name = rows[0]["client_name"]
        return f"{name} lives in the specified location.", 0.9

    # ---- Single-column address result ----
    if columns == {"address_line"} and row_count == 1:
        address = rows[0]["address_line"]
        return f"The address is {address}.", 0.95

    # ---- Single-column zipcode result ----
    if columns == {"zipcode"} and row_count == 1:
        zipcode = rows[0]["zipcode"]
        return f"The zipcode is {zipcode}.", 0.95

    # ---- Multiple people in a location ----
    if columns == {"client_name"} and row_count > 1:
        names = [r["client_name"] for r in rows]
        return (
            "The following clients live in the specified location: "
            + ", ".join(names) + ".",
            0.95,
        )

    # ---- client_name + zipcode (list) ----
    if columns == {"client_name", "zipcode"}:
        lines = [
            f"{r['client_name']} ({r['zipcode']})"
            for r in rows
        ]
        return (
            "Here are the clients with their zipcodes:\n"
            + "\n".join(lines),
            0.95,
        )

    # ---- client_name + address + zipcode (search / filter) ----
    if columns == {"client_name", "address_line", "zipcode"}:
        lines = [
            f"{r['client_name']} — {r['address_line']} ({r['zipcode']})"
            for r in rows
        ]
        return (
            "Matching clients:\n" + "\n".join(lines),
            0.95,
        )

    # ---- Aggregates (COUNT / GROUP BY) ----
    numeric_cols = [
        c for c in columns
        if any(k in c for k in ("count", "total", "sum"))
    ]

    if len(columns) == 2 and numeric_cols:
        num_col = numeric_cols[0]
        group_col = next(c for c in columns if c != num_col)

        lines = [
            f"{r[group_col]} → {r[num_col]}"
            for r in rows
        ]
        return (
            "Here is the breakdown:\n" + "\n".join(lines),
            0.9,
        )

    # ---- Generic fallback ----
    return f"The query returned {row_count} result(s).", 0.6


# =====================================================
# Tier 3 — LLM Explainer (LAST RESORT)
# =====================================================
def llm_explain(user_query: str, rows: List[Dict]) -> str:
    """
    LLM fallback.
    Should only be used for complex analytics in future.
    """
    if not rows:
        return "No matching data was found."

    prompt = f"""
You are a concise assistant that explains SQL results for end users.

Rules:
- Answer in the same language as the user's question when possible.
- Keep it direct and specific. Do not say generic phrases like "based on available data".
- If one record is returned, answer in one sentence.
- If multiple records are returned, summarize and include top entries.
- Do not invent fields not present in result rows.

User question:
{user_query}

Result rows (JSON):
{json.dumps(rows, ensure_ascii=False)}
"""
    try:
        model = genai.GenerativeModel(EXPLAINER_MODEL_NAME)
        response = model.generate_content(prompt)
        text = (response.text or "").strip()
        if text:
            return text
    except ResourceExhausted:
        return "Answer generation quota is exhausted. Please retry shortly."
    except Exception:
        pass

    return "Could not generate a natural-language answer right now."


# =====================================================
# Explainer Router (FINAL ENTRY POINT)
# =====================================================
def explain(
    user_query: str,
    intent: str,
    rows: List[Dict],
    context: Dict | None = None,
) -> str:
    """
    Graded explainer router.
    Guarantees a natural, human-readable answer for every query.
    """

    # LLM-first path (prod-style behavior)
    llm_answer = llm_explain(user_query, rows)
    if llm_answer and "Could not generate" not in llm_answer:
        return llm_answer

    # Rule-based fallback retained for resilience
    answer, confidence = rule_explain(user_query, intent, rows, context)
    if answer and confidence >= 0.8:
        return answer

    answer, confidence = pattern_explain(user_query, rows)
    if answer and confidence >= 0.7:
        return answer

    return "No matching data was found." if not rows else f"The query returned {len(rows)} result(s)."
