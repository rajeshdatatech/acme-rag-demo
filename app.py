import os
import re
import streamlit as st
import chromadb
from google import genai
from openai import OpenAI
from anthropic import Anthropic

# API keys: Streamlit Cloud secrets first, then local .env / environment
from dotenv import load_dotenv
load_dotenv()

def get_key(name):
    try:
        return st.secrets[name]
    except Exception:
        return os.getenv(name)

KEYS = {
    "Gemini (free)": get_key("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY"),
    "OpenAI": get_key("OPENAI_API_KEY"),
    "Claude": get_key("ANTHROPIC_API_KEY"),
}

DOC_FILES = [
    "sample_doc.txt", "vacation_policy.txt", "remote_work_policy.txt",
    "expense_policy.txt", "it_password_policy.txt", "benefits_overview.txt",
    "parental_leave_policy.txt", "vpn_setup_guide.txt", "laptop_policy.txt",
    "software_install_policy.txt", "it_helpdesk_guide.txt",
    "data_security_policy.txt",
]

@st.cache_resource
def get_collection():
    client = chromadb.PersistentClient(path="./chroma_db")
    try:
        return client.get_collection("acme_docs")
    except Exception:
        pass
    # First run (e.g. Streamlit Cloud): build the index from the docs
    collection = client.create_collection(
        "acme_docs", metadata={"hnsw:space": "cosine"}
    )
    ids, documents, metadatas = [], [], []
    for filename in DOC_FILES:
        with open(filename) as f:
            text = f.read()
        chunks = re.split(r"\n(?=\d+\.\s+[A-Z])", text)
        for i, chunk in enumerate(chunks):
            chunk = chunk.strip()
            if len(chunk) < 50:
                continue
            ids.append(f"{filename}-{i}")
            documents.append(chunk)
            metadatas.append({"source": filename})
    collection.add(ids=ids, documents=documents, metadatas=metadatas)
    return collection

collection = get_collection()

SYNONYMS = {
    "sick leaves": "sick days",
    "sick holidays": "sick days",
    "sick leave": "sick days",
    "annual leave": "vacation days",
    "work from home": "remote work",
    "wfh": "remote work",
    "reimbursement": "expense policy",
    "claims": "expense policy",
}

HR_DOCS = ["Sick leave policy", "Vacation policy", "Remote work policy",
           "Expense policy", "Benefits overview", "Parental leave policy"]
IT_DOCS = ["Password & MFA policy", "VPN setup guide", "Laptop policy",
           "Software install policy", "IT helpdesk guide", "Data security policy"]

EXAMPLES = [
    "How many paid holidays do we get?",
    "How do I connect to the VPN?",
    "sick leaves?",
    "What is the gym membership policy?",
]

def expand_synonyms(question):
    q = question.lower()
    for user_word, doc_word in SYNONYMS.items():
        if user_word in q:
            q = q.replace(user_word, doc_word)
    return q

def ask(question, model_choice):
    question = re.sub(r"^\d+\.\s*", "", question.strip())
    search_question = expand_synonyms(question)
    results = collection.query(query_texts=[search_question], n_results=5)
    top_score = 1 - results["distances"][0][0]
    top_source = results["metadatas"][0][0]["source"]
    if top_score < 0.2:
        return "I don't know", top_source, top_score
    context = "\n\n---\n\n".join(results["documents"][0][:3])
    prompt = (
        "Answer only from the policy text below. The user may use synonyms "
        "for the same topic (for example, 'sick leaves' or 'sick holidays' "
        "means sick days). If the policy covers that topic, answer it. "
        "Only say 'I don't know' if the policy does not cover the topic at all."
        f"\n\nPolicy:\n{context}\n\nQuestion: {search_question}"
    )
    key = KEYS.get(model_choice)
    if not key:
        answer = f"⚠️ {model_choice} is not configured yet. Please choose another model above."
        return answer, top_source, top_score
    if model_choice.startswith("Gemini"):
        client = genai.Client(api_key=key)
        stream = client.models.generate_content_stream(
            model="gemini-3.5-flash", contents=prompt
        )
        answer = (chunk.text for chunk in stream if chunk.text)
    elif model_choice == "OpenAI":
        client = OpenAI(api_key=key)
        stream = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            stream=True,
        )
        answer = (chunk.choices[0].delta.content or "" for chunk in stream)
    else:  # Claude
        client = Anthropic(api_key=key)
        def claude_stream():
            with client.messages.stream(
                model="claude-haiku-4-5",
                max_tokens=1024,
                messages=[{"role": "user", "content": prompt}],
            ) as stream:
                yield from stream.text_stream
        answer = claude_stream()
    return answer, top_source, top_score

st.set_page_config(page_title="ACME Helpdesk Bot", page_icon="🤖", layout="centered")

st.markdown(
    """
    <style>
    @keyframes floaty { 0%,100% { transform: translateY(0); }
                        50% { transform: translateY(-8px); } }
    @keyframes blink { 0%,92%,100% { transform: scaleY(1); }
                       95% { transform: scaleY(0.1); } }
    @keyframes wave { 0%,100% { transform: rotate(0deg); }
                      50% { transform: rotate(-28deg); } }
    @keyframes glow { 0%,100% { opacity:.45; } 50% { opacity:1; } }
    .hero {
        background: linear-gradient(135deg, #1f3a93 0%, #6a1b9a 100%);
        padding: 22px 28px; border-radius: 16px; color: white;
        margin-bottom: 16px; display:flex; align-items:center; gap:22px;
    }
    .hero h1 { color:white; margin:0; font-size:30px; }
    .hero p { color:#e3e8ff; margin:6px 0 0 0; font-size:15px; }
    .bot-wrap { animation: floaty 3s ease-in-out infinite; flex-shrink:0; }
    .bot-eye { transform-origin:center; transform-box:fill-box;
               animation: blink 4s infinite; }
    .bot-arm { transform-origin:88% 18%; transform-box:fill-box;
               animation: wave 1.6s ease-in-out infinite; }
    .bot-antenna { animation: glow 1.4s ease-in-out infinite; }
    .source-box {
        background:#eef2ff; border-left:4px solid #1f3a93;
        padding:8px 12px; border-radius:8px; font-size:14px;
        color:#1f3a93; margin-top:8px;
    }
    </style>
    <div class="hero">
      <div class="bot-wrap">
        <svg width="110" height="110" viewBox="0 0 200 200">
          <line x1="100" y1="18" x2="100" y2="42" stroke="#ffb300" stroke-width="5"/>
          <circle class="bot-antenna" cx="100" cy="14" r="9" fill="#ffb300"/>
          <rect x="42" y="42" width="116" height="92" rx="26" fill="#ffffff"/>
          <rect x="54" y="56" width="92" height="64" rx="18" fill="#dbe7ff"/>
          <circle class="bot-eye" cx="82" cy="84" r="9" fill="#1f3a93"/>
          <circle class="bot-eye" cx="118" cy="84" r="9" fill="#1f3a93"/>
          <path d="M82 104 Q100 118 118 104" stroke="#1f3a93" stroke-width="5"
                fill="none" stroke-linecap="round"/>
          <circle cx="66" cy="100" r="6" fill="#ff9db0" opacity=".8"/>
          <circle cx="134" cy="100" r="6" fill="#ff9db0" opacity=".8"/>
          <rect x="70" y="140" width="60" height="38" rx="14" fill="#ffb300"/>
          <circle cx="100" cy="159" r="9" fill="#6a1b9a"/>
          <g class="bot-arm">
            <line x1="130" y1="148" x2="166" y2="112" stroke="#ffffff"
                  stroke-width="13" stroke-linecap="round"/>
            <circle cx="169" cy="108" r="11" fill="#ffb300"/>
          </g>
          <line x1="70" y1="148" x2="44" y2="172" stroke="#ffffff"
                stroke-width="13" stroke-linecap="round"/>
          <circle cx="42" cy="175" r="11" fill="#ffb300"/>
        </svg>
      </div>
      <div>
        <h1>ACME HR/IT Helpdesk Bot</h1>
        <p>Hi! Ask me about HR or IT policies. Every answer comes only
        from company documents, with its source and score. If the docs
        don't cover it, I say "I don't know" instead of guessing.</p>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Policy documents", "12")
c2.metric("Indexed chunks", "86")
c3.metric("Eval score", "19/20")
c4.metric("Guardrail", "2-layer")

with st.sidebar:
    st.header("📚 Knowledge base")
    st.subheader("HR policies")
    for doc in HR_DOCS:
        st.write("• " + doc)
    st.subheader("IT policies")
    for doc in IT_DOCS:
        st.write("• " + doc)
    st.divider()
    if st.button("🗑️ Clear chat"):
        st.session_state.messages = []
        st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = []
if "pending" not in st.session_state:
    st.session_state.pending = None

st.write("**🧠 Choose AI model:**")
model_choice = st.radio(
    "Choose AI model",
    ["Gemini (free)", "OpenAI", "Claude"],
    index=0,
    horizontal=True,
    label_visibility="collapsed",
    help="Same documents and guardrail — only the answering model changes. Gemini is free; OpenAI and Claude use the owner's API credits.",
)

st.write("**Try an example:**")
cols = st.columns(len(EXAMPLES))
for col, example in zip(cols, EXAMPLES):
    if col.button(example):
        st.session_state.pending = example

for msg in st.session_state.messages:
    with st.chat_message(msg["role"],
                         avatar="🧑" if msg["role"] == "user" else "🤖"):
        st.write(msg["content"])
        if msg.get("source"):
            model_part = f' &nbsp;·&nbsp; 🧠 {msg["model"]}' if msg.get("model") else ""
            st.markdown(
                f'<div class="source-box">📄 Source: <b>{msg["source"]}</b>'
                f' &nbsp;·&nbsp; 🎯 Score: <b>{msg["score"]:.2f}</b>{model_part}</div>',
                unsafe_allow_html=True,
            )

question = st.chat_input("Ask a policy question...")
if st.session_state.pending:
    question = st.session_state.pending
    st.session_state.pending = None

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user", avatar="🧑"):
        st.write(question)
    with st.chat_message("assistant", avatar="🤖"):
        # Visible signal from click until the first word arrives.
        # (The model call only starts when the stream is consumed below,
        # so this placeholder must stay up during write_stream, not before it.)
        processing = st.empty()
        processing.info("🤖 Processing your question... 🔍 Searching 86 policy chunks...")
        try:
            answer, source, score = ask(question, model_choice)
        except Exception:
            answer = f"⚠️ {model_choice} could not answer right now. Please choose another model above."
            source, score = "no source", 0.0
        processing.info(
            f"🤖 Processing... 📄 Found: {source} (score {score:.2f}) "
            f"· ✍️ Generating answer with {model_choice}..."
        )
        if isinstance(answer, str):
            processing.empty()
            st.write(answer)
            final_answer = answer
        else:
            def stream_with_signal():
                first = True
                try:
                    for chunk in answer:
                        if first:
                            processing.empty()
                            first = False
                        yield chunk
                except Exception:
                    processing.empty()
                    yield (f"⚠️ {model_choice} could not answer right now. "
                           "Please choose another model above.")
                if first:
                    processing.empty()
                    yield "I don't know"
            final_answer = st.write_stream(stream_with_signal())
        st.markdown(
            f'<div class="source-box">📄 Source: <b>{source}</b>'
            f' &nbsp;·&nbsp; 🎯 Score: <b>{score:.2f}</b> &nbsp;·&nbsp; 🧠 {model_choice}</div>',
            unsafe_allow_html=True,
        )
    st.session_state.messages.append(
        {"role": "assistant", "content": final_answer, "source": source,
         "score": score, "model": model_choice}
    )
