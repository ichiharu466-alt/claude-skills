#!/usr/bin/env python3
"""Cheap text overview of a deck, grouped by blue section-divider slides.

usage: sections.py deck.pptx [--json]
A divider = slide whose only non-empty text is one short string and that has no
page-number text (e.g. "ASPIREの設計", "Mujoco"). Each slide prints as one line:
  no | title | first body line (truncated) | #pictures
Use this instead of rendering the whole deck.
"""
import sys, json
from pptx import Presentation
from pptx.util import Emu

TITLE_MAX_TOP = Emu(914400 * 0.9)


def texts(slide):
    out = []
    for sh in slide.shapes:
        if sh.has_text_frame and sh.text_frame.text.strip():
            out.append(sh)
    return out


def is_divider(slide):
    t = [sh for sh in texts(slide) if not sh.is_placeholder]
    nums = [sh for sh in texts(slide) if sh.is_placeholder]
    return len(t) == 1 and not nums and len(t[0].text_frame.text.strip()) <= 30


def title_of(slide):
    for sh in texts(slide):
        if not sh.is_placeholder and sh.top is not None and sh.top < TITLE_MAX_TOP:
            return sh.text_frame.text.strip().replace("　", " ")
    return ""


def overview(path):
    prs = Presentation(path)
    sections, cur = [], {"name": "(main)", "divider": None, "slides": []}
    for i, s in enumerate(prs.slides, 1):
        if is_divider(s):
            sections.append(cur)
            cur = {"name": texts(s)[0].text_frame.text.strip(), "divider": i, "slides": []}
            continue
        title = title_of(s)
        body = [sh.text_frame.text.strip().split("\n")[0] for sh in texts(s)
                if not sh.is_placeholder and sh.text_frame.text.strip().replace("　", " ") != title]
        pics = sum(1 for sh in s.shapes if sh.shape_type == 13)
        cur["slides"].append({"no": i, "title": title, "first": (body[0][:40] if body else ""),
                              "n_text": len(body), "pics": pics})
    sections.append(cur)
    return [s for s in sections if s["slides"] or s["divider"]]


if __name__ == "__main__":
    secs = overview(sys.argv[1])
    if "--json" in sys.argv:
        print(json.dumps(secs, ensure_ascii=False, indent=1)); sys.exit()
    for sec in secs:
        rng = f"{sec['slides'][0]['no']}-{sec['slides'][-1]['no']}" if sec["slides"] else "-"
        print(f"## {sec['name']}  (divider {sec['divider']}, slides {rng})")
        for s in sec["slides"]:
            empty = "  [EMPTY]" if s["n_text"] == 0 and s["pics"] == 0 else ""
            print(f"  {s['no']:>2} | {s['title'][:28]} | {s['first']} | pic{s['pics']}{empty}")
