"""Positive-control and contaminant lists for the whole program-1054 mosaic.
 events   : OGLE-IV EWS 2026 (lenses.par) and KMTNet 2026 event table (both downloaded 2026-12-11 by the earlier agent,
            copied to work/bulge2/ext).  For each event: point-lens magnification predicted from the survey's published
            (t0, tE, u0) at the five Roman epochs, coverage per filter and epoch from the geometric footprint grid, and
            the largest predicted same-filter change between two covered dates.  OGLE and KMT entries of the same
            event (within 2") are grouped.   -> work/bulge2/known_events.csv
 variables: VSX (B/vsx/vsx), VIVACE (J/MNRAS/509/2566/vivace), OGLE bulge Miras (J/ApJS/260/46), Gaia DR3 LPV
            candidates (I/358/vlpv), Matsunaga+2009 GC Miras (J/MNRAS/399/1709), Sanders+2022 NSD Miras
            (J/MNRAS/517/257), via VizieR box queries in 1-degree strips -> work/bulge2/ext/var_<name>.tsv
Usage: 05_known.py events | variables"""
import os, sys, re, time, io, numpy as np, pandas as pd, requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from astropy.coordinates import SkyCoord
import astropy.units as u
from scipy.spatial import cKDTree
EPMJD = {"E1": 61298.97, "E2": 61313.05, "E3": 61320.97, "E4": 61325.18, "E5": 61332.98}
VIZ = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
HDR = {"User-Agent": "astro-catalog-client/1.0"}


def events():
    rows = []
    for line in open(os.path.join(EXT, "lenses.par")):
        p = line.split()
        if len(p) < 14 or not p[0].startswith("2026-BLG"):
            continue
        c = SkyCoord(p[3], p[4], unit=(u.hourangle, u.deg))
        rows.append(dict(name="OGLE-" + p[0], survey="OGLE", ra=c.ra.deg, dec=c.dec.deg, t0=float(p[5]) - 2400000.5, tE=float(p[7]), u0=float(p[8]),
                         Ibase=float(p[12]), fbl=float(p[11]), cls=""))
    h = open(os.path.join(EXT, "kmt_2026.html"), errors="ignore").read()
    for tr in re.findall(r"<tr align=center>(.*?)</tr>", h, flags=re.S):
        td = [re.sub(r"<[^>]+>|&nbsp;", "", x).strip() for x in re.findall(r"<td[^>]*>(.*?)</td>", tr, flags=re.S)]
        if len(td) < 12 or not td[0].startswith("KMT-2026"):
            continue
        try:
            c = SkyCoord(td[4], td[5], unit=(u.hourangle, u.deg))
            t0 = float(td[6])   # the 2026 KMT table lists HJD-2400000 (median offset from OGLE MJD for 88 common events: +0.50 d)
            t0 = t0 - 2400000.5 if t0 > 2400000 else (t0 - 0.5 if t0 > 20000 else t0 + 49999.5)
            rows.append(dict(name=td[0], survey="KMT", ra=c.ra.deg, dec=c.dec.deg, t0=t0, tE=float(td[7]), u0=float(td[8]), Ibase=float(td[10]), fbl=np.nan, cls=td[3]))
        except Exception:
            pass
    d = pd.DataFrame(rows)
    print("parsed", (d.survey == "OGLE").sum(), "OGLE and", (d.survey == "KMT").sum(), "KMT 2026 events; latest t0 MJD", d.t0.max().round(1))
    G = np.load(os.path.join(WORK, "footprint_grid.npz")); ra_g, dec_g = G["ra"], G["dec"]
    ix = np.clip(np.round((d.ra.values - ra_g[0]) / (ra_g[1] - ra_g[0])).astype(int), 0, len(ra_g) - 1)
    iy = np.clip(np.round((d.dec.values - dec_g[0]) / (dec_g[1] - dec_g[0])).astype(int), 0, len(dec_g) - 1)
    inb = (d.ra.values > ra_g[0]) & (d.ra.values < ra_g[-1]) & (d.dec.values > dec_g[0]) & (d.dec.values < dec_g[-1])
    fe = [k for k in G.files if k[0] == "F"]
    for k in fe:
        d["cov_" + k] = np.where(inb, G[k][iy, ix], 0)
    d = d[(d[["cov_" + k for k in fe]].values > 0).any(1)].reset_index(drop=True)
    for e, t in EPMJD.items():
        d["A_" + e] = pspl_A(np.clip(d.u0, 1e-4, None), d.t0, d.tE, t)
    # largest predicted change between two covered dates in the same filter (unblended model)
    best = np.zeros(len(d)); bestlab = np.array([""] * len(d), dtype=object)
    for f in ("F213", "F184", "F062", "F146", "F087"):
        eps = [k.split("_")[1] for k in fe if k.startswith(f)]
        for i in range(len(eps)):
            for j in range(i + 1, len(eps)):
                both = (d[f"cov_{f}_{eps[i]}"] > 0) & (d[f"cov_{f}_{eps[j]}"] > 0)
                dm = -2.5 * np.log10(d["A_" + eps[j]] / d["A_" + eps[i]])
                d[f"dm_{f}_{eps[i]}{eps[j]}"] = np.where(both, dm, np.nan)
                upd = both & (np.abs(dm) > np.abs(best)); best = np.where(upd, dm, best); bestlab[upd.values] = f"{f}_{eps[i]}{eps[j]}"
    d["pred_dm_max"] = best; d["pred_pair"] = bestlab
    d["pred_dm_F213_E3E5"] = d.get("dm_F213_E3E5")
    # group OGLE/KMT duplicates
    t = cKDTree(np.c_[d.ra * C0, d.dec] * 3600); grp = np.arange(len(d))
    for a, b in t.query_pairs(2.0):
        grp[grp == grp[b]] = grp[a]
    d["group"] = pd.factorize(grp)[0]
    d = d.sort_values("pred_dm_max", key=np.abs, ascending=False)
    d.to_csv(os.path.join(WORK, "known_events.csv"), index=False)
    g = d.groupby("group").pred_dm_max.apply(lambda x: np.mean(np.abs(x)))
    print(f"events inside any filter/epoch footprint: {len(d)} entries, {d.group.nunique()} unique;")
    print("unique events with a same-filter pair of covered dates:", (d.groupby('group').pred_pair.first() != '').sum())
    for thr in (0.1, 0.3, 1.0):
        print(f"  predicted |change| > {thr}: {(g > thr).sum()} unique events")
    pd.set_option("display.width", 250)
    print(d[np.abs(d.pred_dm_max) > 0.1][["name", "ra", "dec", "t0", "tE", "u0", "Ibase", "A_E1", "A_E2", "A_E3", "A_E5", "pred_dm_max", "pred_pair", "group"]].round(3).to_string(index=False))


CATS = {"vsx": ("B/vsx/vsx", "OID,Name,Type,max,n_max,min,n_min,Period,RAJ2000,DEJ2000"),
        "vivace": ("J/MNRAS/509/2566/vivace", "VIVACE,Class,Prob,Period,RA_ICRS,DE_ICRS"),
        "ogle_mira": ("J/ApJS/260/46/table1", "*"),
        "gaia_lpv": ("I/358/vlpv", "Source,RA_ICRS,DE_ICRS,Freq,Amp"),
        "matsunaga09": ("J/MNRAS/399/1709", "*"),
        "sanders22": ("J/MNRAS/517/257", "*")}


def variables():
    ra_lo, ra_hi, dec_lo, dec_hi = 264.6, 269.3, -31.2, -27.1
    for name, (cat, cols) in CATS.items():
        out = os.path.join(EXT, f"var_{name}.tsv")
        if os.path.exists(out):
            print(name, "exists"); continue
        chunks = []; hdr = None; fail = 0
        for d0 in np.arange(dec_lo, dec_hi, 0.5):
            for r0 in np.arange(ra_lo, ra_hi, 1.2):
                rc = r0 + 0.6; dc = d0 + 0.25
                par = {"-source": cat, "-c": "%.4f %+.4f" % (rc, dc), "-c.bd": "%.4fx%.4f" % (1.2 * np.cos(np.radians(dc)), 0.5), "-out": cols, "-out.max": "unlimited", "-c.eq": "J2000"}
                t = None
                for k in range(4):
                    try:
                        r = requests.get(VIZ, params=par, headers=HDR, timeout=300)
                        if r.status_code == 200 and "#RESOURCE" in r.text or "#Column" in r.text:
                            t = r.text; break
                    except Exception as e:
                        pass
                    time.sleep(5 + 5 * k)
                if t is None:
                    fail += 1; continue
                lines = [l for l in t.split("\n") if l and not l.startswith("#")]
                # blocks: header, units, dashes, rows ; several tables possible -> keep first header only
                i = 0
                while i < len(lines):
                    if i + 2 < len(lines) and set(lines[i + 2].replace("\t", "")) <= set("-"):
                        if hdr is None:
                            hdr = lines[i]
                        cur = lines[i]; i += 3
                        while i < len(lines) and not (i + 2 < len(lines) and set(lines[i + 2].replace("\t", "")) <= set("-") and lines[i + 2].strip()):
                            if cur == hdr:
                                chunks.append(lines[i])
                            i += 1
                    else:
                        i += 1
        if hdr is None:
            print(name, "FAILED (no data returned)", fail); continue
        open(out, "w").write(hdr + "\n" + "\n".join(chunks) + "\n")
        print(name, cat, "rows", len(chunks), "failed boxes", fail, "queried", time.strftime("%Y-%m-%d"), flush=True)


if __name__ == "__main__":
    {"events": events, "variables": variables}[sys.argv[1]]()
