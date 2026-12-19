import chromadb
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
client = chromadb.PersistentClient(path="db")
collection = client.get_collection("videos")

def fmt(seconds):
    s = int(seconds)
    return f"{s // 60}:{s % 60:02d}"

while True:
    query = input("\nSearch (or 'q' to quit): ").strip()
    if query.lower() == "q":
        break
    if not query:
        continue

    q_emb = model.encode([query], normalize_embeddings=True).tolist()
    res = collection.query(query_embeddings=q_emb, n_results=5)

    for doc, meta, dist in zip(res["documents"][0], res["metadatas"][0], res["distances"][0]):
        score = 1 - dist  # cosine similarity: higher is better
        print(f"\n[{fmt(meta['start'])}]  match: {score:.2f}")
        print(meta["url"])
        print(doc[:200] + ("..." if len(doc) > 200 else ""))