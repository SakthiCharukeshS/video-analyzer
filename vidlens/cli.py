import argparse

from .pipeline import run


def main() -> None:
    ap = argparse.ArgumentParser(prog="vidlens", description="Analyse a video from a URL or file.")
    ap.add_argument("source", help="video URL or local file path")
    ap.add_argument("-q", "--question", default="", help="optional question about the video")
    ap.add_argument("--timeline", action="store_true", help="also print the raw timeline")
    a = ap.parse_args()

    res = run(a.source, a.question, progress=lambda f, m: print(f"[{f:4.0%}] {m}"))
    print("\n=== SUMMARY ===\n" + res.summary)
    if res.answer:
        print("\n=== ANSWER ===\n" + res.answer)
    if a.timeline:
        print("\n=== TIMELINE ===\n" + res.timeline_text)


if __name__ == "__main__":
    main()
