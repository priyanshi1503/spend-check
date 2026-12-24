# SpendCheck

AI-assisted expense claim checker. An LLM reads the bill, Python rules suggest Approve or Flag, and a person decides.

## Features
- Reads shop, date, amount and category from a bill image (Gemini API)
- Checks spending limits, bill age and duplicates in plain Python
- Turns a plain-English policy into rules, applied only after confirmation
- Lets a reviewer correct the AI's reading before deciding

## Run
    pip install -r requirements.txt
    export GEMINI_API_KEY="your-key"    # PowerShell: $env:GEMINI_API_KEY="your-key"
    streamlit run app.py

## Test
    python make_bills.py    # 30 synthetic bills with planted problems
    python evaluate.py      # reading and decision accuracy

## Limitations
- Decision history is lost on refresh
- Tested only on synthetic, cleanly printed bills, not real photos
- Built with AI assistance
![SpendCheck demo](demo.png)
