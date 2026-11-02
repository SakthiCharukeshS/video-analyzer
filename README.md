---
title: VidLens
emoji: 🎬
sdk: gradio
app_file: app.py
---
# VidLens
Open-source video analyser: yt-dlp -> faster-whisper -> scene keyframes -> VLM -> timeline -> LLM.

```
pip install -r requirements.txt   # needs ffmpeg installed
cp .env.example .env              # add your API key
python app.py                     # web UI
python -m vidlens <url|file> -q "your question"
pytest
```
