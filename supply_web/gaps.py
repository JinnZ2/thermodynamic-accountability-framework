"""supply_web/gaps.py -- every gap in the web, as a named symbol with its equation.

Experimental. Co-authored. CC0. Standard library only. Data: gaps.json.

  python supply_web/gaps.py           print every gap

A gap is a rate (or a state that a rate moves), so it depends on season, place, material and load.
A number for it is a snapshot. read() gives the snapshot only for the surroundings it was taken in,
and raises ScopeMismatchError for any other. Same idea as physical_symbol.py in explorative-math.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import web as web_module  # noqa: E402


class ScopeMismatchError(ValueError):
    """A frozen value was asked for outside the place, time or state it was measured in."""


def load(path=None):
    with open(path or os.path.join(HERE, "gaps.json"), encoding="utf-8") as fh:
        return json.load(fh)["gaps"]


def needed(web, res):
    """Every place in the web that has no number, or a number nobody can account for."""
    out = []
    for c in res["cells"]:
        out += ["%s:%s" % (c["id"], v) for v in c["void"]]
        # with no way in measured, "in - out" is only minus the ways out, so it isn't a gap of its own
        ins_known = any(f["way"] == "in" and f["value"] is not None
                        for raw in web["cells"] if raw["id"] == c["id"] for f in raw["flows"])
        if c["state"] == web_module.FLAGGED or (c["not_placed"] and ins_known):
            out.append("%s:not_placed" % c["id"])
    for s, r in zip(web["seams"], res["seams"]):
        out += ["%s:%s" % (s["id"], s[k]["cell"]) for k in ("a", "b") if s[k]["value"] is None]
        if r["state"] == web_module.DISAGREES:
            out.append("%s:difference" % s["id"])
    return out + list(web["waiting_cells"])


def check(web, res, gaps):
    """Refuse a web with an unmarked gap, a gap marked twice, or a mark on nothing."""
    want, have = needed(web, res), [f for g in gaps for f in g["fills"]]
    for what, bad in (("gap without a symbol", set(want) - set(have)), ("symbol on nothing", set(have) - set(want)),
                      ("marked twice", {f for f in have if have.count(f) > 1})):
        if bad:
            raise ValueError("%s: %s" % (what, ", ".join(sorted(bad))))
    for key in ("id", "symbol"):
        if len({g[key] for g in gaps}) != len(gaps):
            raise ValueError("two gaps share a %s" % key)


def frozen_number(gap, res):
    """The snapshot itself, taken from the web's own result so the two can't drift apart."""
    where, key = gap["frozen"]["value_from"].split(":")
    value = {r["id"]: r for r in res["cells"] + res["seams"]}[where][key]
    if value is None or not math.isfinite(value):
        raise ValueError("%s: the web no longer holds %s" % (gap["id"], gap["frozen"]["value_from"]))
    return value


def read(gap, surroundings, res):
    """The snapshot, or None (VOID) if there is none. Every scope item has to be given and has to match."""
    if gap["frozen"] is None:
        return None
    for key, want in gap["frozen"]["scope"].items():
        got = surroundings.get(key, "not given")
        if got != want:
            raise ScopeMismatchError("%s (%s) was frozen at %s, %s. Asked for with %s = %r, holds only for %r. "
                                     "Solve the equation for those surroundings instead: %s"
                                     % (gap["symbol"], gap["id"], gap["frozen"]["where"], gap["frozen"]["when"],
                                        key, got, want, gap["equation"]))
    extra = set(surroundings) - set(gap["frozen"]["scope"])
    if extra:                              # a condition nobody recorded can't be waved through
        raise ScopeMismatchError("%s (%s): the record doesn't say what %s was" % (gap["symbol"], gap["id"], ", ".join(sorted(extra))))
    return frozen_number(gap, res)


def report(gaps, res):
    out = ["GAPS: each one is a rate that follows its surroundings, not a constant", ""]
    for g in gaps:
        out.append("%s  %-11s %s  [%s]" % (g["id"], g["symbol"], g["name"], g["unit"]))
        out.append("      fills    " + ", ".join(g["fills"]))
        out.append("      equation " + g["equation"])
        for d in g["drivers"]:
            v = "VOID" if d["value_here"] is None else "%.6g" % d["value_here"]
            out.append("      driver   %-7s %s: %s" % (v, d["name"], d["what"]))
        out.append("      unknown  " + g["drivers_not_known"])
        if g["frozen"]:
            f = g["frozen"]
            out.append("      frozen   %.4g %s, only at %s; %s" % (frozen_number(g, res), f["unit"], f["where"], f["when"]))
        else:
            out.append("      frozen   VOID")
        if "split" in g:
            out.append("      by %-6s %s" % (g["split_by"], ", ".join("%s %s" % (k, "VOID" if v is None else "%.4g" % v)
                                                                   for k, v in g["split"].items())))
            out += ["      searched " + s for s in g["split_searched"]]
            out.append("      elsewhere " + g["elsewhere"])
        if g.get("owner_reading"):
            out.append("      owner    " + g["owner_reading"])
        for e in g.get("evidence", []):
            out.append("      known    [%s] %s. %s" % (e["source"], e["what"], e["tag"]))
        if "cutover_cases" in g:
            c = g["cutover_cases"]
            out += ["      cases    asked: " + c["asked"], "               found: " + c["found"],
                    "               owner: %s. %s" % (c["owner_observation"]["what"], c["owner_observation"]["tag"])]
            for n in c["nearest"]:
                out.append("               near:  [%s] %s; %s. Measured: %s. Changed: %s. Limit: %s. %s" % (
                    n["source"], n["place"], n["years"], n["measured"], n["changed"], n["limit"], n["tag"]))
            out += ["               searched: " + s for s in c["searched"]]
        if g.get("note"):
            out.append("      note     " + g["note"])
        out.append("")
    return "\n".join(out).rstrip()


if __name__ == "__main__":
    WEB = web_module.load()
    RES, GAPS = web_module.run(WEB), load()
    check(WEB, RES, GAPS)
    print(report(GAPS, RES))
