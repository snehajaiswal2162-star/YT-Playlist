import json
import glob
import chromadb
from sentence_transformers import SentenceTransformer

# Multilingual model: handles English, Hindi and Hinglish (about 470 MB, downloads once)
model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")

# Load every chunk file
chunks = []
for path in glob.glob("chunks/*.json"):
    with open(path, encoding="utf-8") as f:
        chunks.extend(json.load(f))

print("Total chunks:", len(chunks))

# Create the embeddings (one list of numbers per chunk)
texts = [c["text"] for c in chunks]
embeddings = model.encode(texts, normalize_embeddings=True, show_progress_bar=True)

# Store in ChromaDB (saved on disk in the "db" folder)
client = chromadb.PersistentClient(path="db")
collection = client.get_or_create_collection(
    name="videos",
    metadata={"hnsw:space": "cosine"},
)

collection.upsert(
    ids=[c["chunk_id"] for c in chunks],
    embeddings=embeddings.tolist(),
    documents=texts,
    metadatas=[
    {
        "video_id": c["video_id"],
        "title": c["title"],
        "start": c["start"],
        "end": c["end"],
        "url": c["url"],
    }
    for c in chunks
],
)

print("Stored. Collection size:", collection.count())