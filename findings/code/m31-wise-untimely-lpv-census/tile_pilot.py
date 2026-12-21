"""WISE-only pilot: are large-amplitude, LPV-like variables over-dense in M31's halo?

  tile_pilot.py fields            write results/pilot_fields.csv (field centres -> unWISE tiles)
  tile_pilot.py fetch <field>     download all unTimely epochs (W1, W2) of the field's tile, keep
                                  primary sources and a few columns in cache/untimely_tiles/<tile>/
  tile_pilot.py run <field> [set]  fetch then analyse (set defaults to "pilot")
  tile_pilot.py analyse <field>   light-curve statistics for every source; write
                                  results/pilot/<field>_sources.csv.gz and <field>_candidates.csv

Selection of 'LPV-like' sources (all must hold):
  W1 median 15.0-16.5 (Vega), >= 12 W1 epochs, nearest neighbour > 6",
  W1 flux ratio p90/p10 >= 1.6 and W2 ratio >= 1.4, W1/W2 flux correlation >= 0.6,
  W1-W2 (median) between -0.1 and 0.8 (excludes most AGN, which sit above 0.8).
Thresholds come from the three known objects (W1 ratios 1.79-2.93) and the 21 library controls
(<= 1.63, all with motion or blending); they are fixed before looking at the pilot fields.
"""
import io, sys, glob, gzip
from pathlib import Path
import numpy as np, pandas as pd, requests
from astropy.io import fits
from astropy.coordinates import SkyCoord
import astropy.units as u

ROOT = Path(__file__).resolve().parents[1]
TILES = ROOT / "cache" / "untimely_tiles"; TILES.mkdir(parents=True, exist_ok=True)
SET = sys.argv[3] if len(sys.argv) > 3 else "pilot"   # field set: results/<SET>_fields.csv -> results/<SET>/
OUT = ROOT / "results" / SET; OUT.mkdir(parents=True, exist_ok=True)
BASE = "https://portal.nersc.gov/project/cosmo/data/unwise/neo7/untimely-catalog"
M31 = SkyCoord(10.6847 * u.deg, 41.2690 * u.deg)
COLS = ["ra", "dec", "flux", "dflux", "qf", "fracflux", "flags_unwise", "EPOCH", "FORWARD", "MJDMEAN"]

def tile_for(ra, dec):
    for r in (3, 10, 30, 90):
        resp = requests.get("https://irsa.ipac.caltech.edu/SCS", timeout=300,
                            params=dict(table="allwise_p3as_psd", RA=ra, DEC=dec, SR=r / 3600, format="csv"))
        resp.raise_for_status()
        t = pd.read_csv(io.StringIO(resp.text))
        if len(t):
            d = np.hypot((t.ra - ra) * np.cos(np.radians(dec)), t.dec - dec)
            return t.source_id.iloc[int(np.argmin(d))].split("_")[0]
    raise RuntimeError("no AllWISE source near field centre")

def fields():
    rows = []
    # halo fields along M31's minor axis (PA 128 / 308 deg) plus the three known objects
    for name, pa, sep in [("halo_SE2", 128, 2.0), ("halo_NW2", 308, 2.0), ("halo_SE5", 128, 5.0),
                          ("halo_NW4p5", 308, 4.5)]:
        c = M31.directional_offset_by(pa * u.deg, sep * u.deg); rows.append((name, c.ra.deg, c.dec.deg, "halo"))
    for name, ra, dec in [("obj_J0059", 14.77971, 41.96469), ("obj_J0041", 10.42988, 37.34330),
                          ("obj_J0055", 13.81697, 35.98411)]:
        rows.append((name, ra, dec, "halo"))
    # controls: same |b| as the halo fields; the first two mirror M31's longitude at positive b
    for name, l, b in [("ctrl_mirror21", 121.2, 21.6), ("ctrl_mirror25", 121.2, 25.5),
                       ("ctrl_l95", 95.0, -22.0), ("ctrl_l100", 100.0, -30.0), ("ctrl_l150", 147.0, -36.0)]:
        c = SkyCoord(l=l * u.deg, b=b * u.deg, frame="galactic").icrs; rows.append((name, c.ra.deg, c.dec.deg, "control"))
    T = pd.DataFrame(rows, columns=["field", "ra", "dec", "kind"])
    c = SkyCoord(T.ra.values * u.deg, T.dec.values * u.deg)
    T["l"] = c.galactic.l.deg; T["b"] = c.galactic.b.deg
    T["sep_M31_deg"] = c.separation(M31).deg; T["proj_kpc"] = 783 * np.radians(T.sep_M31_deg)
    T["tile"] = [tile_for(r.ra, r.dec) for r in T.itertuples()]
    T.to_csv(ROOT / "results" / "pilot_fields.csv", index=False)
    print(T.round(3).to_string(index=False))

def fetch(field):
    F = pd.read_csv(ROOT / "results" / f"{SET}_fields.csv").set_index("field")
    tile = F.loc[field, "tile"]; d = TILES / tile; d.mkdir(exist_ok=True)
    n = 0
    for band in ("w1", "w2"):
        for e in range(25):
            out = d / f"{band}_e{e:03d}.csv.gz"
            if out.exists(): n += 1; continue
            fn = f"{tile}_{band}_e{e:03d}.cat.fits.gz"
            r = requests.get(f"{BASE}/{tile[:3]}/{tile}/{fn}", timeout=900)
            if r.status_code == 404: break
            r.raise_for_status()
            raw = r.content
            raw = gzip.decompress(raw) if raw[:2] == b"\x1f\x8b" else raw
            with fits.open(io.BytesIO(raw)) as h:
                x = h[1].data; x = x[x["primary"] == 1]
                pd.DataFrame({c: np.asarray(x[c]).astype(int if c in ("flags_unwise", "EPOCH", "FORWARD") else float)
                              for c in COLS}).to_csv(out, index=False)
            n += 1; print(field, tile, band, e, flush=True)
    print(f"{field}: tile {tile}, {n} epoch files", flush=True)

def lc_matrix(tile, band, ref):
    eps = [pd.read_csv(f) for f in sorted(glob.glob(str(TILES / tile / f"{band}_e*.csv.gz")))]
    eps = [e for e in eps if len(e)]
    F = np.full((len(ref), len(eps)), np.nan); E = F.copy(); Q = F.copy(); FF = F.copy(); mjd = []
    for j, e in enumerate(eps):
        idx, sep, _ = ref.match_to_catalog_sky(SkyCoord(e.ra.values * u.deg, e.dec.values * u.deg))
        ok = sep.arcsec < 1.5
        F[ok, j] = e.flux.values[idx[ok]]; E[ok, j] = e.dflux.values[idx[ok]]
        Q[ok, j] = e.qf.values[idx[ok]]; FF[ok, j] = e.fracflux.values[idx[ok]]
        mjd.append(float(e.MJDMEAN.median()))
    med = np.nanmedian(F, 1)
    clean = (np.isfinite(F).sum(1) == F.shape[1]) & (np.nanmin(Q, 1) > 0.9) & (np.nanmin(FF, 1) > 0.9)
    bright = clean & (med > np.nanpercentile(med[clean], 70))
    zp = np.nanmedian(F[bright] / med[bright, None], axis=0)
    return F / zp, E / zp, np.array(mjd)

def ratio(F):
    lo, hi = np.nanpercentile(F, 10, axis=1), np.nanpercentile(F, 90, axis=1)
    return np.where(lo > 0, hi / lo, np.nan)

def analyse(field):
    F = pd.read_csv(ROOT / "results" / f"{SET}_fields.csv").set_index("field"); tile = F.loc[field, "tile"]
    w1 = [pd.read_csv(f) for f in sorted(glob.glob(str(TILES / tile / "w1_e*.csv.gz")))]
    refdf = max(w1, key=len)[["ra", "dec"]].reset_index(drop=True)
    ref = SkyCoord(refdf.ra.values * u.deg, refdf.dec.values * u.deg)
    F1, E1, t1 = lc_matrix(tile, "w1", ref); F2, E2, t2 = lc_matrix(tile, "w2", ref)
    S = refdf.copy()
    S["n1"] = np.isfinite(F1).sum(1); S["n2"] = np.isfinite(F2).sum(1)
    S["w1"] = 22.5 - 2.5 * np.log10(np.clip(np.nanmedian(F1, 1), 1e-3, None))
    S["w2"] = 22.5 - 2.5 * np.log10(np.clip(np.nanmedian(F2, 1), 1e-3, None))
    S["ratio1"] = ratio(F1); S["ratio2"] = ratio(F2)
    S["rms1"] = np.nanstd(F1, 1, ddof=1) / np.nanmedian(F1, 1)
    S["chi2r1"] = np.nansum(((F1 - np.nanmedian(F1, 1)[:, None]) / E1) ** 2, 1) / np.clip(S.n1 - 1, 1, None)
    # W1/W2 coherence where epochs align
    n = min(F1.shape[1], F2.shape[1]); a, b = F1[:, :n], F2[:, :n]
    ok = np.isfinite(a) & np.isfinite(b); am = np.where(ok, a, np.nan); bm = np.where(ok, b, np.nan)
    da = am - np.nanmean(am, 1)[:, None]; db = bm - np.nanmean(bm, 1)[:, None]
    S["corr12"] = np.nansum(da * db, 1) / np.sqrt(np.nansum(da ** 2, 1) * np.nansum(db ** 2, 1))
    _, d2, _ = ref.match_to_catalog_sky(ref, nthneighbor=2); S["nn"] = d2.arcsec
    S["sep_M31_deg"] = ref.separation(M31).deg
    S.to_csv(OUT / f"{field}_sources.csv.gz", index=False)
    base = S.w1.between(15.0, 16.5) & (S.n1 >= 12) & (S.n2 >= 10) & (S.nn > 6)
    cand = base & (S.ratio1 >= 1.6) & (S.ratio2 >= 1.4) & (S.corr12 >= 0.6) & (S.w1 - S.w2).between(-0.1, 0.8)
    C = S[cand].copy(); C["field"] = field
    # Light curves of candidates, plus a random sample of non-candidate base sources at the same
    # magnitudes, for the phase-independence test and period search.
    from astropy.timeseries import LombScargle
    rng = np.random.default_rng(1)
    pool = np.flatnonzero(base & ~cand)
    ref_idx = rng.choice(pool, size=min(300, len(pool)), replace=False)
    lcs = []
    for kind, idxs in (("cand", np.flatnonzero(cand)), ("ref", ref_idx)):
        for i in idxs:
            for band, Fm, Em, t in (("w1", F1, E1, t1), ("w2", F2, E2, t2)):
                lcs.append(pd.DataFrame(dict(field=field, kind=kind, src=i, band=band, mjd=t,
                                             flux=Fm[i], dflux=Em[i])))
    (pd.concat(lcs) if lcs else pd.DataFrame(columns=["field", "kind", "src", "band", "mjd", "flux", "dflux"])).to_csv(OUT / f"{field}_lcs.csv.gz", index=False)
    freq = np.linspace(1 / 2000, 1 / 100, 4000)
    per, pk = [], []
    for i in np.flatnonzero(cand):
        ok = np.isfinite(F1[i]) & np.isfinite(E1[i])
        p = LombScargle(t1[ok], F1[i][ok], E1[i][ok]).power(freq)
        per.append(1 / freq[np.argmax(p)]); pk.append(float(p.max()))
    C["src"] = np.flatnonzero(cand); C["period_d"] = per; C["ls_power"] = pk
    C.to_csv(OUT / f"{field}_candidates.csv", index=False)
    print(f"{field}: tile {tile}  sources {len(S)}  base-sample {int(base.sum())}  candidates {len(C)}")
    if len(C): print(C.round(3).to_string(index=False))

if __name__ == "__main__":
    {"fields": lambda: fields(), "fetch": lambda: fetch(sys.argv[2]), "analyse": lambda: analyse(sys.argv[2]),
     "run": lambda: (fetch(sys.argv[2]), analyse(sys.argv[2]))}[sys.argv[1]]()
