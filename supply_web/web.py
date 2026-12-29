"""supply_web/web.py -- close the books on each cell, then check the seams.

Experimental. Co-authored. CC0. Standard library only. Frame: README.md. Data: web.json.

  python supply_web/web.py            print every cell and seam
  python supply_web/web.py --json     the same, machine readable
  python supply_web/gaps.py           the gaps alone, each with its equation

gap = in - out - change in store. A gap says a flow or an error is unlisted or
mismeasured; a closed cell does not prove that nothing is missing.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

CLOSES = "CLOSES"        # every listed flow and the store measured, gap inside the tolerance
FLAGGED = "FLAGGED"      # every listed flow and the store measured, gap outside the tolerance
OPEN = "OPEN"            # at least one flow, the store or the tolerance is VOID: no verdict
EMPTY = "EMPTY"          # the store was worked out by subtraction, so closing proves nothing

AGREES = "AGREES"
DISAGREES = "DISAGREES"
ONE_SIDED = "ONE_SIDED"  # one side is VOID
SAME_ROUTE = "SAME_ROUTE"  # both sides come from one measurement: a copy, not a check


def number(x):
    """A finite number, or None for VOID. Anything else is a data error, not a VOID."""
    if x is None:
        return None
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
        raise ValueError("not a finite number or null: %r" % (x,))
    return float(x)


def close_cell(cell):
    ins, outs, void = 0.0, 0.0, []
    for f in cell["flows"]:
        v = number(f["value"])
        if f["way"] not in ("in", "out"):
            raise ValueError("flow way must be in or out: %s" % f["id"])
        if v is None:
            void.append(f["id"])
        elif v < 0:
            raise ValueError("negative flow %s: turn it round instead" % f["id"])
        elif not f.get("source"):
            raise ValueError("number without a source: %s %s" % (cell["id"], f["id"]))
        elif f["way"] == "in":
            ins += v
        else:
            outs += v
    store = cell["store"]
    change = number(store["change"])
    if change is None:
        void.append("store")
    elif not store.get("source"):
        raise ValueError("store without a source: %s" % cell["id"])
    void += ["store: " + k for k, v in store.get("parts", {}).items() if number(v) is None]
    tol = number(cell["tolerance"]["fraction"])
    if tol is None:
        void.append("tolerance")
    elif not 0 <= tol < 1:
        raise ValueError("tolerance must be a fraction from 0 to under 1: %s" % cell["id"])
    turnover = max(ins + max(-(change or 0.0), 0.0), outs + max(change or 0.0, 0.0))
    unlocated = ins - outs - (change or 0.0)
    r = {"id": cell["id"], "name": cell["name"], "unit": cell["unit"], "in": ins, "out": outs,
         "store_change": change, "void": void, "turnover": turnover, "tolerance": tol}
    if void:
        # With a VOID on the page the difference is only what has not been placed yet.
        r.update(state=OPEN, gap=None, gap_fraction=None, not_placed=unlocated)
        return r
    r.update(gap=unlocated, gap_fraction=unlocated / turnover if turnover else 0.0, not_placed=None)
    if not store.get("independent"):
        r["state"] = EMPTY
    elif abs(r["gap_fraction"]) <= tol:
        r["state"] = CLOSES
    else:
        r["state"] = FLAGGED
    return r


def check_seam(seam):
    a, b = number(seam["a"]["value"]), number(seam["b"]["value"])
    r = {"id": seam["id"], "between": seam["between"], "a": a, "b": b, "unit": seam["unit"], "difference": None}
    if a is None or b is None:
        r["state"] = ONE_SIDED
        return r
    if seam["a"]["route"] == seam["b"]["route"] and seam["a"]["source"] == seam["b"]["source"]:
        r["state"] = SAME_ROUTE
        return r
    r["difference"] = a - b
    slack = number(seam["tolerance_fraction"]) * max(abs(a), abs(b))
    if seam["relation"] == "a==b":
        ok = abs(a - b) <= slack
    elif seam["relation"] == "a<=b":
        ok = a - b <= slack
    else:
        raise ValueError("unknown relation %r" % seam["relation"])
    r["state"] = AGREES if ok else DISAGREES
    r["same_window"] = bool(seam.get("same_window"))   # False: a lead to follow, not a finding
    return r


def reattach(web, cells, seams):
    """What to do when a cell or seam fails: mark it, list what leans on it, say where to look
    one layer down. No other cell's state, number or place in the web is changed."""
    bad = {c["id"]: "cell gap" for c in cells if c["state"] in (FLAGGED, EMPTY)}
    for s in seams:
        if s["state"] == DISAGREES:
            for cid in s["between"]:
                bad.setdefault(cid, "seam %s" % s["id"])
    by_id = {c["id"]: c for c in web["cells"]}
    out = []
    for cid in sorted(bad):
        seen, queue = set(), [cid]
        while queue:                       # everything upstream that leans on it, at any distance
            here = queue.pop()
            for other, needs in web["leans_on"].items():
                if here in needs and other not in seen and other != cid:
                    seen.add(other)
                    queue.append(other)
        out.append({"cell": cid, "why": bad[cid], "leaning_on_it": sorted(seen),
                    "look_down_at": by_id.get(cid, {}).get("lower_cells", [])})
    return out


def run(web):
    ids = [c["id"] for c in web["cells"]]
    if len(ids) != len(set(ids)):
        raise ValueError("two cells share an id")
    known = set(ids) | set(web["waiting_cells"])
    for s in web["seams"]:
        for cid in s["between"]:
            if cid not in known:
                raise ValueError("seam %s names a cell that is not in the web: %s" % (s["id"], cid))
    cells = [close_cell(c) for c in web["cells"]]
    seams = [check_seam(s) for s in web["seams"]]
    return {"cells": cells, "seams": seams, "reattach": reattach(web, cells, seams)}


def report(web, res, gaps=()):
    """With gaps (gaps.json) given, every VOID is printed with its symbol."""
    sym = {f: "  <- %s %s" % (g["id"], g["symbol"]) for g in gaps for f in g["fills"]}
    raw = {c["id"]: c for c in web["cells"]}
    out = ["SUPPLY WEB, experimental", ""]
    for r in res["cells"]:
        c = raw[r["id"]]
        out.append("%s  %-8s %s" % (r["id"], r["state"], r["name"]))
        out.append("      unit %s, layer %s" % (r["unit"], c["layer"]))
        for f in c["flows"]:
            v = "VOID" if f["value"] is None else "%.4g" % f["value"]
            line = "      %-3s %10s  %-30s %-9s %s" % (f["way"], v, f["id"], f["tag"], f["route"])
            out.append(line.rstrip() + sym.get("%s:%s" % (r["id"], f["id"]), ""))
        s = r["store_change"]
        out.append("      store %8s  %-30s %-9s %s" % ("VOID" if s is None else "%+.4g" % s, "change in what is held",
                                                     c["store"]["tag"].split()[0], c["store"]["route"]) + sym.get(r["id"] + ":store", ""))
        for w in [c.get("warning")] + [f.get("warning") for f in c["flows"]]:
            if w:
                out.append("      note: " + w)
        if r["gap"] is not None:
            out.append("      gap %+.4g = %+.2f%% of turnover %.4g, line %.0f%%" % (
                r["gap"], 100 * r["gap_fraction"], r["turnover"], 100 * r["tolerance"]))
        else:
            named = [v + sym.get("%s:%s" % (r["id"], v), "").replace("  <- ", " = ") for v in r["void"]]
            out.append("      no verdict: VOID at %s; not placed so far %.4g" % (", ".join(named), r["not_placed"]) + sym.get(r["id"] + ":not_placed", ""))
        out.append("")
    for s in res["seams"]:
        out.append("%s  %-10s %s" % (s["id"], s["state"], " / ".join(s["between"])))
        a, b = ["VOID" if x is None else "%.5g" % x for x in (s["a"], s["b"])]
        mark = "".join(v for k, v in sym.items() if k.startswith(s["id"] + ":"))
        out.append("      a %s  b %s  %s%s" % (a, b, s["unit"],
                   "   (different years: a lead, not a finding)" if s.get("same_window") is False else "") + mark)
    out.append("")
    for t in res["reattach"]:
        out.append("FLAG %s (%s)" % (t["cell"], t["why"]))
        out.append("      leaning on it, kept in place: %s" % (", ".join(t["leaning_on_it"]) or "none"))
        for d in t["look_down_at"]:
            out.append("      look down at: %s" % d)
    return "\n".join(out)


def load(path=None):
    with open(path or os.path.join(HERE, "web.json"), encoding="utf-8") as fh:
        return json.load(fh)


if __name__ == "__main__":
    import gaps as gaps_module             # here and not above: gaps.py reads this file
    WEB, GAPS = load(), gaps_module.load()
    RES = run(WEB)
    gaps_module.check(WEB, RES, GAPS)
    if "--json" in sys.argv[1:]:
        print(json.dumps(dict(RES, gaps=GAPS), indent=1))
    else:
        print(report(WEB, RES, GAPS) + "\n\n" + gaps_module.report(GAPS, RES))
