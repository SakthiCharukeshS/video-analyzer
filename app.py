"""Gradio frontend. Run locally: python app.py  |  Deploy: Hugging Face Space (SDK: gradio).

Two modes:
  Fast  - sends the link/file straight to Gemini (seconds-minutes, YouTube links work, 1h+ videos)
  Open  - local pipeline: yt-dlp + Whisper + keyframes + VLM (slower, short videos, fully open parts)
"""
import dataclasses
import queue
import threading
import time

import gradio as gr

from vidlens.config import get_settings
from vidlens.gemini_native import analyze_fast
from vidlens.pipeline import run
from vidlens.timeline import fmt_ts

FAST = "Fast (Gemini: links, long videos)"
OPEN = "Open pipeline (Whisper + frames, slower, short videos)"


def _settings(user_key: str):
    s = get_settings()
    return dataclasses.replace(s, api_key=user_key.strip()) if (user_key or "").strip() else s


def _stream(work, status_prefix=""):
    """Run work(report) in a thread; yield (status_text) while waiting; return its result."""
    q: queue.Queue = queue.Queue()
    out: dict = {}

    def report(msg):
        print(msg, flush=True)
        q.put(msg)

    def target():
        try:
            out["res"] = work(report)
        except Exception as e:
            out["err"] = e
        finally:
            q.put(None)

    threading.Thread(target=target, daemon=True).start()
    start, status = time.time(), "Starting..."
    while True:
        try:
            item = q.get(timeout=1)
        except queue.Empty:
            yield f"⏳ {status}  ({int(time.time() - start)}s elapsed)"
            continue
        if item is None:
            break
        status = item
    if "err" in out:
        raise gr.Error(str(out["err"]))
    return out["res"], int(time.time() - start)


def _fast_job(source, question, user_key, state, continuing):
    s = _settings(user_key)
    state = dict(state or {})
    if not continuing:
        state = {"source": source, "parts": [], "next_min": 0}
    start_min = state["next_min"]
    prior = "\n\n".join(state["parts"])

    res, secs = yield from _stream(
        lambda rep: analyze_fast(s, state["source"], question, start_min, prior,
                                 part_index=len(state["parts"]), progress=rep)
    )
    n = len(state["parts"]) + 1
    state["parts"].append(f"### Part {n}: {fmt_ts(res.start_s)} to {fmt_ts(res.end_s)}\n\n{res.text}")
    state["next_min"] = res.end_s / 60
    state["has_more"] = res.has_more

    note = ""
    if res.has_more:
        note = ("\n\n---\n*Analysed up to " + fmt_ts(res.end_s) + ". "
                + ("The video is longer. " if res.duration_s else "There may be more video. ")
                + "Press **Continue** to analyse the next part (earlier parts are remembered).*")
    shown = "\n\n---\n\n".join(state["parts"]) + note
    btn = gr.update(visible=res.has_more, value=f"Continue: next {s.segment_minutes} min ▶")
    return (f"✅ Done in {secs}s", shown, "", "(Fast mode has no raw timeline)", state, btn)


def _open_job(source, question, user_key):
    s = _settings(user_key)
    res, secs = yield from _stream(lambda rep: run(source, question or "", settings=s,
                                                   progress=lambda f, m: rep(f"{m} ({f:.0%})")))
    return (f"✅ Done in {secs}s", res.summary, res.answer or "(no question asked)",
            res.timeline_text, {}, gr.update(visible=False))


def analyse(mode, url, file, question, user_key, state):
    source = (url or "").strip() or file
    if not source:
        raise gr.Error("Paste a video link or upload a file.")
    gen = (_fast_job(source, question, user_key, state, False) if mode == FAST
           else _open_job(source, question, user_key))
    final = yield from _relay(gen)
    yield final


def continue_analysis(mode, url, file, question, user_key, state):
    if not state or not state.get("source"):
        raise gr.Error("Nothing to continue. Run an analysis first.")
    final = yield from _relay(_fast_job(None, question, user_key, state, True))
    yield final


def _relay(gen):
    """Forward status strings as UI updates; return the generator's final tuple."""
    try:
        while True:
            status = next(gen)
            yield status, gr.skip(), gr.skip(), gr.skip(), gr.skip(), gr.skip()
    except StopIteration as stop:
        return stop.value


with gr.Blocks(title="VidLens - open video analyser") as demo:
    gr.Markdown("# VidLens\nOpen-source video analyser: speech + visuals + timestamps.")
    state = gr.State({})
    with gr.Row():
        with gr.Column():
            mode = gr.Radio([FAST, OPEN], value=FAST, label="Mode")
            url = gr.Textbox(label="Video link (YouTube etc.)")
            file = gr.File(label="...or upload a video", type="filepath", file_types=["video"])
            question = gr.Textbox(label="Ask something (optional)")
            user_key = gr.Textbox(label="Your Gemini API key (optional, used only for your request)",
                                  type="password")
            btn = gr.Button("Analyse", variant="primary")
            cont = gr.Button("Continue", visible=False)
        with gr.Column():
            status = gr.Textbox(label="Status", interactive=False)
            summary = gr.Markdown()
            answer = gr.Markdown()
    with gr.Accordion("Raw timeline (open mode)", open=False):
        timeline = gr.Textbox(lines=18, label="Timeline")

    outs = [status, summary, answer, timeline, state, cont]
    ins = [mode, url, file, question, user_key, state]
    btn.click(analyse, ins, outs)
    cont.click(continue_analysis, ins, outs)

if __name__ == "__main__":
    demo.queue(max_size=8, default_concurrency_limit=2).launch()
