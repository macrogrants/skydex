#!/usr/bin/env python3
"""Candidate selection and catalogue vetting for the plane difference-image search.
select(): cuts on the per-tile detection tables.   dedupe(): one row per object.
gaia(): Gaia DR3 sources near each candidate (IRSA TAP).   known(): UltracoolSheet + Schneider+2026 position match.
simbad(): SIMBAD cone (CfA mirror).   catwise(): CatWISE2020 rows near the candidate (IRSA TAP)."""
import io, time, glob, json, os, requests, numpy as np, pandas as pd
IRSA = "https://irsa.ipac.caltech.edu/TAP/sync"
SES = requests.Session()   # keep-alive: new TLS tunnels through the proxy fail about half the time under load

def load(td):
    js = pd.DataFrame([json.load(open(f)) for f in glob.glob(td + "/*.json")]); D = []
    for t in js.tile:
        try:
            d = pd.read_csv(f"{td}/{t}_det.csv")
            if len(d): D.append(d)
        except Exception: pass
    det = pd.concat(D, ignore_index=True)
    det["dchi_m"] = det.chi0 - det.chim; det["dchi_v"] = det.chiv - det.chim; det["rchi"] = det.chim / det.ndat; det["gain"] = det.dchi_m / det.chi0
    det["fr"] = det.F / det.Fd; det["zmin"] = np.minimum(det.zp, det.zn)
    return js, det

def select(det, red=True):
    """mover model beats 'variable star' by dchi2 > 60, explains > 33% of the stamp variance, fits acceptably,
    moves > 0.1 arcsec/yr, is fainter than W2 = 12.5 and (red=True) has a W1-W2 dipole colour > 0.7 (2-sigma limit > 0.5)."""
    m = (det.dchi_v > 60) & (det.gain > 0.33) & (det.rchi < 2.5) & (det.pm > 0.1) & (det.w2 > 12.5)
    if red: m &= (det.col > 0.7) & (det.col_lim > 0.5)
    return det[m].copy()

def dedupe(c, rad=12.0):
    """keep the highest dchi_v row within rad arcsec (tile overlaps and multiple peak pairings)"""
    c = c.sort_values("dchi_v", ascending=False).reset_index(drop=True); keep = []
    for i, r in c.iterrows():
        ok = True
        for j in keep:
            q = c.loc[j]
            if abs(q.dec - r.dec) * 3600 < rad and np.hypot((q.ra - r.ra) * np.cos(np.radians(r.dec)), q.dec - r.dec) * 3600 < rad: ok = False; break
        if ok: keep.append(i)
    return c.loc[keep].reset_index(drop=True)

def tap(q, tries=5, timeout=180):
    for i in range(tries):
        try:
            x = requests.post(IRSA, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), timeout=timeout)
            if x.status_code == 200 and "\n" in x.text and "ERROR" not in x.text[:200].upper(): return pd.read_csv(io.StringIO(x.text))
        except Exception: pass
        time.sleep(3 * (i + 1))
    return None

def scs(table, ra, dec, rad_arcsec, tries=8):
    """IRSA simple cone search (fast; the TAP route takes 10-30 s per cone)"""
    for i in range(tries):
        try:
            x = SES.get("https://irsa.ipac.caltech.edu/SCS", params=dict(table=table, RA=f"{ra:.6f}", DEC=f"{dec:.6f}", SR=f"{rad_arcsec/3600:.6f}", format="csv"), timeout=(5, 60))
            if x.status_code == 200 and "," in x.text.split("\n")[0]: return pd.read_csv(io.StringIO(x.text), low_memory=False)
        except Exception: pass
        time.sleep(0.5)
    return None

def gaia(r):
    """Gaia DR3 sources within 6 arcsec + 8 yr of motion. Flags: a Gaia source that sits (propagated to the detection epoch,
    if it has a proper motion) within 2 arcsec, and whether that source's own motion agrees."""
    g = scs("gaia_dr3_source", r.ra, r.dec, 6 + 8 * r.pm)
    o = dict(g_ok=g is not None, g_n=0, g_near=np.nan, g_G=np.nan, g_pm=np.nan, g_plx=np.nan, g_pmagree=False, g_id="")
    if g is None or len(g) == 0: return o
    dt = r.t0 - 2016.0; cd = np.cos(np.radians(r.dec)); pr = g.pmra.fillna(0).values; pdn = g.pmdec.fillna(0).values
    dx = ((g.ra.values - r.ra + 180) % 360 - 180) * cd * 3600 + pr / 1000 * dt; dy = (g.dec.values - r.dec) * 3600 + pdn / 1000 * dt
    d = np.hypot(dx, dy); j = int(np.argmin(d)); o.update(g_n=len(g), g_near=float(d[j]), g_G=float(g.phot_g_mean_mag.values[j]), g_pm=float(g.pm.values[j]) if np.isfinite(g.pm.values[j]) else np.nan,
                                                         g_plx=float(g.parallax.values[j]) if np.isfinite(g.parallax.values[j]) else np.nan, g_id=str(g.source_id.values[j]))
    if np.isfinite(g.pm.values[j]):
        o["g_pmagree"] = bool(np.hypot(r.pmra * 1000 - pr[j], r.pmdec * 1000 - pdn[j]) < max(0.5 * r.pm * 1000, 80))
    return o

def catwise(r, rad=None):
    rad = rad or (6 + 8 * r.pm)
    return scs("catwise_2020", r.ra, r.dec, rad)

def known(c, ucs, sch, rad=None):
    """nearest UltracoolSheet / Schneider+2026 entry, allowing for 12 yr of the candidate's own motion"""
    out = []
    for r in c.itertuples():
        lim = (rad or 10) + 12 * r.pm; o = {}
        for nm, X, ra, de in (("ucs", ucs, "ra_j2000_formula", "dec_j2000_formula"), ("sch", sch, "ra", "dec")):
            d = np.hypot(((X[ra].values - r.ra + 180) % 360 - 180) * np.cos(np.radians(r.dec)), X[de].values - r.dec) * 3600; j = int(np.argmin(d))
            o[nm + "_name"] = X.name.values[j] if d[j] < lim else ""; o[nm + "_d"] = float(d[j]) if d[j] < lim else np.nan
        out.append(o)
    return pd.DataFrame(out)

def simbad(r, rad=None):
    rad = rad or (10 + 16 * r.pm)
    for k in range(5):
        try:
            x = SES.get("https://simbad.cfa.harvard.edu/simbad/sim-script", params={"script": f'output console=off script=off\nformat object "%IDLIST(1)|%OTYPE(S)|%SP(S)|%DIST|%COO(d;A D)|%PM(A D)"\nquery coo {r.ra:.6f} {r.dec:+.6f} radius={rad:.1f}s'}, timeout=(5, 60))
            if x.status_code == 200:
                L = [l for l in x.text.splitlines() if "|" in l]
                if L: return " ;; ".join(L[:4])
                if "No astronomical object" in x.text or "No object" in x.text or x.text.strip() == "": return ""
                return "QUERY FAILED: " + x.text.strip()[:100].replace("\n", " ")
        except Exception: pass
        time.sleep(3 * (k + 1))
    return "QUERY FAILED"

def allwise(r):
    """AllWISE sources near the candidate: W3/W4 detections with a large excess mark dusty objects (YSOs, AGB stars), not brown dwarfs"""
    a = scs("allwise_p3as_psd", r.ra, r.dec, 6 + 8 * r.pm); o = dict(a_ok=a is not None, a_n=0, a_w2=np.nan, a_w23=np.nan, a_w24=np.nan, a_w3snr=np.nan, a_w4snr=np.nan)
    if a is None or len(a) == 0: return o
    d = np.hypot(((a.ra.values - r.ra + 180) % 360 - 180) * np.cos(np.radians(r.dec)), a.dec.values - r.dec) * 3600; j = int(np.argmin(d)); q = a.iloc[j]
    o.update(a_n=len(a), a_w2=q.w2mpro, a_w23=q.w2mpro - q.w3mpro, a_w24=q.w2mpro - q.w4mpro, a_w3snr=q.w3snr, a_w4snr=q.w4snr)
    return o

def twomass(r):
    """2MASS point sources near the track. A real mover must NOT have a 2MASS source at its WISE-era position;
    if it is bright enough for 2MASS, the source must sit where the motion puts it at the 2MASS epoch (about 1999)."""
    t = scs("fp_psc", r.ra, r.dec, 8 + 22 * r.pm); o = dict(t_ok=t is not None, t_n=0, t_dstat=np.nan, t_dtrack=np.nan, t_J=np.nan, t_K=np.nan)
    if t is None or len(t) == 0: return o
    cd = np.cos(np.radians(r.dec)); dx = ((t.ra.values - r.ra + 180) % 360 - 180) * cd * 3600; dy = (t.dec.values - r.dec) * 3600
    jd = t.jdate.values if "jdate" in t.columns else np.full(len(t), 2451300.0); yr = 2000.0 + (jd - 2451544.5) / 365.25
    px = r.pmra * (yr - r.t0); py = r.pmdec * (yr - r.t0)            # predicted offset at the 2MASS epoch
    ds = np.hypot(dx, dy); dt = np.hypot(dx - px, dy - py); j = int(np.argmin(dt))
    o.update(t_n=len(t), t_dstat=float(ds.min()), t_dtrack=float(dt[j]), t_J=float(t.j_m.values[j]), t_K=float(t.k_m.values[j]))
    return o

def vet_all(c, ucs, sch, cache=None, do_simbad=True):
    """run every catalogue check on the candidate rows; results are cached by rounded position so reruns are cheap"""
    old = pd.read_csv(cache) if cache and os.path.exists(cache) else pd.DataFrame(columns=["key"])
    have = set(old.key); rows = []
    for r in c.itertuples():
        key = f"{r.ra:.4f}{r.dec:+.4f}"
        if key in have: continue
        o = dict(key=key); o.update(gaia(r)); o.update(allwise(r)); o.update(twomass(r))
        if do_simbad: o["simbad"] = simbad(r)
        rows.append(o)
        if cache and len(rows) % 20 == 0: pd.concat([old, pd.DataFrame(rows)], ignore_index=True).to_csv(cache, index=False)
    allv = pd.concat([old, pd.DataFrame(rows)], ignore_index=True) if rows else old
    if cache: allv.to_csv(cache, index=False)
    c = c.copy(); c["key"] = [f"{a:.4f}{b:+.4f}" for a, b in zip(c.ra, c.dec)]
    out = c.merge(allv.drop_duplicates("key"), on="key", how="left"); k = known(c, ucs, sch)
    return pd.concat([out.reset_index(drop=True), k.reset_index(drop=True)], axis=1)
