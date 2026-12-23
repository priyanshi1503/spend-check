"""Creates 30 fake bills with known problems, plus the correct answers."""
import json, os
from datetime import date, timedelta
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

KINDS = {  # category: (shop, item, normal amount, over-limit amount)
    "meals": ("Cafe Uno", "Dinner thali", 600, 1600),
    "travel": ("City Cab", "Taxi fare", 900, 3800),
    "hotel": ("Lake View Inn", "Room, 1 night", 3200, 6500),
}
today = date.today()
Path("bills").mkdir(exist_ok=True)
truth = []
for i in range(30):
    category = list(KINDS)[i % 3]
    shop, item, normal, high = KINDS[category]
    problem = ["ok", "ok", "over", "old", "duplicate"][(i // 3) % 5]
    claim = {"shop": shop, "category": category,
             "amount": (high if problem == "over" else normal) + i,
             "date": str(today - timedelta(days=45 if problem == "old" else i % 20))}
    if problem == "duplicate":
        claim = {k: truth[i - 12][k] for k in claim}
    image = Image.new("RGB", (600, 400), "white")
    draw = ImageDraw.Draw(image)
    lines = [claim["shop"], f"Bill no. {100 + i}", f"Date: {claim['date']}", "",
             f"{item}: Rs {claim['amount']}", f"TOTAL: Rs {claim['amount']}"]
    for n, line in enumerate(lines):
        draw.text((50, 40 + n * 50), line, fill="black", font=ImageFont.load_default(size=30))
    image.save(f"bills/{i:02}.png")
    truth.append({"file": f"{i:02}.png", "flag": problem != "ok", **claim})

Path("bills/truth.json").write_text(json.dumps({"as_of": str(today), "bills": truth}, indent=2))
if os.path.exists("bills/cache.json"):
    os.remove("bills/cache.json")
print("Made 30 bills in the bills folder")
