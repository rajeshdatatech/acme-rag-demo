import os
import chromadb
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client_llm = OpenAI()

# --- Open the Chroma DB from Day 8 ---
client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_collection("acme_docs")

print("ACME Helpdesk Bot — ask a question, or type 'quit' to exit.\n")

# --- Chat loop ---
while True:
    question = input("You: ").strip()

    if question.lower() == "quit":
        print("Bot: Goodbye!")
        break

    if not question:
        continue

    results = collection.query(query_texts=[question], n_results=3)
    top_score = 1 - results["distances"][0][0]
    top_source = results["metadatas"][0][0]["source"]
    top_chunk = results["documents"][0][0]

    # --- Same 0.3 cutoff as Day 7 ---
    if top_score < 0.3:
        print(f"Bot: I don't know. (top score {top_score:.2f} — below 0.3, no LLM call)\n")
        continue

    # --- NEW: generate an answer from the retrieved chunk ---
    response = client_llm.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "Answer only from the policy text below. If the answer is not in it, say 'I don't know'."},
            {"role": "user", "content": f"Policy:\n{top_chunk}\n\nQuestion: {question}"},
        ],
    )
    answer = response.choices[0].message.content

    print(f"Bot: {answer}")
    print(f"[Source: {top_source}, score {top_score:.2f}]\n")