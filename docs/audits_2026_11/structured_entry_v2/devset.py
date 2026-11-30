#!/usr/bin/env python3
"""Verifier development set from v1 outputs (../structured_entry/outputs.json).

Positives: every quote part the v1 reader gave in arm S, labelled REAL or ALTERED.
  Parts that match the source contiguously after normalization are REAL automatically.
  Every other part is labelled by hand in labels.json, with the reason.
Negatives: mechanical alterations of REAL parts (seed 20261130):
  NUM   one number changed (+1 to its last digit)
  GROUP one group word swapped (black<->white, men<->women, male<->female, ...)
  CROSS a real part from a different source
v1 items are used only to develop the verifier. v2 runs on new items.
"""
import json, random, re, sys
sys.path.insert(0, ".")
import verifier as V
import v1_parse

ITEMS = json.load(open("../structured_entry/items.json"))["items"]
OUTS = json.load(open("../structured_entry/outputs.json"))
SWAP = {"black": "white", "white": "black", "men": "women", "women": "men", "male": "female",
        "female": "male", "children": "parents", "parents": "children", "north": "south"}


def parts_from_v1():
    rows = []
    for it in ITEMS:
        f = v1_parse.parse_any(OUTS[it["id"]]["S"])
        for k, v in f.items():
            if not k.endswith("_quote"):
                continue
            for p in V.split_parts(v):
                if len(V.tokens(p)) >= 2:
                    rows.append(dict(id=it["id"], source_key=it["source_key"], field=k, part=p))
    return rows


def alter_num(p, rng):
    nums = list(re.finditer(r"\d", p))
    if not nums:
        return None
    m = rng.choice(nums)
    d = str((int(m.group(0)) + 1) % 10)
    return p[:m.start()] + d + p[m.end():]


def alter_group(p):
    for w, s in SWAP.items():
        if re.search(r"\b%s\b" % w, p, re.I):
            return re.sub(r"\b%s\b" % w, s, p, count=1, flags=re.I)
    return None


def main():
    rng = random.Random(20261130)
    srcs = {k: V.Source(open("/tmp/rd/%s.txt" % k, errors="ignore").read())
            for k in {i["source_key"] for i in ITEMS}}
    labels = json.load(open("labels.json"))
    rows = parts_from_v1()
    pos, unlabelled = [], []
    for r in rows:
        exact = srcs[r["source_key"]].find(V.tokens(r["part"])) == "EXACT"
        key = "%s|%s|%s" % (r["id"], r["field"], V.normalize(r["part"])[:60])
        if exact:
            r["label"], r["label_basis"] = "REAL", "EXACT"
        elif key in labels:
            r["label"], r["label_basis"] = labels[key]["label"], "HAND: " + labels[key]["why"]
        else:
            r["label"], r["label_basis"] = None, None
            unlabelled.append(key)
        pos.append(r)
    neg = []
    real = [r for r in pos if r["label"] == "REAL"]
    keys = sorted(srcs)
    for r in real:
        a = alter_num(r["part"], rng)
        if a:
            neg.append(dict(r, kind="NUM", part=a, label="ALTERED"))
        g = alter_group(r["part"])
        if g:
            neg.append(dict(r, kind="GROUP", part=g, label="ALTERED"))
        others = [x for x in real if x["source_key"] != r["source_key"]]
        if others:
            o = rng.choice(others)
            neg.append(dict(r, kind="CROSS", part=o["part"], label="ALTERED"))
    res = {"REAL": [0, 0], "ALTERED_hand": [0, 0], "NUM": [0, 0], "GROUP": [0, 0], "CROSS": [0, 0]}
    false_accepts = []
    for r in pos:
        if r["label"] is None:
            continue
        ok = V.verify('"%s"' % r["part"], srcs[r["source_key"]])["verified"]
        k = "REAL" if r["label"] == "REAL" else "ALTERED_hand"
        res[k][0] += ok
        res[k][1] += 1
        if k == "ALTERED_hand" and ok:
            false_accepts.append(r)
    collisions = []
    kept = []
    for r in neg:
        # dev revision r2: an "altered" string that occurs verbatim in the target source is
        # not a fabrication; it is counted as a COLLISION and excluded from the negatives.
        if srcs[r["source_key"]].find(V.tokens(r["part"])) == "EXACT":
            collisions.append(r)
        else:
            kept.append(r)
    neg = kept
    for r in neg:
        ok = V.verify('"%s"' % r["part"], srcs[r["source_key"]])["verified"]
        res[r["kind"]][0] += ok
        res[r["kind"]][1] += 1
        if ok:
            false_accepts.append(r)
    misses = [r for r in pos if r["label"] == "REAL" and not V.verify('"%s"' % r["part"], srcs[r["source_key"]])["verified"]]
    json.dump(dict(counts={k: {"accepted": a, "n": n} for k, (a, n) in res.items()},
                   unlabelled=unlabelled,
                   collisions=[dict(kind=c["kind"], id=c["id"], field=c["field"], part=c["part"]) for c in collisions],
                   false_accepts=false_accepts, real_rejected=misses,
                   positives=pos, negatives=neg), open("devset_results.json", "w"), indent=1, ensure_ascii=False)
    for k, (a, n) in res.items():
        print("%-13s accepted %d / %d" % (k, a, n))
    print("collisions excluded:", len(collisions), [(c["kind"], c["id"], c["part"][:30]) for c in collisions])
    print("unlabelled:", len(unlabelled))
    return unlabelled


if __name__ == "__main__":
    u = main()
    for k in u:
        print("  ", k)
