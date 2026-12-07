"""Gradio frontend. Run locally: python app.py  |  Deploy: Hugging Face Space (SDK: gradio)."""
import queue
import threading
import time

import gradio as gr

from vidlens.pipeline import run


def analyse(url, file, question):
    source = (url or "").strip() or file
    if not source:
        raise gr.Error("Paste a video link or upload a file.")

    q: queue.Queue = queue.Queue()
    out: dict = {}

    def report(frac, msg):
        print(f"[{frac:4.0%}] {msg}", flush=True)
        q.put((frac, msg))

    def worker():
        try:
            out["res"] = run(source, question or "", progress=report)
        except Exception as e:  # shown to the user below
            out["err"] = e
        finally:
            q.put(None)

    threading.Thread(target=worker, daemon=True).start()

    start, status = time.time(), "Starting..."
    yield "⏳ Starting...", gr.skip(), gr.skip(), gr.skip()
    while True:
        try:
            item = q.get(timeout=1)
        except queue.Empty:
            elapsed = int(time.time() - start)
            yield f"⏳ {status}  ({elapsed}s elapsed)", gr.skip(), gr.skip(), gr.skip()
            continue
        if item is None:
            break
        frac, msg = item
        status = f"{msg} ({frac:.0%})"

    if "err" in out:
        raise gr.Error(str(out["err"]))
    res = out["res"]
    total = int(time.time() - start)
    yield f"✅ Done in {total}s", res.summary, res.answer or "(no question asked)", res.timeline_text


with gr.Blocks(title="VidLens - open video analyser") as demo:
    gr.Markdown("# VidLens\nOpen-source video analyser: speech + visuals + timestamps. "
                "Links may be blocked on shared servers; file upload always works.")
    with gr.Row():
        with gr.Column():
            url = gr.Textbox(label="Video link (YouTube etc.)")
            file = gr.File(label="...or upload a video", type="filepath", file_types=["video"])
            question = gr.Textbox(label="Ask something (optional)")
            btn = gr.Button("Analyse", variant="primary")
        with gr.Column():
            status = gr.Textbox(label="Status", interactive=False)
            summary = gr.Markdown()
            answer = gr.Markdown()
    with gr.Accordion("Raw timeline", open=False):
        timeline = gr.Textbox(lines=18, label="Timeline")
    btn.click(analyse, [url, file, question], [status, summary, answer, timeline])

if __name__ == "__main__":
    demo.queue(max_size=8, default_concurrency_limit=1).launch()
