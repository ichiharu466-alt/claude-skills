#!/usr/bin/env python3
"""Apply YAML slide specs to a deck.

usage: build.py DECK.pptx SPEC.yaml [SPEC2.yaml ...] -o OUT.pptx [--refs refs.yaml]

Entries:
  slide: 26                 edit existing slide 26 (numbers = ORIGINAL deck numbers)
  slide: 39, move_after: 37 also move it
  new: aspire-why, after: 24        insert a new content slide after original 24
  new: x2, after: aspire-why        ...or after another new slide (ids are free text)
  new: sec-mujoco, after: 20, kind: divider, title: Mujoco   new blue divider slide
Writes OUT.pptx and OUT.map.json ({id or original no: final no}).
"""
import sys, os, argparse, json, yaml
from pptx import Presentation
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import slidekit, deckops
from specio import load
from sections import is_divider

ap = argparse.ArgumentParser()
ap.add_argument("deck"); ap.add_argument("specs", nargs="+")
ap.add_argument("-o", "--out", required=True); ap.add_argument("--refs")
a = ap.parse_args()

refs = {}
if a.refs and os.path.exists(a.refs):
    refs = {str(k): v for k, v in (yaml.safe_load(open(a.refs)) or {}).items()}

prs = Presentation(a.deck)
orig = {i: s for i, s in enumerate(prs.slides, 1)}
divider_tpl = next((s for s in orig.values() if is_divider(s)), None)
def is_content(sl):  # normal slide: page number + title text box in the blue band
    return any(sh.is_placeholder for sh in sl.shapes) and any(
        sh.has_text_frame and not sh.is_placeholder and sh.top is not None
        and sh.top < 914400 * 0.9 and sh.text_frame.text.strip() for sh in sl.shapes)


def content_template(after):
    """nearest normal slide at/after the insertion point (same section look)"""
    n = after if isinstance(after, int) else None
    if n is None:
        return None
    for k in list(range(n, len(orig) + 1)) + list(range(n - 1, 0, -1)):
        if is_content(orig[k]):
            return orig[k]

entries, seen = [], {}
for f in a.specs:
    for s in load(f):
        key = s.get("new") or s["slide"]
        if key in seen:
            sys.exit(f"'{key}' defined in both {seen[key]} and {f}")
        seen[key] = f; entries.append(s)

by_key = {}
# 1) edit existing slides first (numbers refer to the original deck)
for s in entries:
    if "new" not in s:
        sl = orig[s["slide"]]; by_key[s["slide"]] = sl
        slidekit.build_slide(sl, s, refs)
# 2) create new slides
last_after = {}
new_after = {s["new"]: s.get("after") for s in entries if "new" in s}
for s in entries:
    if "new" in s:
        tpl_kind = s.get("kind", "content")
        root = s.get("after")
        while root in new_after:            # after another new slide → use its anchor
            root = new_after[root]
        src = divider_tpl if tpl_kind == "divider" else (orig.get(s.get("template", 0)) or content_template(root))
        sl = deckops.duplicate(prs, src)
        by_key[s["new"]] = sl
        if tpl_kind == "divider":
            t = [sh for sh in sl.shapes if sh.has_text_frame and sh.text_frame.text.strip()][0]
            slidekit.set_title(t, s["title"])
        else:
            slidekit.build_slide(sl, s, refs)
# 3) order: moves and insertions, in file order
for s in entries:
    target = s.get("after") if "new" in s else s.get("move_after")
    if target is None:
        continue
    anchor_key = last_after.get(target, target)
    anchor = by_key.get(anchor_key) or orig.get(anchor_key)
    if anchor is None:
        sys.exit(f"after/move_after '{target}' not found")
    me = by_key[s.get("new") or s["slide"]]
    deckops.place_after(prs, me, anchor)
    last_after[target] = s.get("new") or s["slide"]
missing = [s["new"] for s in entries if "new" in s and "after" not in s]
if missing:
    sys.exit(f"new slides need 'after': {missing}")

prs.save(a.out)
final = {str(k): deckops.number_of(prs, v) for k, v in by_key.items()}
json.dump(final, open(os.path.splitext(a.out)[0] + ".map.json", "w"), ensure_ascii=False, indent=0)
print(f"{len(prs.slides)} slides -> {a.out}")
print("final numbers:", ", ".join(f"{k}→{v}" for k, v in sorted(final.items(), key=lambda x: x[1])))
