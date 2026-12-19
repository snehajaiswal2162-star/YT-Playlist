import os, re, json, glob
import yt_dlp

PLAYLIST_URL = "https://www.youtube.com/playlist?list=PLKnIA16_RmvaTbihpo4MtzVm4XOQa0ER0"
CHUNK_SECONDS = 40
STEP_SECONDS = 30   # 40s chunks, 10s overlap

os.makedirs("chunks", exist_ok=True)

# 1. Video titles
with yt_dlp.YoutubeDL({"extract_flat": True, "quiet": True}) as ydl:
    info = ydl.extract_info(PLAYLIST_URL, download=False)
titles = {e["id"]: e["title"] for e in info["entries"] if e}

# 2. Caption file -> list of (seconds, text)
def load_events(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    out = []
    for ev in data.get("events", []):
        if "segs" not in ev:
            continue
        text = "".join(s.get("utf8", "") for s in ev["segs"]).replace("\n", " ").strip()
        if text:
            out.append((ev["tStartMs"] / 1000, text))
    return out

total = 0
for path in sorted(glob.glob("subs/*.hi-orig.json3")):
    vid = os.path.basename(path).split(".")[0]
    events = load_events(path)
    if not events:
        print("EMPTY:", vid)
        continue

    end_time = events[-1][0]
    chunks, s = [], 0.0
    while s <= end_time:
        text = " ".join(t for (tt, t) in events if s <= tt < s + CHUNK_SECONDS)
        text = re.sub(r"\s+", " ", text).strip()
        if len(text.split()) >= 8:   # skip near-empty windows
            chunks.append({
                "chunk_id": f"{vid}_{int(s)}",
                "video_id": vid,
                "title": titles.get(vid, vid),
                "text": text,
                "start": round(s, 1),
                "end": round(s + CHUNK_SECONDS, 1),
                "url": f"https://www.youtube.com/watch?v={vid}&t={int(s)}s",
            })
        s += STEP_SECONDS

    with open(f"chunks/{vid}.json", "w", encoding="utf-8") as f:
        json.dump(chunks, f, ensure_ascii=False, indent=2)
    total += len(chunks)
    print(f"{titles.get(vid, vid)[:55]:55s} {len(chunks)} chunks")

print("\nTotal chunks:", total)