"""Gradio frontend. Run locally: python app.py  |  Deploy: Hugging Face Space (SDK: gradio)."""
import gradio as gr

from vidlens.ingest import IngestError
from vidlens.pipeline import run


def analyse(url, file, question, progress=gr.Progress()):
    source = (url or "").strip() or file
    if not source:
        raise gr.Error("Paste a video link or upload a file.")
    try:
        res = run(source, question or "", progress=lambda f, m: progress(f, desc=m))
    except IngestError as e:
        raise gr.Error(str(e))
    except RuntimeError as e:
        raise gr.Error(str(e))
    return res.summary, res.answer or "(no question asked)", res.timeline_text


with gr.Blocks(title="VidLens - open video analyser") as demo:
    gr.Markdown("# VidLens\nOpen-source video analyser: speech + visuals + timestamps. "
                "Links may be blocked on shared servers; file upload always works.")
    with gr.Row():
        with gr.Column():
            url = gr.Textbox(label="Video link (YouTube etc.)")
            file = gr.File(label="...or upload a video", type="filepath",
                           file_types=["video"])
            question = gr.Textbox(label="Ask something (optional)")
            btn = gr.Button("Analyse", variant="primary")
        with gr.Column():
            summary = gr.Markdown(label="Summary")
            answer = gr.Markdown(label="Answer")
    with gr.Accordion("Raw timeline", open=False):
        timeline = gr.Textbox(lines=18, show_copy_button=True, label="Timeline")
    btn.click(analyse, [url, file, question], [summary, answer, timeline])

if __name__ == "__main__":
    demo.queue(max_size=8, default_concurrency_limit=1).launch()
