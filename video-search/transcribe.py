import json
from faster_whisper import WhisperModel

VIDEO_ID = "99Plmx-RO_A"
AUDIO_PATH = f"audio/{VIDEO_ID}.mp3"
OUT_PATH = f"transcripts/{VIDEO_ID}.json"

# "small" is a good balance for English / mixed language on CPU
model = WhisperModel("small", device="cpu", compute_type="int8")

print("Transcribing... (first run downloads the model, about 500 MB)")
segments, info = model.transcribe(AUDIO_PATH,  language="hi", vad_filter=True, word_timestamps=True)

print("Detected language:", info.language)

data = []
for seg in segments:
    print(f"[{seg.start:.1f}s - {seg.end:.1f}s] {seg.text}")
    data.append({
        "start": seg.start,
        "end": seg.end,
        "text": seg.text.strip(),
        "words": [
            {"text": w.word, "start": w.start, "end": w.end}
            for w in seg.words
        ],
    })

with open(OUT_PATH, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print("Saved to", OUT_PATH)