import json, math, os, glob
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def make_chunks(text, size=500, overlap=50):
    words = text.split()
    chunks, start = [], 0
    while start < len(words):
        end = start + size
        chunks.append(" ".join(words[start:end]))
        start = end - overlap
    return chunks

def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb)

# --- 1. CHUNK all 5 docs ---
all_chunks = []
for path in sorted(glob.glob("*.txt")):
    if path in ("sample_doc.txt", "vacation_policy.txt", "it_password_policy.txt",
                "expense_policy.txt", "remote_work_policy.txt"):
        text = open(path).read()
        for i, c in enumerate(make_chunks(text), 1):
            all_chunks.append({"source": path, "chunk": i, "text": c})

print(f"Total chunks: {len(all_chunks)}")

# --- 2. EMBED the chunks ---
emb = client.embeddings.create(
    input=[c["text"] for c in all_chunks], model="text-embedding-3-small"
)
for c, e in zip(all_chunks, emb.data):
    c["vector"] = e.embedding

# --- 3. RETRIEVE top 3 for the question ---
question = "Do I get a gym membership?"
q_emb = client.embeddings.create(input=[question], model="text-embedding-3-small").data[0].embedding

for c in all_chunks:
    c["score"] = cosine(q_emb, c["vector"])
top3 = sorted(all_chunks, key=lambda x: x["score"], reverse=True)[:3]
# --- CUTOFF: if the best match is weak, don't call the LLM ---
if top3[0]["score"] < 0.3:
    print("\nANSWER: I don't know.")
    print("(No LLM call — top score below 0.3)")

print(f"\nQuestion: {question}\nRetrieved:")
for c in top3:
    print(f"- {c['source']} chunk {c['chunk']} (score {c['score']:.2f})")

# --- 4. GENERATE only from those chunks ---
context = "\n\n".join(
    f"[{c['source']} chunk {c['chunk']}] {c['text']}" for c in top3
)
prompt = f"""You are an HR helpdesk assistant. Answer only from the context below.
If it's not in the context, say "I don't know." Cite the source and chunk like [sample_doc.txt chunk 1].
Context:
{context}
Question: {question}"""

reply = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": prompt}],
)
print("\nANSWER:", reply.choices[0].message.content)