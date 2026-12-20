"""TC1 bright-star FLAG (ledger-stage triage; frozen v3 untouched). A flag, never a cut.
usage: python3 bright_flag.py <sNNNN_v3_vetted_candidates.csv> <out_dir>
Survivors = CLEAN_CANDIDATE / SLOW_TRANSIENT_SN_CANDIDATE / COFIRE_CHECK. BRIGHT_ZONE if a Gaia DR3 G<10 star lies within
R(G) = min(400", 75" * 10**(0.2*(10-G))). Batched OR-cone queries (12 per request) to the Gaia DR3 sync TAP."""
import json, sys, time, io, pathlib
import numpy as np, pandas as pd, requests
SURV = {"CLEAN_CANDIDATE", "SLOW_TRANSIENT_SN_CANDIDATE", "COFIRE_CHECK"}
RMAX, TAP = 400.0, "https://gea.esac.esa.int/tap-server/tap/sync"
R = lambda g: np.minimum(RMAX, 75.0 * 10 ** (0.2 * (10.0 - g)))
def sep(ra1, de1, ra2, de2):
    r1, d1, r2, d2 = map(np.radians, (ra1, de1, ra2, de2))
    return np.degrees(2 * np.arcsin(np.sqrt(np.sin((d2 - d1) / 2) ** 2 + np.cos(d1) * np.cos(d2) * np.sin((r2 - r1) / 2) ** 2))) * 3600
def query(coords):
    cond = " OR ".join(f"CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{a:.6f},{d:.6f},{RMAX/3600:.6f}))=1" for a, d in coords)
    q = f"SELECT source_id, ra, dec, phot_g_mean_mag FROM gaiadr3.gaia_source WHERE phot_g_mean_mag < 10 AND ({cond})"
    for att in range(3):
        try:
            r = requests.post(TAP, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), timeout=90)
            r.raise_for_status(); return pd.read_csv(io.StringIO(r.text), dtype={"source_id": str})
        except Exception as e:
            err = e; time.sleep(10 * (att + 1))
    raise RuntimeError(f"Gaia TAP failed 3x: {err}")
v = pd.read_csv(sys.argv[1]); out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
s = v[v.vet_status.isin(SURV)].copy().reset_index(drop=True)
stars = pd.concat([query(list(zip(s.ra[i:i+12], s.dec[i:i+12]))) for i in range(0, len(s), 12)] or [pd.DataFrame()], ignore_index=True).drop_duplicates("source_id") if len(s) else pd.DataFrame()
if len(stars):
    for c in ("ra", "dec", "phot_g_mean_mag"): stars[c] = pd.to_numeric(stars[c], errors="coerce")
    stars = stars.dropna(subset=["ra", "dec", "phot_g_mean_mag"])
rows = []
for _, r in s.iterrows():
    best = dict(bz_star=None, bz_G=np.nan, bz_sep=np.nan, bz_R=np.nan, BRIGHT_ZONE=False)
    if len(stars):
        d = sep(float(r.ra), float(r.dec), stars.ra.values, stars.dec.values); rr = R(stars.phot_g_mean_mag.values); k = d < rr
        if k.any():
            j = np.argmin(np.where(k, d / rr, np.inf))
            best = dict(bz_star=stars.source_id.values[j], bz_G=float(stars.phot_g_mean_mag.values[j]), bz_sep=float(d[j]), bz_R=float(rr[j]), BRIGHT_ZONE=True)
    rows.append({**{c: r[c] for c in ["sector", "cam", "ccd", "channel", "vet_status", "glade_id", "blind_id", "ra", "dec", "t_pk", "t_mag_peak", "cut_psf_snr"]}, **best})
f = pd.DataFrame(rows); sec = int(v.sector.iloc[0])
f.to_csv(out / f"s{sec:04d}_TC1_bright_flag.csv", index=False)
summ = dict(sector=sec, survivors=len(f), flagged=int(f.BRIGHT_ZONE.sum()), frac=float(f.BRIGHT_ZONE.mean()) if len(f) else 0.0,
            by_status=f.groupby("vet_status").BRIGHT_ZONE.agg(["sum", "size"]).astype(int).to_dict("index"), n_bright_stars=int(len(stars)))
json.dump(summ, open(out / f"s{sec:04d}_TC1_summary.json", "w"), indent=1); print(json.dumps(summ))
