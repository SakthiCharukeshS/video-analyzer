"""LectureLens web app. Local: python app.py | Deploy: Hugging Face Space (SDK: gradio)."""
import dataclasses
import queue
import threading
import time
import uuid

import gradio as gr

try:  # only exists on Hugging Face ZeroGPU Spaces; harmless everywhere else
    import spaces

    @spaces.GPU
    def _gpu_placeholder():
        pass
except ImportError:
    pass

from vidlens.config import get_settings
from vidlens.housekeeping import cleanup_old
from vidlens.lecture import analyze_lecture
from vidlens.ratelimit import RateLimiter
from vidlens.security import validate_source

BASE = get_settings()
IP_LIMITER = RateLimiter(BASE.rate_limit_per_hour, 3600)
DAY_LIMITER = RateLimiter(BASE.daily_cap, 86400)


def _client_ip(request: gr.Request | None) -> str:
    if request is None:
        return "local"
    fwd = request.headers.get("x-forwarded-for", "")
    return fwd.split(",")[0].strip() or (request.client.host if request.client else "unknown")


def analyse(url, file, question, user_key, request: gr.Request):
    url = (url or "").strip()
    # The link box must be a real http(s) link. Never treat typed text as a server file path.
    if url and not url.lower().startswith(("http://", "https://")):
        raise gr.Error("Enter a full link starting with https://")
    source = url or file
    if not source:
        raise gr.Error("Paste a video link or upload a file.")
    try:
        validate_source(source, BASE.max_upload_mb)
    except ValueError as e:
        raise gr.Error(str(e))

    cleanup_old(BASE.workdir, "lecture_notes_*.md", 3600)

    key = (user_key or "").strip()
    settings = dataclasses.replace(BASE, api_key=key) if key else BASE
    if not key:   # shared server key: per-visitor limit, then a global daily cap
        ip = _client_ip(request)
        if not IP_LIMITER.allow(ip):
            mins = max(1, IP_LIMITER.retry_after(ip) // 60)
            raise gr.Error(f"Free limit reached ({BASE.rate_limit_per_hour} videos/hour). "
                           f"Try again in ~{mins} min, or paste your own free Gemini API key.")
        if not DAY_LIMITER.allow("global"):
            IP_LIMITER.refund(ip)
            raise gr.Error("Today's free capacity is used up. Come back tomorrow, "
                           "or paste your own free Gemini API key.")

    q: queue.Queue = queue.Queue()
    out: dict = {}

    def report(msg):
        print(msg, flush=True)
        q.put(msg)

    def target():
        try:
            out["res"] = analyze_lecture(settings, source, question or "", progress=report)
        except Exception as e:
            out["err"] = e
        finally:
            q.put(None)

    threading.Thread(target=target, daemon=True).start()
    start, status = time.time(), "Starting..."
    yield "⏳ Starting...", gr.skip(), gr.skip()
    while True:
        try:
            item = q.get(timeout=1)
        except queue.Empty:
            yield f"⏳ {status}  ({int(time.time() - start)}s elapsed)", gr.skip(), gr.skip()
            continue
        if item is None:
            break
        status = item

    if "err" in out:
        raise gr.Error(str(out["err"]))
    res = out["res"]
    path = BASE.workdir / f"lecture_notes_{uuid.uuid4().hex[:6]}.md"
    path.write_text(res.markdown, encoding="utf-8")
    note = " (some parts failed, see notes)" if res.warning else ""
    yield f"✅ Done in {int(time.time() - start)}s ({res.n_parts} part(s)){note}", res.markdown, str(path)


with gr.Blocks(title="LectureLens") as demo:
    gr.Markdown(
        "# 🎓 LectureLens\n"
        "Paste a lecture or tutorial link and get **chapters, key terms, study notes and a quiz**, "
        "with timestamps that jump to that moment in the video.\n\n"
        "*Public YouTube links or an uploaded file. Long videos are processed in 1-hour parts "
        "automatically. Powered by Google Gemini. Notes can contain mistakes; verify important "
        "details. Your own API key is used only for your request and is never stored.*"
    )
    with gr.Row():
        with gr.Column():
            url = gr.Textbox(label="YouTube link (public videos)")
            file = gr.File(label="...or upload a video file", type="filepath", file_types=["video"])
            question = gr.Textbox(label="Ask something about it (optional)")
            user_key = gr.Textbox(label="Your Gemini API key (optional, skips the free limit)",
                                  type="password")
            btn = gr.Button("Make study notes", variant="primary")
        with gr.Column():
            status = gr.Textbox(label="Status", interactive=False)
            download = gr.File(label="Download notes (.md)")
    notes = gr.Markdown()
    btn.click(analyse, [url, file, question, user_key], [status, notes, download])

if __name__ == "__main__":
    demo.queue(max_size=10, default_concurrency_limit=2).launch()
