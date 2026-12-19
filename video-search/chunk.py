import json
import re
import os

VIDEO_ID = "99Plmx-RO_A"
IN_PATH = f"transcripts/{VIDEO_ID}.json"
OUT_PATH = f"chunks/{VIDEO_ID}.json"

MAX_WORDS_PER_SENTENCE = 40   # force a cut if no full stop appears
TARGET_WORDS_PER_CHUNK = 50   # chunk size (whole sentences only)
OVERLAP_SENTENCES = 1         # last sentence is repeated in the next chunk

# sentence end: . ? ! and the Hindi full stop ।
SENTENCE_END = re.compile(r"[.?!।]$")

with open(IN_PATH, encoding="utf-8") as f:
    segments = json.load(f)

# 1. Flatten all segments into one stream of words
words = [w for seg in segments for w in seg["words"]]

# 2. Build sentences from the word stream
def make_item(ws):
    return {
        "text": "".join(w["text"] for w in ws).strip(),
        "start": ws[0]["start"],
        "end": ws[-1]["end"],
    }

sentences, cur = [], []
for w in words:
    cur.append(w)
    ends_here = SENTENCE_END.search(w["text"].strip())
    if ends_here or len(cur) >= MAX_WORDS_PER_SENTENCE:
        sentences.append(make_item(cur))
        cur = []
if cur:
    sentences.append(make_item(cur))

# 3. Group whole sentences into chunks
def word_count(items):
    return sum(len(s["text"].split()) for s in items)

chunks, group = [], []
for s in sentences:
    group.append(s)
    if word_count(group) >= TARGET_WORDS_PER_CHUNK:
        chunks.append(group)
        group = group[-OVERLAP_SENTENCES:] if OVERLAP_SENTENCES else []
if group and (not chunks or group != chunks[-1][-len(group):]):
    chunks.append(group)

# 4. Save with metadata
os.makedirs("chunks", exist_ok=True)
result = []
for i, g in enumerate(chunks):
    start = g[0]["start"]
    result.append({
        "chunk_id": f"{VIDEO_ID}_{i}",
        "video_id": VIDEO_ID,
        "text": " ".join(s["text"] for s in g),
        "start": round(start, 1),
        "end": round(g[-1]["end"], 1),
        "url": f"https://www.youtube.com/watch?v={VIDEO_ID}&t={int(start)}s",
    })

with open(OUT_PATH, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print(f"{len(sentences)} sentences -> {len(result)} chunks")
for c in result[:5]:
    print(f"\n[{c['start']}s - {c['end']}s]  {c['url']}")
    print(c["text"])