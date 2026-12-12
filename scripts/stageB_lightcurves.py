#!/usr/bin/env python3
"""Stage B (FREEZE.txt): fetch ZTF DR light curves (IRSA service, all fields/oids within 1.5")
for each Stage-A two-band star and apply the frozen sustained-fade criteria.

usage: stageB_lightcurves.py INPUT.csv OUTPUT.csv   (INPUT needs columns star_id, ra, dec)
"""
import io, os, sys, time
import numpy as np, pandas as pd, requests
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "_work", "lc_cache")  # created when first written
URL = "https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves"
DIP, BASE_TOL, MIN_PTS, MIN_NIGHTS, MIN_DUR, OVERLAP = 1.0, 0.3, 3, 2, 10.0, 30.0
SIG_MAX, BRIGHT_FRAC_MAX = 0.10, 0.02
_sess = requests.Session(); _sess.headers["User-Agent"] = "deep-dimmers-ground/0.1 (open science)"


def fetch(star_id, ra, dec, radius_deg=1.5 / 3600):
    p = os.path.join(CACHE, f"{star_id}.csv")
    if os.path.exists(p) and os.path.getsize(p) > 0:
        return pd.read_csv(p)
    for att in range(5):
        try:
            r = _sess.get(URL, params={"POS": f"CIRCLE {ra:.6f} {dec:.6f} {radius_deg:.6f}",
                                       "BANDNAME": "g,r,i", "FORMAT": "csv"}, timeout=120)
            if r.status_code == 200 and r.text.startswith("oid"):
                open(p, "w").write(r.text)
                return pd.read_csv(io.StringIO(r.text))
        except Exception:
            pass
        time.sleep(3 * (att + 1))
    return None


def band_eval(d):
    """d: one band, catflags==0. Returns dict with frozen metrics."""
    d = d.sort_values("mjd")
    m, t = d["mag"].to_numpy(), d["mjd"].to_numpy()
    out = {"n": len(m)}
    if len(m) < 10:
        out.update(pass_band=False, reason="n<10"); return out
    base = float(np.median(m))
    near = m[np.abs(m - base) < 0.5]
    sig = float(1.4826 * np.median(np.abs(near - np.median(near)))) if len(near) else np.nan
    bright_frac = float(np.mean(m < base - 0.5))
    is_dip, is_base = m >= base + DIP, np.abs(m - base) < BASE_TOL
    eps, cur = [], []
    for i in range(len(m)):
        if is_dip[i]:
            cur.append(i)
        elif is_base[i] and cur:
            eps.append((cur, i)); cur = []
    if cur:
        eps.append((cur, None))
    best = None
    for idx, nxt in eps:
        tt = t[idx]; nights = len(np.unique(np.floor(tt)))
        e = dict(start=float(tt.min()), end=float(tt.max()), dur=float(tt.max() - tt.min()),
                 npts=len(idx), nights=nights, depth=float(m[idx].max() - base),
                 med_depth=float(np.median(m[idx]) - base), recovered=nxt is not None)
        e["ok"] = e["npts"] >= MIN_PTS and nights >= MIN_NIGHTS and e["dur"] >= MIN_DUR
        if best is None or (e["ok"], e["dur"]) > (best["ok"], best["dur"]):
            best = e
    out.update(base=base, sig_base=sig, bright_frac=bright_frac, n_dip=int(is_dip.sum()),
               n_episodes=len(eps), tmin=float(t.min()), tmax=float(t.max()),
               ok_episodes=[(e0, e1) for e0, e1 in []])
    ok_eps = []
    for idx, nxt in eps:
        tt = t[idx]
        if len(idx) >= MIN_PTS and len(np.unique(np.floor(tt))) >= MIN_NIGHTS and tt.max() - tt.min() >= MIN_DUR:
            ok_eps.append((float(tt.min()), float(tt.max())))
    out["ok_episodes"] = ok_eps
    if best:
        out.update({f"ep_{k}": v for k, v in best.items() if k != "ok"})
    out["stable"] = bool(sig <= SIG_MAX and bright_frac <= BRIGHT_FRAC_MAX)
    # DEVIATIONS.md D2 (relaxed tier): noise-aware baseline limit
    e_near = d["magerr"].to_numpy()[np.abs(m - base) < 0.5]
    out["magerr_base"] = float(np.median(e_near)) if len(e_near) else np.nan
    out["stable_relaxed"] = bool(sig <= max(SIG_MAX, 2 * out["magerr_base"]) and bright_frac <= BRIGHT_FRAC_MAX)
    out["pass_band"] = bool(ok_eps)
    return out


def evaluate(lc):
    lc = lc[(lc["catflags"] == 0) & lc["mag"].notna()]
    res = {}
    for b in ("zg", "zr", "zi"):
        res[b] = band_eval(lc[lc["filtercode"] == b])
    g, r = res["zg"], res["zr"]
    overlap = False
    if g.get("pass_band") and r.get("pass_band"):
        for a0, a1 in g["ok_episodes"]:
            for b0, b1 in r["ok_episodes"]:
                if a0 - OVERLAP <= b1 and b0 - OVERLAP <= a1:
                    overlap = True
    flat = {}
    for b, e in res.items():
        for k, v in e.items():
            if k != "ok_episodes":
                flat[f"{b}_{k}"] = v
        flat[f"{b}_n_ok_ep"] = len(e.get("ok_episodes", []))
    flat["pass_dip_2band"] = overlap
    flat["pass_stageB"] = bool(overlap and g.get("stable") and r.get("stable"))
    # DEVIATIONS.md D2 (relaxed tier): each of zg and zr has a qualifying episode (any time)
    flat["pass_dip_2band_relaxed"] = bool(g.get("pass_band") and r.get("pass_band"))
    flat["pass_stageB_relaxed"] = bool(flat["pass_dip_2band_relaxed"] and g.get("stable_relaxed") and r.get("stable_relaxed"))
    flat["n_oid"] = lc["oid"].nunique()
    flat["n_fieldccdq"] = lc.groupby(["field", "ccdid", "qid"]).ngroups if len(lc) else 0
    return flat


def run_one(row):
    lc = fetch(row.star_id, row.ra, row.dec)
    if lc is None:
        return {"star_id": row.star_id, "fetch": "FAIL"}
    out = {"star_id": row.star_id, "ra": row.ra, "dec": row.dec, "fetch": "OK", "n_rows": len(lc)}
    if len(lc):
        out.update(evaluate(lc))
    return out


WITH_ERR = os.environ.get("WITH_ERR", "0") == "1"
SUFFIX = "_err" if WITH_ERR else ""


def run_partition(path, sub):
    import lc_s3
    out = []
    todo = []
    for r in sub.itertuples():
        p = os.path.join(CACHE, f"{r.star_id}{SUFFIX}.parquet")
        if os.path.exists(p):
            lc = pd.read_parquet(p)
            o = {"star_id": r.star_id, "ra": r.ra, "dec": r.dec, "fetch": "OK", "n_rows": len(lc)}
            if len(lc): o.update(evaluate(lc))
            out.append(o)
        else:
            todo.append((r.star_id, r.ra, r.dec))
    if todo:
        for att in range(4):
            try:
                got = lc_s3.fetch_group(path, todo, with_err=WITH_ERR); break
            except Exception as e:
                got = None; time.sleep(5 * (att + 1))
        for sid, ra, dec in todo:
            if got is None:
                out.append({"star_id": sid, "ra": ra, "dec": dec, "fetch": "FAIL"}); continue
            lc = got[sid]
            os.makedirs(CACHE, exist_ok=True); lc.to_parquet(os.path.join(CACHE, f"{sid}{SUFFIX}.parquet"))
            o = {"star_id": sid, "ra": ra, "dec": dec, "fetch": "OK", "n_rows": len(lc)}
            if len(lc): o.update(evaluate(lc))
            out.append(o)
    return out


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import lc_s3
    inp, outp = sys.argv[1], sys.argv[2]
    df = pd.read_csv(inp)
    df["part"] = [lc_s3.part_for(lc_s3.hp29(r.ra, r.dec)) for r in df.itertuples()]
    groups = list(df.groupby("part"))
    print(len(df), "stars in", len(groups), "partitions", flush=True)
    rows = []
    with ThreadPoolExecutor(int(os.environ.get("NTHREAD", 8))) as ex:
        futs = [ex.submit(run_partition, p, g) for p, g in groups]
        for k, f in enumerate(as_completed(futs)):
            rows.extend(f.result())
            if k % 20 == 0:
                print(k, len(groups), len(rows), flush=True); pd.DataFrame(rows).to_csv(outp + ".partial", index=False)
    pd.DataFrame(rows).to_csv(outp, index=False)
    print("done", len(rows))
