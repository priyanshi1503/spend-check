from datetime import date

LIMITS = {"meals": 1000, "travel": 3000, "hotel": 5000}  # rupees per bill
MAX_AGE_DAYS = 30


def same(a, b):
    """Same shop (ignoring case and spaces), date and amount."""
    name = lambda c: "".join(c["shop"].lower().split())
    return name(a) == name(b) and a["date"] == b["date"] and a["amount"] == b["amount"]


def check(claim, past_claims, today, limits=LIMITS, max_age=MAX_AGE_DAYS):
    reasons = []

    limit = limits.get(claim["category"])
    if limit is None:
        reasons.append("Unknown category")
    elif claim["amount"] > limit:
        reasons.append(f"Rs {claim['amount'] - limit:,.2f} over the {claim['category']} limit")

    age = (today - claim["date"]).days
    if age > max_age:
        reasons.append(f"Bill is {age} days old")
    elif age < 0:
        reasons.append("Bill date is in the future")

    if any(same(old, claim) for old in past_claims):
        reasons.append("Possible duplicate")

    return ("Flag" if reasons else "Approve"), reasons


if __name__ == "__main__":
    today = date(2026, 12, 23)
    dinner = {"shop": "Cafe Uno", "date": date(2026, 12, 20), "amount": 1800, "category": "meals"}
    print(check(dinner, [], today))
    cab = {"shop": "City Cab", "date": date(2026, 12, 21), "amount": 450, "category": "travel"}
    print(check(cab, [], today))
    print(check(cab, [cab], today))
