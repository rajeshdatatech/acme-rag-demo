import os, json, streamlit as st
from dotenv import load_dotenv
from openai import OpenAI
from triage_check import check_invoice

load_dotenv(os.path.expanduser("~/demos/.env"))
def get_key():
    try: return st.secrets["OPENAI_API_KEY"]
    except Exception: return os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=get_key())

SYSTEM_PROMPT = """Extract structured data from an invoice or support ticket.
Return ONLY JSON: {"type":"invoice" or "ticket","vendor_or_customer":string or null,
"invoice_number":string or null,"amount":number or null,"currency":string or null,
"due_date":string or null,"priority":"low"/"medium"/"high" or null,
"category":string or null,"summary":one short sentence}
Missing field = null. NEVER guess. $ means USD."""

def extract(text):
    r = client.chat.completions.create(model="gpt-4o-mini",
        response_format={"type":"json_object"},
        messages=[{"role":"system","content":SYSTEM_PROMPT},
                  {"role":"user","content":text}])
    return json.loads(r.choices[0].message.content)

def draft_reply(data, flags):
    status = "FLAGGED: " + "; ".join(flags) if flags else "All checks passed"
    r = client.chat.completions.create(model="gpt-4o-mini",
        messages=[{"role":"user","content":
            f"Draft a short professional reply (3-4 lines). Data: {json.dumps(data)} "
            f"Check: {status}. If flagged, say reviewing, never promise payment. "
            f"If passed, say under final approval, never say paid."}])
    return r.choices[0].message.content.strip()

st.set_page_config(page_title="Triage Agent", page_icon="🤖")
st.title("🤖 Invoice / Ticket Triage Agent")
st.write("LLM extracts and drafts · deterministic code checks · human approves. Eval: **5/5**")

examples = {
 "Duplicate invoice": "Hi team, attached is invoice INV-1042 from CloudHost Inc for $1,250.00, due Jan 5, 2027, for December server hosting. Please process.",
 "Clean invoice": "Invoice INV-4002 from OfficeSupply Co for $300.00, due Jan 10, 2027, for office chairs.",
 "VPN ticket": "From: Maria Lopez. Our VPN stopped working for the whole Dallas office this morning, 40 people cannot connect. Please help urgently.",
}
choice = st.selectbox("Try an example, or paste your own below:", list(examples))
text = st.text_area("Incoming invoice / ticket:", value=examples[choice], height=110)

if st.button("Run triage"):
    with st.spinner("Extracting → checking → drafting..."):
        data = extract(text)
        flags = check_invoice(data) if data.get("type") == "invoice" else []
        reply = draft_reply(data, flags)
    st.session_state.result = (data, flags, reply)

if "result" in st.session_state:
    data, flags, reply = st.session_state.result
    st.subheader("1. Extracted (LLM)")
    st.json(data)
    st.subheader("2. Check (deterministic code)")
    if flags:
        for f in flags: st.error(f)
    else:
        st.success("PASS — ok for human approval")
    st.subheader("3. Draft reply (LLM)")
    st.write(reply)
    st.subheader("4. Human approval")
    c1, c2 = st.columns(2)
    if c1.button("✅ Approve — send"):
        st.success("APPROVED — would send")
    if c2.button("❌ Reject / hold"):
        st.warning("NOT SENT — human rejected/held")
