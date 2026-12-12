"""Field C step 12: band test on the first epoch (rules A11). PS1 DR2 stack positions per band (g, r, i, z, y; each with
its own epoch) are fetched for a list of objects with their neighbours inside 72", tied band by band to the mean-position frame
with those neighbours (the stack catalogue frame is offset from it by up to 0.2"), and differenced
with the Roman position band by band.
usage: 49_kepler_band.py <list.csv with idx> <out_prefix> [nthreads=4]
out: <out_prefix>_stack.csv (raw rows), <out_prefix>_band.csv (per object: per-band motions, verdict)"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *
import io
from concurrent.futures import ThreadPoolExecutor
OUT = W + "/" + os.environ.get("PM_FIELD", "kepler1087")
Lst = pd.read_csv(sys.argv[1]); pre = sys.argv[2]; nth = min(4, int(sys.argv[3])) if len(sys.argv) > 3 else 4
S = pd.read_parquet(OUT + "/sel_all.parquet").set_index("idx").loc[Lst.idx.values].reset_index()
URL = "https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/stack.csv"
COLS = "objID,raMean,decMean,primaryDetection,bestDetection," + ",".join("%sra,%sdec,%sraErr,%sdecErr,%sEpoch,%sPSFMag,%sPSFMagErr" % ((b,) * 7) for b in "grizy")
def one(r):
    for a in range(3):
        try:
            q = requests.get(URL, params={"ra": "%.6f" % r.raMean, "dec": "%.6f" % r.decMean, "radius": "0.02", "nDetections.gte": "5", "columns": "[" + COLS + "]", "pagesize": "5000"}, headers=UA, timeout=120)
            if q.status_code == 200 and q.text.startswith("objID"):
                d = pd.read_csv(io.StringIO(q.text)); d.insert(0, "idx", r.idx); d.insert(1, "target", d.objID == r.objID); return d
        except Exception as e: pass
    return None
with ThreadPoolExecutor(nth) as ex: res = list(ex.map(one, [r for _, r in S.iterrows()]))
nfail = sum(x is None for x in res); T = pd.concat([x for x in res if x is not None], ignore_index=True) if any(x is not None for x in res) else pd.DataFrame()
if len(T): T[T.target].to_csv(pre + "_stack.csv", index=False)
rows = []
for _, r in S.iterrows():
    cone = T[T.idx == r.idx] if len(T) else T; rec = dict(idx=r.idx, objID=r.objID, pmE=r.pmE, pmN=r.pmN, mu=r.mu, sE=r.sE, sN=r.sN, nband=0, nbad=0, worst="", detail="")
    t = cone[cone.target] if len(cone) else cone
    if len(t):
        t = t.sort_values(["primaryDetection", "bestDetection"], ascending=False).iloc[0]; det = []; nb = cone[~cone.target & (cone.primaryDetection == 1)]
        for b in "grizy":
            ra, dec, ep, me = t[b + "ra"], t[b + "dec"], t[b + "Epoch"], t[b + "PSFMagErr"]
            if not (np.isfinite(ra) and ra > -900 and me > 0 and me < 0.1086 and ep > 50000): continue          # stack S/N >= 10
            # the stack frame of this band is tied to the mean-position frame with neighbours (stack S/N >= 20) inside the 72" cone
            n = nb[(nb[b + "ra"] > -900) & (nb[b + "PSFMagErr"] > 0) & (nb[b + "PSFMagErr"] < 0.054) & (nb.raMean > -900)]
            oE = (n[b + "ra"] - n.raMean) * np.cos(np.radians(r.decMean)) * 3.6e6; oN = (n[b + "dec"] - n.decMean) * 3.6e6
            if len(n) < 5: continue
            tE, tN, sys_ = np.median(oE), np.median(oN), 0.5 * (mad_sigma(oE.values) + mad_sigma(oN.values))
            ey = 2000.0 + (ep - 51544.5) / 365.25; dt = r.tR - ey
            bE = ((r.rra - ra) * np.cos(np.radians(r.rdec)) * 3.6e6 + tE + r.tieE) / dt; bN = ((r.rdec - dec) * 3.6e6 + tN + r.tieN) / dt
            sig = np.hypot(np.hypot(r.sE, r.sN) / np.sqrt(2), sys_ * (1 + 1.0857 / me / 20.0) / dt)          # neighbour scatter, scaled to the target's S/N
            diff = np.hypot(bE - r.pmE, bN - r.pmN); bad = (diff > 3 * sig * np.sqrt(2)) and (diff > 0.3 * r.mu)
            rec["nband"] += 1; rec["nbad"] += int(bad); det.append("%s:%.1f,%.1f@%.1f(n%d,s%.0f)" % (b, bE, bN, ey, len(n), sys_)); rec["worst"] = b if bad else rec["worst"]
        rec["detail"] = " ".join(det)
    rec["band_fail"] = rec["nbad"] > 0; rows.append(rec)
B = pd.DataFrame(rows); B.to_csv(pre + "_band.csv", index=False)
print("band test: %d objects, %d queries failed, %d with at least one stack band at S/N >= 10, %d fail" % (len(S), nfail, (B.nband > 0).sum(), B.band_fail.sum()))
