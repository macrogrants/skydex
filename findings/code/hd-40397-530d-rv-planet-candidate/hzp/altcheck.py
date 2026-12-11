"""Second method (PREREG 'vetted'): blind re-search of a star with an independent RV reduction of the same spectra.

HARPS: DRS CCF velocities (RVBank v2 RVdrsnzp) instead of SERVAL (DRVmlcnzp).
HIRES: California Legacy Survey reduction instead of Teklu 2025 (where the star is in the CLS).
APF / Lick: CLS (only reduction). CARMENES: left out (CCF RVs lack the NZP correction).
The candidate counts as independently recovered if the blind search of the alternative data keeps a signal within 2 %.
"""
import json
import sys

import numpy as np
import pandas as pd

from .data import HARPS_FIBRE, RAW, ROOT, clean_and_bin, gaia_nearby, read_psv, resolve, to_data
from .search import search_data

_cache = {}


def _tables():
    if _cache:
        return _cache
    g = gaia_nearby()
    h = read_psv(RAW / "rvbank2_rv.psv")
    tg = h.groupby("Target")[["RAJ2000", "DEJ2000"]].median()
    idx = resolve(tg.index, tg.RAJ2000, tg.DEJ2000, g)
    sid = dict(zip(tg.index, [int(g.source_id.iloc[i]) if i >= 0 else -1 for i in idx]))
    h["sid"] = h.Target.map(lambda n: sid.get(n, -1)).astype(np.int64)
    cs = read_psv(RAW / "cls_stars.tsv")
    idx = resolve(cs.SimbadName if "SimbadName" in cs else cs.CPS, cs._RA, cs._DE, g)
    csid = dict(zip(cs.CPS, [int(g.source_id.iloc[i]) if i >= 0 else -1 for i in idx]))
    c = read_psv(RAW / "cls_rv.tsv")
    c["sid"] = c.CPS.map(lambda n: csid.get(n, -1)).astype(np.int64)
    _cache.update(h=h, c=c)
    return _cache


def alt_points(sid):
    T = _tables()
    h = T["h"][(T["h"].sid == sid) & np.isfinite(T["h"].RVdrsnzp) & np.isfinite(T["h"].e_RVdrsnzp)]
    h = h[h.Flag.fillna(0) == 0]
    parts = [pd.DataFrame(dict(name=h.Target, bjd=h.BJD, rv=h.RVdrsnzp, err=h.e_RVdrsnzp,
                               inst=np.where(h.BJD < HARPS_FIBRE, "HARPS-pre", "HARPS-post")))]
    c = T["c"][(T["c"].sid == sid) & np.isfinite(T["c"].RVel)]
    instmap = {"j": "HIRES-post", "k": "HIRES-pre", "apf": "APF", "lick": "Lick"}
    parts.append(pd.DataFrame(dict(name=c.CPS, bjd=c.BJD, rv=c.RVel, err=c.e_RVel, inst=c.Inst.str.strip().map(instmap))))
    df = pd.concat(parts, ignore_index=True)
    df = df[df.err > 0]
    return df


def check(sid, P):
    df = alt_points(sid)
    if len(df) < 30:
        return dict(sid=sid, P=P, status="too few alternative RVs", n=len(df))
    b = clean_and_bin(df)
    d = to_data(b)
    r = search_data(d)
    found = [p["P"] for p in r["planets"]]
    hit = [x for x in found if abs(x - P) / P < 0.02]
    out = dict(sid=sid, P=P, n=len(d.t), insts=d.names, found=found, recovered=bool(hit),
               signals=[(s["P_peak"], s["fap"], s["kept"]) for s in r["signals"]])
    if hit:
        k = found.index(hit[0])
        out["K_alt"] = r["planets"][k]["K"]
    return out


if __name__ == "__main__":
    rows = []
    for a in sys.argv[1:]:
        sid, P = a.split(":")
        rows.append(check(int(sid), float(P)))
        print(json.dumps(rows[-1], default=float), flush=True)
    (ROOT / "altcheck.json").write_text(json.dumps(rows, indent=1, default=float))
