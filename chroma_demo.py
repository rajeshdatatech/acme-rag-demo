import chromadb

# --- Load the 5 sample docs (1 chunk each, same as rag_demo.py) ---
filenames = ["sample_doc.txt", "vacation_policy.txt",
             "it_password_policy.txt", "expense_policy.txt",
             "remote_work_policy.txt"]
docs = []
ids = []
metadatas = []
for i, filename in enumerate(filenames):
    with open(filename) as f:
        docs.append(f.read())
        ids.append(f"chunk-{i+1}")
        metadatas.append({"source": filename})

# --- Store them in Chroma (saved on disk in ./chroma_db) ---
# hnsw:space "cosine" = same 0-1 score scale as Day 7
client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection(
    "acme_docs", metadata={"hnsw:space": "cosine"})
collection.add(documents=docs, ids=ids, metadatas=metadatas)
print(f"Stored {len(docs)} chunks in Chroma.")

# --- Ask the sick-days question ---
question = "How many sick days do I get?"
results = collection.query(query_texts=[question], n_results=3)

print(f"\nQuestion: {question}")
print("Retrieved:")
for doc, meta, dist in zip(results["documents"][0],
                           results["metadatas"][0],
                           results["distances"][0]):
    score = 1 - dist  # cosine distance -> similarity
    print(f"- {meta['source']} (score {score:.2f})")

# --- Same 0.3 cutoff as Day 7 ---
top_score = 1 - results["distances"][0][0]
if top_score < 0.3:
    print("\nANSWER: I don't know.")
    print("(No LLM call — top score below 0.3)")
else:
    print(f"\nTop chunk ({results['metadatas'][0][0]['source']}):")
    print(results["documents"][0][0][:300])