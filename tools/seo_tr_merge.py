#!/usr/bin/env python3
"""Merge tools/seo_tr_<lang>.py into tools/seo_i18n.json (page titles and intros for the guide pages).
Keys are the English strings with numbers replaced by {0},{1}... (see TT() in make_seo.py).
The "All {0} GTA 6 <X> Locations" titles are built from the translated keyword with each language's PAT."""
import json, os, re, runpy, sys

HERE = os.path.dirname(os.path.abspath(__file__))
KEYS = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "/tmp/seo_keys.json", encoding="utf-8"))
OUT = os.path.join(HERE, "seo_i18n.json")
res = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
ph = lambda s: sorted(re.findall(r"\{\d\}", s))
bad = 0
for L in ("es", "de", "fr", "pt"):
    f = os.path.join(HERE, "seo_tr_%s.py" % L)
    if not os.path.exists(f):
        continue
    m = runpy.run_path(f)
    T, PAT, SPECIAL = m["T"], m["PAT"], m.get("SPECIAL", {})
    d = res.setdefault(L, {})
    for i, k in enumerate(KEYS):
        v = T.get(i) or SPECIAL.get(i)
        if v is None:
            mm = re.match(r"All \{0\} GTA 6 (.+)$", k)
            if mm and mm.group(1) in KEYS and KEYS.index(mm.group(1)) in T:
                v = PAT.replace("{kw}", T[KEYS.index(mm.group(1))])
        if v is None:
            print(L, "MISSING", i, k); bad += 1; continue
        if ph(v) != ph(k):
            print(L, "PLACEHOLDER MISMATCH", i, k, "=>", v); bad += 1; continue
        d[k] = v
json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True)
print("ok" if not bad else "problems: %d" % bad, {L: len(v) for L, v in res.items()})
