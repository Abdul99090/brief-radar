#!/usr/bin/env python3
"""Render demo/demo.mp4 from the REAL captured run transcript.

Honest-playback approach: every line shown is the actual output of the
recorded BriefRadar run (examples/sample-run.txt) and the actual brief it
produced (examples/sample-brief.md). The on-screen caption states the real
wall-clock duration and that playback is accelerated — the live run on a
1.5-vCPU shared VM takes far longer than the 1–5 minute video window the
hackathon asks for.

Usage: python3 make_video.py [transcript] [brief] [out.mp4]
"""

import math
import subprocess
import sys
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
TRANSCRIPT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "examples/sample-run.txt"
BRIEF = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "examples/sample-brief.md"
OUT = Path(sys.argv[3]) if len(sys.argv) > 3 else ROOT / "demo/demo.mp4"

W, H, FPS = 1280, 720, 10
BG = (13, 17, 23)
FG = (201, 209, 217)
DIM = (110, 118, 129)
ACCENT = (88, 166, 255)
GREEN = (63, 185, 80)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
FS = 19
LINE_H = 26
MARGIN = 36
MAX_LINES = (H - 2 * MARGIN) // LINE_H


def wrap_lines(text: str, width: int = 78):
    out = []
    for raw in text.splitlines():
        if not raw.strip():
            out.append("")
            continue
        out.extend(textwrap.wrap(raw, width=width) or [""])
    return out


def card(draw_title, lines, accent=ACCENT):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    f_title = ImageFont.truetype(FONT_B, 34)
    f_body = ImageFont.truetype(FONT, 21)
    y = 170
    d.text((70, y), draw_title, font=f_title, fill=accent)
    y += 76
    for ln in lines:
        d.text((70, y), ln, font=f_body, fill=FG)
        y += 36
    return img


def term_frame(visible_lines, caption):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONT, FS)
    f_cap = ImageFont.truetype(FONT, 16)
    d.rectangle([0, 0, W, 34], fill=(22, 27, 34))
    d.text((12, 7), caption, font=f_cap, fill=DIM)
    y = MARGIN + 12
    for ln in visible_lines[-MAX_LINES:]:
        color = FG
        if ln.startswith("[turn") or ln.startswith("[BriefRadar]"):
            color = ACCENT
        elif "[approval]" in ln:
            color = GREEN
        elif ln.startswith("$"):
            color = GREEN
        d.text((MARGIN, y), ln[:110], font=f, fill=color)
        y += LINE_H
    return img


def main():
    transcript = TRANSCRIPT.read_text(encoding="utf-8", errors="replace")
    brief = BRIEF.read_text(encoding="utf-8", errors="replace") if BRIEF.exists() else ""
    t_lines = wrap_lines(transcript)
    b_lines = wrap_lines(brief)

    # Stream frames straight to disk: holding ~1,400 frames in RAM gets
    # this renderer OOM-killed on small VMs (measured).
    tmp = ROOT / "demo" / "_frames"
    tmp.mkdir(parents=True, exist_ok=True)
    state = {"idx": 0}

    def push(img, secs):
        count = max(1, int(round(secs * FPS)))
        for _ in range(count):
            img.save(tmp / f"f{state['idx']:05d}.png")
            state["idx"] += 1

    title = card(
        "BriefRadar — OpenMinion 0.1 SDK agent",
        [
            "Cortensor Hackathon #5 · solo build by bejo",
            "",
            "Real run, recorded on a 1.5-vCPU shared VM.",
            "Model: qwen2.5:1.5b via Ollama (fully local, no API keys).",
            "Playback is accelerated; the live run takes much longer",
            "on this hardware (see README for measured timings).",
        ],
    )
    push(title, 5)

    # Terminal playback: reveal the transcript progressively.
    total_t = 105.0
    n_chunks = max(1, int(total_t * FPS))
    for i in range(n_chunks + 1):
        frac = i / n_chunks
        shown = max(1, int(len(t_lines) * frac))
        img = term_frame(
            t_lines[:shown],
            "$ .venv/bin/python brief_radar.py   (real output, accelerated playback)",
        )
        push(img, 1 / FPS)

    if b_lines:
        mid = card(
            "The brief the agent saved",
            ["briefs/latest.md — written via the approval-gated save_brief tool:"],
            accent=GREEN,
        )
        push(mid, 3)
        total_b = 25.0
        nb = max(1, int(total_b * FPS))
        for i in range(nb + 1):
            frac = i / nb
            shown = max(1, int(len(b_lines) * frac))
            img = term_frame(b_lines[:shown], "briefs/latest.md")
            push(img, 1 / FPS)

    end = card(
        "BriefRadar",
        [
            "github.com/Abdul99090/brief-radar",
            "",
            "Agent execution · tools · approval-gated writes · sessions",
            "OpenMinion 0.1.20 · Ollama · GitHub + Hacker News APIs",
        ],
        accent=GREEN,
    )
    push(end, 5)

    idx = state["idx"]
    dur = idx / FPS
    print(f"frames={idx} duration={dur:.1f}s")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg", "-y", "-framerate", str(FPS),
            "-i", str(tmp / "f%05d.png"),
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-crf", "28", "-movflags", "+faststart",
            str(OUT),
        ],
        check=True, capture_output=True,
    )
    for f in tmp.glob("*.png"):
        f.unlink()
    tmp.rmdir()
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes, {dur:.0f}s)")


if __name__ == "__main__":
    main()
