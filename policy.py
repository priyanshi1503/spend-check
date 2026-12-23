import json
from read_bill import MODEL

PROMPT = """Turn this expense policy into JSON like
{"limits": {"meals": number, "travel": number, "hotel": number}, "max_age": days}
Include only values the policy states. Do not guess.
Policy: """


def merge(new, current):
    """Keep current values for anything the policy did not mention."""
    limits = dict(current["limits"])
    for category, value in new.get("limits", {}).items():
        if category in limits and value is not None:
            limits[category] = float(value)
    max_age = new.get("max_age")
    max_age = current["max_age"] if max_age is None else int(max_age)
    if max_age < 0 or min(limits.values()) < 0:
        raise ValueError("Limits and days cannot be negative")
    return {"limits": limits, "max_age": max_age}


def read_policy(text, current):
    from google import genai

    reply = genai.Client().models.generate_content(
        model=MODEL,
        contents=PROMPT + text,
        config={"response_mime_type": "application/json"},
    )
    return merge(json.loads(reply.text), current)
