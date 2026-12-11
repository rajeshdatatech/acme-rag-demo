def make_chunks(text, size=500, overlap=50):
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = start + size
        chunks.append(" ".join(words[start:end]))
        start = end - overlap
    return chunks

# paste any doc text here, or load from a file
with open("sample_doc.txt") as f:
    text = f.read()

chunks = make_chunks(text)

for i, chunk in enumerate(chunks, 1):
    print(f"\n--- Chunk {i} ---")
    print(chunk[:300], "...")
print(f"\nTotal: {len(chunks)} chunks")