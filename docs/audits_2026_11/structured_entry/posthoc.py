#!/usr/bin/env python3
"""POST-HOC analysis (written after seeing outputs; NOT used for the decision).
1) Table-aware parser: the reader returned some S forms as markdown tables, which the
   registered parser (score.parse_s) reads as zero fields.
2) For each unverified quote, the best 5-word shingle coverage, to separate
   "quote not in source" from "quote in source but verifier missed it".
"""
import json, re, sys
import score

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

def coverage(q, src):
    w = score.norm(q).strip(" \"'.").split()
    if len(w) < 5:
        return None
    sh = [" ".join(w[i:i + 5]) for i in range(len(w) - 4)]
    return round(sum(s in src for s in sh) / len(sh), 2)

items = json.load(open("items.json"))["items"]
outs = json.load(open("outputs.json"))
rows, unv = [], []
for it in items:
    src = score.norm(open("/tmp/rd/%s.txt" % it["source_key"], errors="ignore").read())
    f = parse_any(outs[it["id"]]["S"])
    ver = []
    for k in score.FIELDS:
        v, q = f.get(k, ""), f.get(k + "_quote", "")
        if not v or score.norm(v).startswith("not stated"):
            continue
        if score.verifies(q, src):
            ver.append(v + " " + q)
        else:
            unv.append(dict(id=it["id"], field=k, shingle_coverage=coverage(q, src), quote=q[:200]))
    rows.append(dict(id=it["id"], role=it["role"], S_posthoc=score.score_text(" ".join(ver), it), fields=len(f)))
json.dump(dict(note="POST-HOC; not used for the decision", rows=rows, unverified=unv),
          open("posthoc_results.json", "w"), indent=1, ensure_ascii=False)
for r in rows: print(r)
print()
for u in unv: print(u["id"], u["field"], u["shingle_coverage"], "|", u["quote"][:120])

# 3) Split multi-part quotes ("A" and "B"; bullets; "/") and recheck each part.
def parts(q):
    q = re.sub(r"^[\s>\-\*]+", "", q, flags=re.M)
    ps = re.findall(r"[\u201c\"]([^\u201d\"]{8,})[\u201d\"]", q) or [q]
    return [p.strip() for p in ps if p.strip()]

split_rows = []
for u in unv:
    it = next(i for i in items if i["id"] == u["id"])
    src = score.norm(open("/tmp/rd/%s.txt" % it["source_key"], errors="ignore").read())
    full = parse_any(outs[u["id"]]["S"]).get(u["field"] + "_quote", "")
    ps = parts(full)
    ok = [score.verifies(p, src) or (len(score.norm(p).split()) < 5 and score.norm(p).strip(" .") in src) for p in ps]
    split_rows.append(dict(id=u["id"], field=u["field"], parts=len(ps), parts_verified=sum(ok),
                           unverified_parts=[p[:150] for p, k in zip(ps, ok) if not k]))
d = json.load(open("posthoc_results.json")); d["split_recheck"] = split_rows
json.dump(d, open("posthoc_results.json", "w"), indent=1, ensure_ascii=False)
print()
for r in split_rows: print(r["id"], r["field"], "%d/%d" % (r["parts_verified"], r["parts"]), r["unverified_parts"][:2])
