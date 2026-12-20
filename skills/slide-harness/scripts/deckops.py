"""Slide-level operations: duplicate a slide (with background image), insert/move in order."""
import copy
from pptx.oxml.ns import qn

R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


def duplicate(prs, src):
    """Append a copy of `src` (shapes, background, image relations) and return it."""
    new = prs.slides.add_slide(src.slide_layout)
    tree = new.shapes._spTree
    for el in list(tree):
        if el.tag.endswith("}sp") or el.tag.endswith("}pic") or el.tag.endswith("}grpSp") \
                or el.tag.endswith("}cxnSp") or el.tag.endswith("}graphicFrame"):
            tree.remove(el)
    remap = {}
    for rId, rel in src.part.rels.items():
        if rel.reltype.endswith("/image") or rel.reltype.endswith("/hdphoto"):
            remap[rId] = new.part.relate_to(rel._target, rel.reltype)
    def fix(el):
        for node in el.iter():
            for attr in ("embed", "link", "id"):
                key = f"{{{R_NS}}}{attr}"
                if node.get(key) in remap:
                    node.set(key, remap[node.get(key)])
        return el
    for el in src.shapes._spTree:
        if el.tag.endswith(("}sp", "}pic", "}grpSp", "}cxnSp", "}graphicFrame")):
            tree.append(fix(copy.deepcopy(el)))
    src_bg = src._element.cSld.find(qn("p:bg"))
    if src_bg is not None:
        cSld = new._element.cSld
        old = cSld.find(qn("p:bg"))
        if old is not None:
            cSld.remove(old)
        cSld.insert(0, fix(copy.deepcopy(src_bg)))
    return new


def sld_id(prs, slide):
    for el in prs.slides._sldIdLst:
        if el.get(qn("r:id")) and prs.part.related_part(el.get(qn("r:id"))) is slide.part:
            return el
    raise KeyError("slide not in list")


def place_after(prs, slide, anchor):
    lst = prs.slides._sldIdLst
    el, a = sld_id(prs, slide), sld_id(prs, anchor)
    lst.remove(el)
    a.addnext(el)


def number_of(prs, slide):
    for i, s in enumerate(prs.slides, 1):
        if s.part is slide.part:
            return i
