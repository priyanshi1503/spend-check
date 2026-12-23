import hashlib, tempfile
from datetime import date
from pathlib import Path
import streamlit as st
from policy import read_policy
from read_bill import read_bill
from rules import LIMITS, MAX_AGE_DAYS, check

st.title("SpendCheck")
history = st.session_state.setdefault("history", [])  # claims already decided
rules = st.session_state.setdefault("rules", {"limits": dict(LIMITS), "max_age": MAX_AGE_DAYS})

with st.sidebar:
    st.header("Company policy")
    text = st.text_area("Write it in plain English",
                        placeholder="Meals up to Rs 1200. Submit within 45 days.")
    if st.button("Read policy") and text:
        try:
            st.session_state.draft = read_policy(text, rules)
        except Exception as e:
            st.error(f"Could not read the policy: {e}")
    if "draft" in st.session_state:
        st.write("Please confirm these rules:", st.session_state.draft)
        if st.button("Use these rules"):
            st.session_state.rules = st.session_state.pop("draft")
            st.rerun()
    st.caption("Rules in use")
    st.json(rules)

upload = st.file_uploader("Upload a bill", type=["png", "jpg", "jpeg"])
if upload:
    data = upload.getvalue()
    key = hashlib.md5(data).hexdigest()  # same file gives same key

    if key not in st.session_state:  # call the AI only once per bill
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / f"bill{Path(upload.name).suffix.lower()}"
            path.write_bytes(data)
            try:
                st.session_state[key] = read_bill(str(path))
            except Exception as e:
                st.error(f"Could not read this bill: {e}")
                st.stop()
    read = st.session_state[key]

    st.image(data, width=300)
    st.subheader("Check what the AI read")
    categories = list(LIMITS)
    claim = {
        "shop": st.text_input("Shop", read["shop"], key=f"s{key}"),
        "date": st.date_input("Date", read["date"], key=f"d{key}"),
        "amount": st.number_input("Amount (Rs)", value=read["amount"], key=f"a{key}"),
        "category": st.selectbox(
            "Category", categories,
            index=categories.index(read["category"]) if read["category"] in categories else None,
            key=f"c{key}",
        ),
    }

    if any(h["key"] == key for h in history):
        st.info("You have already decided on this exact file.")
    else:
        decision, reasons = check(claim, history, date.today(), rules["limits"], rules["max_age"])
        if decision == "Approve":
            st.success("Suggested: Approve")
        else:
            st.warning("Suggested: Flag. " + "; ".join(reasons))

        left, right = st.columns(2)
        final = None
        if left.button("Approve"):
            final = "Approved"
        if right.button("Reject"):
            final = "Rejected"
        if final:
            edited = any(claim[k] != read[k] for k in claim)
            history.append({**claim, "key": key, "suggested": decision,
                            "final": final, "edited": edited})
            st.rerun()

if history:
    st.subheader("Decisions")
    st.dataframe([{k: v for k, v in h.items() if k != "key"} for h in history])
