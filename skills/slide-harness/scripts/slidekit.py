"""slidekit: turn a short YAML slide spec into native, editable PowerPoint shapes.

Style is fixed here so agents never write drawing code:
  white background, black text, thin dark-gray lines, one accent colour (dark red)
  used ONLY through ==double equals== in text; **double stars** = black bold; `code` = Consolas.
  $math$ = Cambria Math italic (x_{i}, x^{2} become sub/superscripts); `eq:` draws one boxed, centred formula.
Fonts: メイリオ for latin + east-asian (one family only; Cambria Math only for maths, Consolas only for code).
"""
import re, copy
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree

FONT, MONO, MATH = "メイリオ", "Consolas", "Cambria Math"
BLACK = RGBColor(0, 0, 0)
GRAY = RGBColor(0x59, 0x59, 0x59)      # secondary text
LINE = RGBColor(0x40, 0x40, 0x40)      # box / arrow lines
ACCENT = RGBColor(0xC0, 0x00, 0x00)    # the only accent colour
BAR = RGBColor(0xA6, 0xA6, 0xA6)

X0, X1 = 0.6, 12.73                    # content area (inches)
Y_MSG, Y_BOTTOM = 1.05, 6.4             # below 6.45 = citation, then footer band
W = X1 - X0

TOKEN = re.compile(r"(==[^=]+==|\*\*[^*]+\*\*|`[^`]+`|\$[^$]+\$)")
SCRIPT = re.compile(r"([_^])(\{[^}]*\}|[A-Za-z0-9])")


# ---------------------------------------------------------------- text helpers
def _font(run, size, bold=False, color=BLACK, mono=False):
    f = run.font
    f.size = Pt(size); f.bold = bold; f.color.rgb = color
    name = MONO if mono else FONT
    f.name = name
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rPr, qn(tag))
        el.set("typeface", FONT if tag == "a:ea" else name)


def math_runs(par, text, size, color=BLACK, bold=False):
    """Cambria Math italic for every symbol and variable; _{..} / ^{..} become sub/superscripts."""
    pos = 0
    pieces = []
    for m in SCRIPT.finditer(text):
        pieces.append((text[pos:m.start()], 0))
        body = m.group(2)
        pieces.append((body[1:-1] if body.startswith("{") else body, -25000 if m.group(1) == "_" else 30000))
        pos = m.end()
    pieces.append((text[pos:], 0))
    for t, base in pieces:
        if not t:
            continue
        r = par.add_run(); r.text = t
        f = r.font; f.size = Pt(size); f.italic = True; f.bold = bold; f.color.rgb = color; f.name = MATH
        rPr = r._r.get_or_add_rPr()
        for tag in ("a:ea", "a:cs"):
            el = rPr.find(qn(tag))
            if el is None:
                el = etree.SubElement(rPr, qn(tag))
            el.set("typeface", MATH)
        if base:
            rPr.set("baseline", str(base))


def rich(par, text, size, bold=False, color=BLACK):
    """Append marked-up text to a paragraph."""
    for part in TOKEN.split(str(text)):
        if not part:
            continue
        if part.startswith("=="):
            r = par.add_run(); r.text = part[2:-2]; _font(r, size, True, ACCENT)
        elif part.startswith("**"):
            r = par.add_run(); r.text = part[2:-2]; _font(r, size, True, color)
        elif part.startswith("`"):
            r = par.add_run(); r.text = part[1:-1]; _font(r, size - 1, bold, color, mono=True)
        elif part.startswith("$"):
            math_runs(par, part[1:-1], size, color, bold)
        else:
            r = par.add_run(); r.text = part; _font(r, size, bold, color)


def textbox(slide, x, y, w, h, lines, size=20, bold=False, color=BLACK, align="l",
            anchor="t", space=4, bullet=None):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    if isinstance(lines, str):
        lines = [lines]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
        if i:
            p.space_before = Pt(space)
        rich(p, (bullet + line) if bullet else line, size, bold, color)
    return tb


def box(slide, x, y, w, h, head=None, body=None, hl=False, hsize=18, bsize=14, align="c"):
    shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.background()
    shp.line.color.rgb = ACCENT if hl else LINE
    shp.line.width = Pt(2.25 if hl else 1)
    shp.shadow.inherit = False
    tf = shp.text_frame; tf.word_wrap = True
    for m in ("margin_left", "margin_right"):
        setattr(tf, m, Inches(0.08))
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    first = True
    for txt, size, b, col in ((head, hsize, True, BLACK), (body, bsize, False, GRAY)):
        if not txt:
            continue
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER if align == "c" else PP_ALIGN.LEFT
        if not first:
            p.space_before = Pt(4)
        rich(p, txt, size, b, col); first = False
    return shp


def arrow(slide, x1, y1, x2, y2, color=LINE, width=1.5):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color; c.line.width = Pt(width)
    ln = c.line._get_or_add_ln()
    tail = etree.SubElement(ln, qn("a:tailEnd")); tail.set("type", "triangle")
    return c


def hline(slide, x1, x2, y):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y), Inches(x2), Inches(y))
    c.line.color.rgb = BAR; c.line.width = Pt(0.75)


# ---------------------------------------------------------------- slide reset
def clear_body(slide, keep_pictures=False):
    """Delete everything except placeholders (page no.) and the title text box."""
    title = None
    for sh in slide.shapes:
        if sh.has_text_frame and not sh.is_placeholder and sh.top is not None \
                and sh.top < Inches(0.9) and sh.text_frame.text.strip():
            title = sh; break
    kept_pics = []
    for sh in list(slide.shapes):
        if sh.is_placeholder or (title is not None and sh._element is title._element):
            continue
        if keep_pictures and sh.shape_type == 13:
            kept_pics.append(sh); continue
        sh._element.getparent().remove(sh._element)
    # remove empty title duplicates (e.g. text box holding only a full-width space)
    return title, kept_pics


def set_title(title_shape, text):
    if title_shape is None or not text:
        return
    tf = title_shape.text_frame
    p = tf.paragraphs[0]
    runs = p.runs
    if runs:
        runs[0].text = text
        for r in runs[1:]:
            r._r.getparent().remove(r._r)
    for extra in tf.paragraphs[1:]:
        extra._p.getparent().remove(extra._p)


def set_notes(slide, text):
    if text:
        slide.notes_slide.notes_text_frame.text = text.strip()


# ---------------------------------------------------------------- layouts
def L_points(slide, spec, y):
    pts = spec.get("points") or []
    if pts:
        textbox(slide, X0 + 0.2, y, W - 0.4, Y_BOTTOM - y, pts, size=spec.get("size", 21),
                bullet="・", space=16)


def L_flow(slide, spec, y):
    steps = spec["steps"]; n = len(steps)
    down = spec.get("dir") == "down"
    pts = spec.get("points") or []
    bottom = Y_BOTTOM - (0.48 * len(pts) + 0.3 if pts else 0) - (0.5 if spec.get("loop") else 0)
    if down:
        gap = 0.18; h = max(0.42, min(0.8, (bottom - y - gap * (n - 1)) / n))
        lw = 1.9 if any(s.get("who") for s in steps) else 0
        x = X0 + lw + 0.15 if lw else X0 + 1.0; w = X1 - x - (0 if lw else 1.0)
        for i, s in enumerate(steps):
            yy = y + i * (h + gap)
            if s.get("who"):
                textbox(slide, X0, yy, lw, h, s["who"], size=16, bold=True, align="r", anchor="m")
            line = f"**{s.get('h', '')}**" + (f"　{s['b']}" if s.get("b") else "")
            shp = box(slide, x, yy, w, h, None, None, s.get("hl"))
            textbox(slide, x + 0.15, yy, w - 0.3, h, line, size=18, anchor="m")
            if i < n - 1:
                arrow(slide, x + w / 2, yy + h, x + w / 2, yy + h + gap)
        yend = y + n * h + (n - 1) * gap
    else:
        gap = 0.45 if n <= 5 else 0.35
        w = (W - gap * (n - 1)) / n; h = min(1.9, bottom - y)
        for i, s in enumerate(steps):
            xx = X0 + i * (w + gap)
            box(slide, xx, y, w, h, s.get("h"), s.get("b"), s.get("hl"),
                hsize=18 if n <= 5 else 16, bsize=16 if n <= 4 else 14)
            if i < n - 1:
                arrow(slide, xx + w + 0.04, y + h / 2, xx + w + gap - 0.04, y + h / 2)
        yend = y + h
        if spec.get("loop"):
            a, b = spec.get("loop_from", n), spec.get("loop_to", 2)
            xa = X0 + (a - 1) * (w + gap) + w / 2; xb = X0 + (b - 1) * (w + gap) + w / 2
            yl = yend + 0.3
            for (x1, y1, x2, y2) in ((xa, yend, xa, yl), (xa, yl, xb, yl)):
                c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
                c.line.color.rgb = LINE; c.line.width = Pt(1.5)
            arrow(slide, xb, yl, xb, yend)
            textbox(slide, min(xa, xb) + 0.2, yl + 0.02, abs(xa - xb) - 0.4, 0.45, spec["loop"], size=15, align="c")
            yend = yl + 0.45
    if pts:
        textbox(slide, X0 + 0.2, yend + 0.3, W - 0.4, Y_BOTTOM - yend - 0.3, pts, size=19, bullet="・", space=8)


def L_rows(slide, spec, y):
    rows = spec["rows"]; n = len(rows)
    lw = spec.get("label_w", 2.6)
    h = min(1.05, (Y_BOTTOM - y) / n)
    for i, r in enumerate(rows):
        yy = y + i * h
        textbox(slide, X0, yy, lw, h, r["label"], size=20, bold=True, anchor="m")
        textbox(slide, X0 + lw + 0.2, yy, W - lw - 0.2, h, r["text"].split("\n") if isinstance(r["text"], str) else r["text"],
                size=19 if len(str(r["text"])) > 40 else 20, anchor="m", space=0)
        if i < n - 1:
            hline(slide, X0, X1, yy + h)


def L_compare(slide, spec, y):
    rows = spec["rows"]; n = len(rows)
    lw, aw = 2.2, 0.7
    cw = (W - lw - aw - 0.3) / 2
    heads = spec.get("heads", ["変更前", "変更後"])
    textbox(slide, X0 + lw + 0.15, y, cw, 0.4, heads[0], size=16, bold=True, color=GRAY)
    textbox(slide, X0 + lw + 0.15 + cw + aw, y, cw, 0.4, heads[1], size=16, bold=True, color=GRAY)
    y += 0.45
    pts = spec.get("points") or []
    avail = Y_BOTTOM - y - (0.48 * len(pts) + 0.3 if pts else 0)
    gapr = 0.45 if any(r.get("note") for r in rows) else 0.2
    h = min(1.1, avail / n - gapr)
    for i, r in enumerate(rows):
        yy = y + i * (h + gapr)
        textbox(slide, X0, yy, lw, h, r["label"], size=20, bold=True, anchor="m")
        xb = X0 + lw + 0.15
        box(slide, xb, yy, cw, h, None, None)
        textbox(slide, xb + 0.1, yy, cw - 0.2, h, r["before"], size=18, anchor="m")
        arrow(slide, xb + cw + 0.1, yy + h / 2, xb + cw + aw - 0.1, yy + h / 2)
        xa = xb + cw + aw
        box(slide, xa, yy, cw, h, None, None)
        textbox(slide, xa + 0.1, yy, cw - 0.2, h, r["after"], size=18, anchor="m")
        if r.get("note"):
            textbox(slide, xa, yy + h, cw, 0.3, r["note"], size=14, color=GRAY)
    if pts:
        yp = y + n * (h + gapr) + 0.1
        textbox(slide, X0 + 0.2, yp, W - 0.4, Y_BOTTOM - yp, pts, size=19, bullet="・", space=8)


def L_figure(slide, spec, y, kept):
    pts = spec.get("points") or []
    side = spec.get("side", "right")
    fw = W * (0.55 if pts else 1.0)
    fx = X1 - fw if side == "right" else X0
    fh = Y_BOTTOM - y
    pic = None
    if spec.get("image"):
        pic = slide.shapes.add_picture(spec["image"], Inches(fx), Inches(y))
    elif kept:
        pic = kept[0]
    if pic is not None:
        r = pic.width / pic.height
        w, h = Inches(fw), Inches(fw) / r
        if h > Inches(fh):
            h = Inches(fh); w = h * r
        pic.width, pic.height = int(w), int(h)
        pic.left = int(Inches(fx) + (Inches(fw) - w) / 2); pic.top = int(Inches(y))
    if pts:
        tx = X0 if side == "right" else X0 + fw + 0.3
        textbox(slide, tx, y, W - fw - 0.3, fh, pts, size=20, bullet="・", space=14)


def L_bars(slide, spec, y):
    items = spec["items"]; n = len(items)
    unit = spec.get("unit", "%"); vmax = spec.get("max", max(i["value"] for i in items))
    lw = 2.4; bw = W - lw - 1.4
    pts = spec.get("points") or []
    bottom = Y_BOTTOM - (0.48 * len(pts) + 0.3 if pts else 0)
    h = min(0.7, (bottom - y) / n)
    for i, it in enumerate(items):
        yy = y + i * h
        hl = it.get("hl")
        textbox(slide, X0, yy, lw, h, it["label"], size=18, bold=hl, align="r", anchor="m")
        bl = max(0.02, bw * it["value"] / vmax)
        r = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(X0 + lw + 0.15), Inches(yy + h * 0.18),
                                   Inches(bl), Inches(h * 0.64))
        r.fill.solid(); r.fill.fore_color.rgb = ACCENT if hl else BAR
        r.line.fill.background(); r.shadow.inherit = False
        textbox(slide, X0 + lw + 0.2 + bl, yy, 1.4, h, f"{it['value']}{unit}", size=18, bold=hl,
                color=ACCENT if hl else BLACK, anchor="m")
    yp = y + n * h
    if spec.get("approx"):   # values read off a bar chart in the paper, not from a table
        textbox(slide, X0 + lw + 0.15, yp, bw, 0.3, "値は論文のグラフからの読み取り値（概算）", size=12, color=GRAY)
        yp += 0.3
    if pts:
        textbox(slide, X0 + 0.2, yp + 0.3, W - 0.4, Y_BOTTOM - yp - 0.3, pts,
                size=19, bullet="・", space=8)


def L_big(slide, spec, y):
    pts = spec.get("points") or []
    bw = 4.2 if pts else W
    textbox(slide, X0, y + 0.3, bw, 1.6, f"=={spec['big']}==", size=66, align="c", anchor="m")
    if spec.get("caption"):
        textbox(slide, X0, y + 1.95, bw, 1.0, spec["caption"], size=18, align="c")
    if pts:
        textbox(slide, X0 + bw + 0.4, y + 0.3, W - bw - 0.4, Y_BOTTOM - y - 0.3, pts, size=20, bullet="・", space=14)


LAYOUTS = {"points": L_points, "flow": L_flow, "rows": L_rows, "compare": L_compare,
           "figure": L_figure, "bars": L_bars, "big": L_big}


def build_slide(slide, spec, refs):
    title, kept = clear_body(slide, keep_pictures=spec.get("keep_pictures", False))
    set_title(title, spec.get("title"))
    y = Y_MSG
    textbox(slide, X0, y, W, 0.6, spec["message"], size=26, bold=True)
    y += 0.68
    if spec.get("sub"):
        textbox(slide, X0, y, W, 0.45, spec["sub"], size=16, color=GRAY)
        y += 0.5
    y += 0.25
    if spec.get("eq"):       # one formula: thin box, centred inside the box only
        shp = box(slide, X0, y, W, 0.85, None, None)   # full content width: no centred column
        p = shp.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        math_runs(p, str(spec["eq"]).strip("$"), 26)
        y += 1.05
    layout = spec.get("layout", "points")
    if layout == "figure":
        L_figure(slide, spec, y, kept)
    else:
        LAYOUTS[layout](slide, spec, y)
    cites = [refs.get(str(c), str(c)) for c in spec.get("cite", [])]
    if cites:
        textbox(slide, 3.2, 6.45, X1 - 3.2, 0.45, cites, size=10, color=GRAY, align="r", anchor="b", space=0)
    set_notes(slide, spec.get("notes"))
