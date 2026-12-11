---
title: LectureLens
emoji: 🎓
colorFrom: blue
colorTo: indigo
sdk: gradio
python_version: "3.12"
app_file: app.py
pinned: false
license: apache-2.0
short_description: Lecture video link to chapters, notes and a quiz
---
# LectureLens

Paste a lecture or tutorial link, get **chapters, key terms, study notes and a quiz**. Every
timestamp links to that moment in the YouTube video. Videos longer than an hour are processed
in parts and merged into one document, which you can download as Markdown.

**How it works (honest version):** the video understanding is done by Google Gemini. LectureLens
adds the lecture-specific prompting, automatic multi-part handling, timestamp correction,
merging, clickable links, export and rate limiting. A slower, more open pipeline
(yt-dlp, faster-whisper, scene keyframes) is available from the command line.

## Run locally
```
pip install -r requirements.txt
cp .env.example .env        # add your free Gemini key
python app.py
```
Open pipeline: `pip install -r requirements-open.txt` (needs ffmpeg), then
`python -m vidlens <url-or-file> -q "your question"`.

## Deploy on Hugging Face Spaces
Create a Gradio Space, push this repo, add `LLM_API_KEY` as a Space secret.
Visitors get `RATE_LIMIT_PER_HOUR` free videos, or can paste their own key.

[https://huggingface.co/spaces/sakthicharukesh/lecturelens](https://sakthicharukesh-lecturelens.hf.space)

## Limitations
- Public videos only (no private, age-restricted or live streams).
- Free Gemini quota is shared: about 8 hours of YouTube video per day per key.
- Parts over 40 minutes use lower frame detail, so small slide text may be missed.
- Names and technical terms can be misheard; check anything important.
- Generated notes and quizzes can contain mistakes.

## Tests
`pip install -r requirements-dev.txt && python -m pytest`

## License
Apache 2.0 (see LICENSE).
