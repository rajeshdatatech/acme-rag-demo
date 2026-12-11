import chromadb

# --- Open the Chroma DB you built in Day 8 (don't re-add chunks) ---
client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_collection("acme_docs")

# --- The 5 questions: what should happen, and what word proves it ---
questions = [
    ("How many sick days do I get?", "answer", "12 sick days"),
    ("How many vacation days do I get?", "answer", "15 vacation days"),
    ("What is the remote work policy?", "answer", "remote"),
    ("What is the parking policy?", "refuse", None),
    ("Do I get a gym membership?", "refuse", None),
]

score = 0
print("Running 5-question eval...\n")
for q, expected, keyword in questions:
    results = collection.query(query_texts=[q], n_results=1)
    top_score = 1 - results["distances"][0][0]
    top_doc = results["documents"][0][0]

    if top_score < 0.3:
        got = "refuse"
    else:
        got = "answer"

    # Correct if: it answered AND the right keyword is in the top doc,
    # or it refused AND it was supposed to refuse
    if got == expected and (expected == "refuse" or keyword.lower() in top_doc.lower()):
        result = "PASS"
        score += 1
    else:
        result = "FAIL"

    print(f"{result} | {q}")
    print(f"       top score {top_score:.2f} | expected {expected}, got {got}")

print(f"\nEval score: {score}/5")