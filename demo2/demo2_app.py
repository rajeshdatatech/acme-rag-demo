import os, json, re, datetime, smtplib, streamlit as st
from email.message import EmailMessage
from dotenv import load_dotenv
from openai import OpenAI
from google import genai
from anthropic import Anthropic
from triage_check import check_invoice

load_dotenv(os.path.expanduser("~/demos/.env"))
def get_key(name):
    try: return st.secrets[name]
    except Exception: return os.getenv(name)
KEYS={"Gemini (free)":get_key("GEMINI_API_KEY"),"OpenAI":get_key("OPENAI_API_KEY"),"Claude":get_key("ANTHROPIC_API_KEY")}
def llm(prompt, model, json_mode=False):
    key=KEYS.get(model)
    if not key: raise RuntimeError(f"{model} not configured")
    if model.startswith("Gemini"):
        client=genai.Client(api_key=key)
        return client.models.generate_content(model="gemini-3.5-flash",contents=prompt).text
    if model=="OpenAI":
        kw={"response_format":{"type":"json_object"}} if json_mode else {}
        return OpenAI(api_key=key).chat.completions.create(model="gpt-4o-mini",messages=[{"role":"user","content":prompt}],**kw).choices[0].message.content
    return Anthropic(api_key=key).messages.create(model="claude-haiku-4-5",max_tokens=1024,messages=[{"role":"user","content":prompt}]).content[0].text

SYSTEM_PROMPT = """Extract structured data from an invoice or support ticket.
Return ONLY JSON: {"type":"invoice" or "ticket","vendor_or_customer":string or null,
"invoice_number":string or null,"amount":number or null,"currency":string or null,
"due_date":string or null,"priority":"low"/"medium"/"high" or null,
"category":string or null,"summary":one short sentence}
Missing field = null. NEVER guess. $ means USD."""

def extract(text, model):
    out=llm(SYSTEM_PROMPT+"\n\n"+text, model, json_mode=True)
    out=out.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    return json.loads(out)

def draft_reply(data, flags, model):
    status = "FLAGGED: " + "; ".join(flags) if flags else "All checks passed"
    return llm(f"Draft a short professional reply (3-4 lines). Data: {json.dumps(data)} Check: {status}. If flagged, say reviewing, never promise payment. If passed, say under final approval, never say paid.", model).strip()

st.set_page_config(page_title="Triage Agent", page_icon="🤖", layout="centered")
st.markdown("""
<style>
@keyframes floaty {0%,100%{transform:translateY(0)}50%{transform:translateY(-8px)}}
.hero{background:linear-gradient(135deg,#1f3a93 0%,#6a1b9a 100%);padding:22px 28px;border-radius:16px;color:white;margin-bottom:16px;display:flex;align-items:center;gap:22px}
.hero h1{color:white;margin:0;font-size:30px}.hero p{color:#e3e8ff;margin:6px 0 0;font-size:15px}
.bot{font-size:72px;animation:floaty 3s ease-in-out infinite}
</style>
<div class="hero"><div class="bot">🤖</div><div>
<h1>Invoice / Ticket Triage Agent</h1>
<p>LLM extracts and drafts · deterministic code checks · human approves. Nothing is auto-paid or auto-sent.</p>
</div></div>""", unsafe_allow_html=True)
c1,c2,c3,c4=st.columns(4)
c1.metric("Steps","4");c2.metric("Eval score","5/5");c3.metric("Checks","4 rules");c4.metric("Human approval","Required")

examples = {
 "Duplicate invoice": "Hi team, attached is invoice INV-1042 from CloudHost Inc for $1,250.00, due Jan 5, 2027, for December server hosting. Please process.",
 "Clean invoice": "Invoice INV-4002 from OfficeSupply Co for $300.00, due Jan 10, 2027, for office chairs.",
 "VPN ticket": "From: Maria Lopez. Our VPN stopped working for the whole Dallas office this morning, 40 people cannot connect. Please help urgently.",
}
st.write("**🧠 Choose AI model:**")
model_choice = st.radio("Choose AI model", ["Gemini (free)", "OpenAI", "Claude"], index=1, horizontal=True, label_visibility="collapsed")
choice = st.selectbox("Try an example, or paste your own below:", list(examples))
text = st.text_area("Incoming invoice / ticket:", value=examples[choice], height=110)
email = st.text_input("Enter your email id — approved reply will be sent to this email:", placeholder="name@company.com")

if st.button("Run triage"):
    with st.spinner("Extracting → checking → drafting..."):
        try:
            data = extract(text, model_choice)
            flags = check_invoice(data) if data.get("type") == "invoice" else []
            reply = draft_reply(data, flags, model_choice)
            st.session_state.result = (data, flags, reply, email)
        except Exception:
            st.warning(f"⚠️ {model_choice} could not answer right now. Please choose another model above.")

if "result" in st.session_state:
    data, flags, reply, email = st.session_state.result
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
        if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email or ""):
            st.error("Please enter a valid recipient email above first.")
        else:
            now=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            subj=f"Re: {data.get('invoice_number') or data.get('summary') or 'Your request'}"
            sender=get_key("SENDER_EMAIL"); pwd=get_key("SENDER_APP_PASSWORD")
            if not sender or not pwd:
                st.error("Email sender not configured in Secrets (SENDER_EMAIL / SENDER_APP_PASSWORD).")
            else:
                try:
                    msg=EmailMessage(); msg["From"]=sender; msg["To"]=email; msg["Subject"]=subj
                    msg.set_content(reply+"\n\n---\nCheck result: "+("; ".join(flags) if flags else "PASS")+"\nSent by AI Triage Agent demo")
                    with smtplib.SMTP_SSL("smtp.gmail.com",465) as s:
                        s.login(sender,pwd); s.send_message(msg)
                    st.success("✅ APPROVED — email sent")
                    st.markdown(f"""**📧 Email receipt**
- **From:** {sender}
- **To:** {email}
- **Subject:** {subj}
- **Time:** {now}
- **Status:** Sent ✅ (check inbox / spam)
- **Check result:** {'FLAGGED: '+'; '.join(flags) if flags else 'PASS'}

**Body sent:**
> {reply}""")
                except Exception as e:
                    st.error(f"Email failed: {e}")
    if c2.button("❌ Reject / hold"):
        st.warning("NOT SENT — human rejected/held")
