import os
import chromadb
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client_llm = OpenAI()

client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_collection("acme_docs")

# --- Synonym map: words users say -> words in the docs ---
SYNONYMS = {
    "sick leaves": "sick days",
    "sick holidays": "sick days",
    "sick leave": "sick days",
    "annual leave": "vacation days",
    "holidays": "vacation days",
    "work from home": "remote work",
    "wfh": "remote work",
    "reimbursement": "expense policy",
    "claims": "expense policy",
}

def expand_synonyms(question):
    q = question.lower()
    for user_word, doc_word in SYNONYMS.items():
        if user_word in q:
            q = q.replace(user_word, doc_word)
    return q

print("ACME Helpdesk Bot — ask a question, or type 'quit' to exit.\n")

while True:
    question = input("You: ").strip()

    if question.lower() == "quit":
        print("Bot: Goodbye!")
        break
    if not question:
        continue

    search_question = expand_synonyms(question)
    results = collection.query(query_texts=[search_question], n_results=5)
    top_score = 1 - results["distances"][0][0]
    top_source = results["metadatas"][0][0]["source"]
    top_chunk = results["documents"][0][0]

    # --- Zone 3: no match ---
    if top_score < 0.2:
        print(f"Bot: I don't know. (top score {top_score:.2f} — no match)\n")
        continue

    response = client_llm.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "Answer only from the policy text below. The user may use synonyms for the same topic (for example, 'sick leaves' or 'sick holidays' means sick days). If the policy covers that topic, answer it. Only say 'I don't know' if the policy does not cover the topic at all."},
            {"role": "user", "content": f"Policy:\n{top_chunk}\n\nQuestion: {search_question}"},
        ],
    )
    answer = response.choices[0].message.content

    # --- Zone 2: gray zone — clarify, then answer ---
    if top_score < 0.3:
        print(f"Bot: Did you mean the {top_source.replace('_', ' ').replace('.txt', '')}? {answer}")
    # --- Zone 1: confident — answer directly ---
    else:
        print(f"Bot: {answer}")

    print(f"[Source: {top_source}, score {top_score:.2f}]\n")