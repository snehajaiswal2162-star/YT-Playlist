import streamlit as st
import chromadb
from sentence_transformers import SentenceTransformer

st.set_page_config(page_title="Playlist Search", layout="wide")
st.title("Playlist Search")

# ---------- Settings ----------
st.sidebar.header("Settings")
THRESHOLD = st.sidebar.slider(
    "Relevance threshold", min_value=0.0, max_value=1.0, value=0.35, step=0.01,
    help="Results scoring below this are treated as not relevant.",
)
N_RESULTS = st.sidebar.slider("Max results", 1, 10, 5)

# ---------- Load model and database once ----------
@st.cache_resource
def load():
    model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
    col = chromadb.PersistentClient(path="db").get_collection("videos")
    return model, col

model, col = load()

def fmt(seconds):
    s = int(seconds)
    return f"{s // 60}:{s % 60:02d}"

# ---------- Search box ----------
query = st.text_input(
    "What are you looking for?",
    placeholder="e.g. how does a hash map work",
)

if query:
    q = model.encode([query], normalize_embeddings=True).tolist()
    res = col.query(query_embeddings=q, n_results=N_RESULTS)

    all_hits = [
        (doc, meta, 1 - dist)
        for doc, meta, dist in zip(
            res["documents"][0], res["metadatas"][0], res["distances"][0]
        )
    ]
    hits = [h for h in all_hits if h[2] >= THRESHOLD]

    # Reset the selected result when the query changes
    if st.session_state.get("last_q") != query:
        st.session_state.sel = 0
        st.session_state.last_q = query

    if not hits:
        best = max((h[2] for h in all_hits), default=0)
        st.warning("Not found: this topic doesn't seem to be covered in this playlist.")
        st.caption(f"Best match score was {best:.2f}, below the threshold of {THRESHOLD:.2f}.")
        st.stop()

    left, right = st.columns([1, 1])

    with left:
        st.subheader(f"Results ({len(hits)})")
        for i, (doc, meta, score) in enumerate(hits):
            title = meta.get("title", meta["video_id"])
            with st.container(border=True):
                st.markdown(f"**{title}**")
                st.markdown(f"Timestamp: **{fmt(meta['start'])}**  |  Match: **{score:.2f}**")
                st.write(doc[:220] + ("..." if len(doc) > 220 else ""))
                if st.button("Play this", key=f"play_{i}"):
                    st.session_state.sel = i

    with right:
        st.subheader("Video")
        sel = min(st.session_state.get("sel", 0), len(hits) - 1)
        _, meta, _ = hits[sel]
        st.video(
            f"https://www.youtube.com/watch?v={meta['video_id']}",
            start_time=int(meta["start"]),
        )
        st.caption(f"Starts at {fmt(meta['start'])}")