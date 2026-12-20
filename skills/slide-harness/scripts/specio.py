"""Load a spec file; on YAML errors print ONE line (file:line: reason) and exit."""
import sys, yaml


def load(path):
    try:
        d = yaml.safe_load(open(path))
    except yaml.YAMLError as e:
        m = getattr(e, "problem_mark", None)
        where = f"{path}:{m.line + 1}" if m else path
        sys.exit(f"YAML error {where}: {getattr(e, 'problem', e)} (quote the value with ' ')")
    if not isinstance(d, dict) or "slides" not in d:
        sys.exit(f"{path}: top level must be 'slides: [...]'")
    out = []
    for sp in d["slides"]:
        if False in sp:            # YAML 1.1 reads a bare `no:` as False
            sp["slide"] = sp.pop(False)
        if "slide" not in sp and "new" not in sp:
            sys.exit(f"{path}: every entry needs 'slide: <number>' or 'new: <id>' + 'after:'")
        sp["no"] = sp.get("new") or sp["slide"]
        out.append(sp)
    return out
