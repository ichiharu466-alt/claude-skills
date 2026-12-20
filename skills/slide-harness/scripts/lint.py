#!/usr/bin/env python3
"""Text-only check of YAML specs. Run this instead of rendering; render only when lint is clean.

usage: lint.py SPEC.yaml [...]
Prints one line per problem; prints OK when clean. Exit 1 on errors.
Limits encode the presenter's rules: 1 slide = 1 message, little text, visible emphasis.
"""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from specio import load

VAGUE = ["ほぼ", "かなり", "非常に", "とても", "大幅", "様々", "などなど"]
LIMITS = {  # field: (max items, max chars per item)
    "points": (4, 48), "steps": (6, None), "rows": (6, None), "items": (8, None),
}
ACCENT = re.compile(r"==[^=]+==")
MARK = re.compile(r"==|\*\*|`|\$")
MATHMARK = re.compile(r"\$[^$]*\$")
GUESS = ["と思われる", "だろう", "と考えられる", "かもしれない", "と推測"]
# (box width in inches, font pt) of the bullet text per layout, from slidekit.py
POINT_BOX = {"points": (11.73, 21), "flow": (11.73, 19), "rows": (11.73, 19), "compare": (11.73, 19),
             "bars": (11.73, 19), "figure": (5.16, 20), "big": (7.53, 20)}


def L(s):
    """visible length: ascii counts 0.55"""
    s = MATHMARK.sub(lambda m: re.sub(r"[_^]\{|\}|[_^]", "", m.group(0)), str(s))
    s = MARK.sub("", s)
    return sum(0.55 if ord(c) < 128 else 1 for c in s)


def all_text(sp):
    out = [sp.get("message", ""), sp.get("sub", ""), sp.get("eq", "")] + list(sp.get("points") or [])
    for st in sp.get("steps") or []:
        out += [st.get("h", ""), st.get("b", "")]
    for r in sp.get("rows") or []:
        out += [r.get("label", ""), r.get("text", ""), r.get("before", ""), r.get("after", "")]
    out += [str(sp.get("big", "")), sp.get("caption", "")]
    for it in sp.get("items") or []:
        out.append(f"{it.get('label', '')} {it.get('value', '')}")
    out += [r.get("note", "") for r in sp.get("rows") or []]
    return [t for t in out if t]


def check(sp):
    e, w = [], []
    no = sp.get("no", "?")
    if sp.get("kind") == "divider":
        return [] if sp.get("title") and sp.get("after") is not None else [f"{no}: ERROR divider needs title and after"]
    if sp.get("new") and sp.get("after") is None:
        e.append("new slide needs 'after'")
    m = sp.get("message")
    if not m:
        e.append("message missing (1 slide = 1 message)")
    elif L(m) > 30:
        e.append(f"message {L(m):.0f} chars > 30: shorten")
    if sp.get("sub") and L(sp["sub"]) > 48:
        e.append(f"sub {L(sp['sub']):.0f} > 48")
    lay = sp.get("layout", "points")
    for key, (mx, mc) in LIMITS.items():
        v = sp.get(key) or []
        if len(v) > mx:
            e.append(f"{key}: {len(v)} > {mx}")
        if mc:
            for t in v:
                if L(t) > mc:
                    e.append(f"{key} item {L(t):.0f} > {mc}: '{str(t)[:20]}…' → move detail to notes")
    for st in sp.get("steps") or []:
        n = len(sp["steps"])
        hb = 14 if n <= 4 else 10
        bb = 48 if n <= 4 else 32
        if sp.get("dir") == "down":
            hb, bb = 20, 46
        if L(st.get("h", "")) > hb: e.append(f"step head '{st.get('h')}' > {hb}")
        if L(st.get("b", "")) > bb: e.append(f"step body '{str(st.get('b'))[:15]}…' > {bb}")
    for r in sp.get("rows") or []:
        if L(r.get("label", "")) > 8: e.append(f"row label '{r['label']}' > 8")
        for k in ("text", "before", "after"):
            if r.get(k) and L(r[k]) > (70 if k == "text" else 45):
                e.append(f"row {k} '{str(r[k])[:15]}…' too long")
    total = sum(L(t) for t in all_text(sp))
    if total > 340:
        e.append(f"total text {total:.0f} chars > 340: move details to notes")
    if total < 130:
        e.append(f"total text {total:.0f} chars < 130: too thin. Add what supports the message "
                 "(condition, number, why it matters) as points or step bodies")
    if lay in ("flow", "bars", "big", "figure", "compare") and len(sp.get("points") or []) < 2 \
            and not any(st.get("b") for st in sp.get("steps") or []):
        e.append("visual alone: add 2-4 points explaining what the figure shows and why")
    if lay == "points" and len(sp.get("points") or []) < 3:
        e.append("points layout needs 3-4 points")
    n_acc = sum(len(ACCENT.findall(str(t))) for t in all_text(sp))
    if lay != "big" and n_acc == 0:
        e.append("no ==accent==: mark the 1–2 things the audience must remember")
    if n_acc > 3:
        e.append(f"{n_acc} accents > 3: emphasis loses meaning")
    # Japanese wraps anywhere in PowerPoint: warn when the last line of a bullet keeps only 1-4 chars
    bw, pt = POINT_BOX.get(lay, POINT_BOX["points"])
    cpl = bw / (pt / 72) - 1.5          # chars per line incl. the "・" bullet; メイリオ is wide
    for t in sp.get("points") or []:
        n = L(t) + 1
        if n > cpl and 0 < n % cpl <= 4:
            w.append(f"point '{str(t)[:12]}…' wraps leaving {n % cpl:.0f} chars on the last line: "
                     f"keep it under {cpl:.0f} chars or cut at a phrase boundary")
    if lay == "points" and any(str(t).count("→") >= 2 for t in sp.get("points") or []):
        w.append("a chain of → in points: show a process as layout: flow (arrow diagram), not as text")
    for t in all_text(sp):
        for g in GUESS:
            if g in str(t) and "考察" not in str(t):
                w.append(f"guess '{g}': if not a sourced fact, label it 考察： or move it to notes")
        for v in VAGUE:
            if v in str(t):
                w.append(f"vague word '{v}': use a number + condition")
    if not sp.get("cite"):
        e.append("cite missing (paper / official GitHub only)")
    if lay in ("flow",) and not sp.get("steps"): e.append("flow needs steps")
    if lay in ("rows", "compare") and not sp.get("rows"): e.append(f"{lay} needs rows")
    if lay == "bars" and not sp.get("items"): e.append("bars needs items")
    return [f"{no}: ERROR {x}" for x in e] + [f"{no}: warn {x}" for x in w]


bad = 0
for f in sys.argv[1:]:
    for sp in load(f):
        for line in check(sp):
            print(line); bad += "ERROR" in line
print("OK" if not bad else f"{bad} errors")
sys.exit(1 if bad else 0)
