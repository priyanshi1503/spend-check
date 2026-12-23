"""Reads every fake bill with the AI and compares the results with the truth."""
import json, time
from datetime import date
from pathlib import Path
from read_bill import read_bill
from rules import check

data = json.loads(Path("bills/truth.json").read_text())
cache_file = Path("bills/cache.json")
cache = json.loads(cache_file.read_text()) if cache_file.exists() else {}

for bill in data["bills"]:
    name = bill["file"]
    if name in cache:
        continue
    try:
        claim = read_bill(f"bills/{name}")
        cache[name] = {**claim, "date": str(claim["date"])}
    except ValueError as e:  # unreadable: goes to manual review
        cache[name] = None
        print(name, e)
    except Exception as e:  # network or rate limit: run again later
        print("Stopped:", e)
        break
    cache_file.write_text(json.dumps(cache))
    time.sleep(5)  # go easy on the free tier

if len(cache) < len(data["bills"]):
    raise SystemExit(f"Read {len(cache)} of 30. Run again to continue.")

history, decisions, fields = [], 0, 0
for bill in data["bills"]:
    claim = cache[bill["file"]]
    if claim is None:
        continue
    claim = {**claim, "date": date.fromisoformat(claim["date"])}
    fields += sum(str(claim[k]) == str(bill[k]) for k in ("date", "category"))
    fields += claim["amount"] == bill["amount"]
    fields += claim["shop"].lower() == bill["shop"].lower()
    flagged = check(claim, history, date.fromisoformat(data["as_of"]))[0] == "Flag"
    decisions += flagged == bill["flag"]
    history.append(claim)

print(f"Fields read correctly: {fields}/120")
print(f"Correct Approve/Flag decisions: {decisions}/30")
