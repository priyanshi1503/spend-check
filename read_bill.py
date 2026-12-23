import json, os, sys
from datetime import date
from rules import check

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")
PROMPT = """Read this bill. Reply with JSON only, with these keys:
shop (text), date (YYYY-MM-DD), amount (final total as a number),
category (meals, travel or hotel). Use null if you cannot read a value. Do not guess."""


def parse(text):
    claim = json.loads(text)
    missing = [k for k in ("shop", "date", "amount", "category") if claim.get(k) is None]
    if missing:
        raise ValueError(f"Manual review, could not read: {', '.join(missing)}")
    claim["date"] = date.fromisoformat(claim["date"])
    claim["amount"] = float(claim["amount"])
    return claim


def read_bill(path):
    from google import genai
    from google.genai import types

    client = genai.Client()  # reads GEMINI_API_KEY
    mime = "image/png" if path.lower().endswith(".png") else "image/jpeg"
    with open(path, "rb") as f:
        image = types.Part.from_bytes(data=f.read(), mime_type=mime)
    reply = client.models.generate_content(
        model=MODEL,
        contents=[image, PROMPT],
        config={"response_mime_type": "application/json"},
    )
    return parse(reply.text)


if __name__ == "__main__":
    claim = read_bill(sys.argv[1])
    print(claim)
    print(check(claim, [], date.today()))
