import os
import re
import chromadb

DOC_FILES = [
    "sample_doc.txt",
    "vacation_policy.txt",
    "remote_work_policy.txt",
    "expense_policy.txt",
    "it_password_policy.txt",
    "benefits_overview.txt",
    "parental_leave_policy.txt",
    "vpn_setup_guide.txt",
    "laptop_policy.txt",
    "software_install_policy.txt",
    "it_helpdesk_guide.txt",
    "data_security_policy.txt",
]

def chunk_by_section(text, source):
    # Split on numbered section headings like "1. ENTITLEMENT"
    parts = re.split(r"\n(?=\d+\.\s+[A-Z])", text)
    chunks = []
    for i, part in enumerate(parts):
        part = part.strip()
        if len(part) < 50:   # skip title/header fragments
            continue
        chunks.append({
            "id": f"{source}-chunk-{i}",
            "text": part,
            "source": source,
        })
    return chunks

all_chunks = []
for filename in DOC_FILES:
    with open(filename, "r") as f:
        text = f.read()
    chunks = chunk_by_section(text, filename)
    print(f"{filename}: {len(chunks)} chunks")
    all_chunks.extend(chunks)

print(f"\nTotal chunks: {len(all_chunks)}")

# --- Store in Chroma (fresh collection) ---
client = chromadb.PersistentClient(path="./chroma_db")
try:
    client.delete_collection("acme_docs")
except Exception:
    pass
collection = client.create_collection(
    "acme_docs",
    metadata={"hnsw:space": "cosine"},
)

collection.add(
    ids=[c["id"] for c in all_chunks],
    documents=[c["text"] for c in all_chunks],
    metadatas=[{"source": c["source"]} for c in all_chunks],
)

print(f"Stored {len(all_chunks)} chunks in Chroma.")