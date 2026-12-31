"""Copy of parse_any from ../structured_entry/posthoc.py (format-agnostic form parser)."""
import importlib.util
import os
import re

_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "structured_entry", "score.py")
_spec = importlib.util.spec_from_file_location("v1_score", _p)
score = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(score)


def parse_any(text):
    f = score.parse_s(text)
    if f:
        return f
    out = {}
    for ln in text.splitlines():
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if len(cells) < 2:
            continue
        key = re.sub(r"\s*\(.*$", "", cells[0]).strip("* ").lower().replace(" ", "_")
        if key in score.FIELDS + [k + "_quote" for k in score.FIELDS]:
            out[key] = cells[1]
            if len(cells) >= 3 and key in score.FIELDS and cells[2] not in ("", "\u2014", "-"):
                out.setdefault(key + "_quote", cells[2])
            if key.endswith("_quote") and out[key] in ("\u2014", "-", "") and len(cells) >= 3:
                out[key] = cells[2]
    return out

