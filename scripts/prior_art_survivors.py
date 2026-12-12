#!/usr/bin/env python3
"""Credit table for the Stage B survivors: archive-scan hits (scripts/archive_scan.py output) mapped to the people
and records they come from, plus the VSX and SIMBAD entries from the Stage C catalogue run.
usage: prior_art_survivors.py HITS.csv CATALOGS.csv REVIEW.csv OUT.csv"""
import re, sys
import pandas as pd
hits, cats, rev, out = sys.argv[1:5]
LAB = [(r"frostbyrne|zenodo_24943347", "Frostbyrne, Gaia DR4 Fading Stars (Zenodo 24943347 / GitHub)"),
       (r"zenodo_25029512", "Patel 2026 (Zenodo 25029512)"),
       (r"zenodo_25093655", "Chawla 2026 (Zenodo 25093655)"),
       (r"zenodo_24761297", "Bulutoglulari 2026 (Zenodo 24761297)"),
       (r"zenodo_25015554", "Jimenez Alba 2026 (Zenodo 25015554)"),
       (r"zenodo_25037381|Ryze-ai", "Xu / Ryze-ai 2026 (Zenodo 25037381)"),
       (r"belzedar", "Belzedar94/gaia-dr4-728670102601913728 (GitHub)"),
       (r"mathur/25104243", "Mathur 2026 (Zenodo 25104243)"),
       (r"mathur/25104247", "Mathur 2026 (Zenodo 25104247)"),
       (r"mathur/25107130", "Mathur 2026 (Zenodo 25107130)"),
       (r"skydex", "Skydex (macrogrants/skydex)"),
       (r"^JoHantgen2026", "JoHantgen et al. 2026"), (r"^Tzanidakis", "Tzanidakis et al. 2025"),
       (r"^Petz", "Petz & Kochanek 2025"), (r"^Hu2026", "Hu et al. 2026"),
       (r"cache/gh/([^/!]+)", None)]
def label(src):
    for pat, lab in LAB:
        m = re.search(pat, src, re.I)
        if m: return lab or f"GitHub {m.group(1).replace('_', '/', 1)}"
    return "other: " + src.split("!")[0]
h = pd.read_csv(hits); h["credit"] = h.source.map(label)
g = h.groupby("star_id").agg(archive_credits=("credit", lambda x: "; ".join(sorted(set(x)))),
                             match_kinds=("kind", lambda x: ";".join(sorted(set(x)))), n_matches=("kind", "size"))
c = pd.read_csv(cats).set_index("star_id")
r = pd.read_csv(rev).set_index("star_id")
o = pd.DataFrame(index=r.index)
o["vsx"] = c["VSX"].where(c["VSX"].astype(str).str.startswith("HIT"), "")
o["simbad"] = r["simbad_main"].fillna("") + " " + r["simbad_otype"].fillna("")
o = o.join(g).fillna({"archive_credits": "", "match_kinds": "", "n_matches": 0})
o.to_csv(out); print(o[o.archive_credits != ""][["archive_credits"]].to_string())
