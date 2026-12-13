"""Cutouts of every L3 visit coadd that holds each Track B position (88 arcsec square, 0.055 arcsec pixels).

For each target and each program that imaged it: locate the sky cell (cells.py), list the visit coadds on that
cell, check each coadd's association file (vparity -1 and the predicted tangent-point pixel; the mirrored older
build is skipped), keep those with at least one member exposure whose detector outline holds the position, and read
the rows of the 'data' array by HTTP range requests (the high-redshift agent's photlib.cutout, imported read-only;
its cache directory is redirected to work/grb/chain).  Units: nJy per pixel, sky not subtracted.
Inputs : work/grb/trackB_targets.csv (or another target table given as argv[1], with columns grb/name, ra, dec)
Outputs: work/grb/cut/<name>/<visit>_<filter>_<cell>.npz, work/grb/cut/<name>/index.csv
Run    : sh code/grb/gate.sh .venv/bin/python code/grb/11_fetch_cutouts.py [targets.csv] [name ...]
"""
import os, sys, re, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cells import *
sys.path.insert(0, os.path.join(ROOT, "code/highz"))
import photlib
photlib.CHAIN_DIR = os.path.join(W, "chain")
HALF = 800
tf = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].endswith(".csv") else os.path.join(W, "trackB_targets.csv")
only = [a for a in sys.argv[1:] if not a.endswith(".csv")]
T = pd.read_csv(tf, dtype=str); T["name"] = T["grb"] if "grb" in T else T["name"]
F = Footprint(imaging_only=True); E = F.e; exi = {x: n for n, x in enumerate(E.exp.values)}
for t in T.itertuples():
    if only and t.name not in only: continue
    ra, dec = float(t.ra), float(t.dec); od = os.path.join(W, "cut", t.name); os.makedirs(od, exist_ok=True)
    cv = F.cover(ra, dec, margin=-3.0); cov = {(E.exp.values[n], k): d for n, k, d in cv}       # exposures whose outline holds (or nearly holds) the position
    progs = sorted(set(int(E.prog.values[n]) for n, k, d in cv)); rows = []
    for p in progs:
        for c in locate(p, ra, dec):
            for key in c["keys"]:
                m = PAT.search(key); filt = m.group(4); visit = re.search(r"_v(\d+)_", key).group(1)
                try: a = asn(key)
                except Exception as e:
                    rows.append(dict(key=key, status="asn failed " + repr(e)[:60])); continue
                w = a["skycell_wcs_info"]
                if w.get("vparity") != -1 or abs(w["x0_projection"] - c["x0"]) > 1 or abs(w["y0_projection"] - c["y0"]) > 1:
                    rows.append(dict(key=key, status="other build (vparity %s)" % w.get("vparity"))); continue
                mem = [x["expname"] for pr in a["products"] for x in pr["members"]]
                hit = [x for x in mem if (x[:25], int(x[29:31])) in cov]
                mj = [E.mjd_mid.values[exi[x[:25]]] for x in mem if x[:25] in exi]; ex = [E.exptime.values[exi[x[:25]]] for x in hit if x[:25] in exi]
                rec = dict(key=key, prog=p, cell=c["cell"], visit=visit, filt=filt, x=c["x"], y=c["y"], n_members=len(mem), n_members_on_position=len(hit), exptime_on_position=float(np.sum(ex)),
                           mjd_mean=float(np.mean(mj)) if mj else np.nan, x0p=c["x0"], y0p=c["y0"], rac=c["rac"], decc=c["decc"], code_version=a.get("code_version"))
                if not hit:
                    rec["status"] = "no member exposure on the position"; rows.append(rec); continue
                f = os.path.join(od, "%s_%s_%s.npz" % (visit, filt, c["cell"]))
                if not os.path.exists(f):
                    try:
                        cut, cx0, cy0 = photlib.cutout(key, c["x"], c["y"], HALF)
                        np.savez_compressed(f, data=cut, x0=cx0, y0=cy0)
                    except Exception as e:
                        rec["status"] = "cutout failed " + repr(e)[:80]; rows.append(rec); continue
                rec["status"] = "ok"; rec["file"] = os.path.basename(f); rows.append(rec)
                print(t.name, visit, filt, c["cell"], "members", len(mem), "on position", len(hit), flush=True)
    D = pd.DataFrame(rows); D.to_csv(os.path.join(od, "index.csv"), index=False)
    print("==", t.name, "programs", progs, "coadds:", D.status.value_counts().to_dict() if len(D) else "none", flush=True)
