cat > README.md << 'EOF'
# Playlist Video Search

Search inside a YouTube playlist by meaning. Returns the video, timestamp and a link that jumps to that moment.

## How it works
yt-dlp (captions) -> chunks -> multilingual embeddings -> ChromaDB -> Streamlit UI

## Run
pip install -r requirements.txt
python build_chunks.py   # download captions first with yt-dlp (see below)
python embed.py
streamlit run app.py

## Get captions
yt-dlp --skip-download --write-auto-subs --sub-langs "hi-orig" --sub-format json3 -o "subs/%(id)s" "PLAYLIST_URL"
EOF