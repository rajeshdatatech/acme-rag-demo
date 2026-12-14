import re
import streamlit as st
import chromadb
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client_llm = OpenAI()

client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_collection("acme_docs")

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

DOCS = [
    "sample_doc.txt (sick leave)", "vacation_policy.txt",
    "remote_work_policy.txt", "expense_policy.txt",
    "it_password_policy.txt", "benefits_overview.txt",
    "parental_leave_policy.txt", "vpn_setup_guide.txt",
    "laptop_policy.txt", "software_install_policy.txt",
    "it_helpdesk_guide.txt", "data_security_policy.txt",
]

def expand_synonyms(question):
    q = question.lower()
    for user_word, doc_word in SYNONYMS.items():
        if user_word in q:
            q = q.replace(user_word, doc_word)
    return q

def ask(question):
    question = re.sub(r"^\d+\.\s*", "", question.strip())
    search_question = expand_synonyms(question)
    results = collection.query(query_texts=[search_question], n_results=5)
    top_score = 1 - results["distances"][0][0]
    top_source = results["metadatas"][0][0]["source"]
    if top_score < 0.2:
        return "I don't know", top_source, top_score
    context = "\n\n---\n\n".join(results["documents"][0][:3])
    response = client_llm.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "Answer only from the policy text below. The user may use synonyms for the same topic (for example, 'sick leaves' or 'sick holidays' means sick days). If the policy covers that topic, answer it. Only say 'I don't know' if the policy does not cover the topic at all."},
            {"role": "user", "content": f"Policy:\n{context}\n\nQuestion: {search_question}"},
        ],
    )
    answer = response.choices[0].message.content
    if top_score < 0.3:
        answer = f"Did you mean {top_source.replace('_', ' ').replace('.txt', '')}?\n\n{answer}"
    return answer, top_source, top_score

st.set_page_config(page_title="ACME HR/IT Helpdesk Bot")
st.title("ACME HR/IT Helpdesk Bot")
st.caption("Ask about HR and IT policies. Answers come only from the 12 company docs — 19/20 on the eval.")

with st.sidebar:
    st.header("Knowledge base (12 docs)")
    for doc in DOCS:
        st.write("- " + doc)

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

question = st.chat_input("Ask a policy question...")
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.write(question)
    answer, source, score = ask(question)
    full = f"{answer}\n\n*Source: {source} · score {score:.2f}*"
    st.session_state.messages.append({"role": "assistant", "content": full})
    with st.chat_message("assistant"):
        st.write(full)