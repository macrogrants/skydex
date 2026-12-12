"""Known objects inside the footprints (control N1 and the 'simbad' additions of rule S2). No Roman photometry is read.
 (1) SIMBAD WD* objects cross-matched to the parent sample (3 arcsec; positions compared at both 2000.0 and 2016.0) -> spectral types;
 (2) SIMBAD WD* objects NOT in the Gentile Fusillo catalogue rows around the pointings but inside a detector footprint -> work/wd/simbad_extra.csv;
 (3) published lists (infrared-excess white dwarfs; white dwarf + main-sequence binaries) cross-matched to the parent sample and to (2).
-> work/wd/known_in_sample.csv, work/wd/simbad_extra.csv, printed counts per list."""
import sys; sys.path.insert(0, "code/wd")
from wdlib import *
import pandas as pd, io, glob
from scipy.spatial import cKDTree
def unit(ra, dec):
    ra, dec = np.radians(np.asarray(ra, float)), np.radians(np.asarray(dec, float)); return np.c_[np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)]
def chord(arcsec): return 2 * np.sin(np.radians(arcsec / 3600) / 2)
S = pd.read_csv(W + "/sample_parent.csv", low_memory=False); G = pd.read_csv(W + "/gf21_raw.csv", low_memory=False)
for d in (S, G):
    for c in ("RA_ICRS", "DE_ICRS", "pmRA", "pmDE"): d[c] = pd.to_numeric(d[c], errors="coerce").fillna(0) if c.startswith("pm") else pd.to_numeric(d[c], errors="coerce")
    d["ra00"] = d.RA_ICRS - d.pmRA * 16.0 / 3.6e6 / np.cos(np.radians(d.DE_ICRS)); d["de00"] = d.DE_ICRS - d.pmDE * 16.0 / 3.6e6
def match(ra, dec, cat, rad=3.0):
    """index into cat (or -1) of the nearest row within rad arcsec at either epoch"""
    q = unit(ra, dec); best = np.full(len(q), -1); bd = np.full(len(q), np.inf)
    for a, b in (("RA_ICRS", "DE_ICRS"), ("ra00", "de00")):
        d, j = cKDTree(unit(cat[a].values, cat[b].values)).query(q, distance_upper_bound=chord(rad)); ok = np.isfinite(d) & (d < bd); best[ok] = j[ok]; bd[ok] = d[ok]
    return best, np.degrees(2 * np.arcsin(np.minimum(bd, 2) / 2)) * 3600
SB = pd.read_csv(W + "/ext/simbad_wd.csv"); SB = SB[np.isfinite(SB.ra) & np.isfinite(SB.dec)].reset_index(drop=True)
j, sep = match(SB.ra.values, SB.dec.values, S); m = j >= 0
K = [pd.DataFrame(dict(iwd=S.iwd.values[j[m]], wd=S.WDJname.values[j[m]], list="simbad WD*", name=SB.main_id.values[m], info=SB.sp_type.fillna("").values[m], sep=sep[m]))]
print("SIMBAD WD* objects: %d; matched to the parent sample (%d rows): %d; with a spectral type: %d" % (len(SB), len(S), m.sum(), (SB.sp_type.fillna("").values[m] != "").sum()))
# (2) SIMBAD WD* not in the catalogue rows, inside a footprint
jg, _ = match(SB.ra.values, SB.dec.values, G); X = SB[jg < 0].reset_index(drop=True)
p = pd.read_csv(W + "/pointings_cen.csv"); e = pd.read_parquet(W + "/exposures.parquet"); have = {k: set(v) for k, v in e.groupby("exp").det}; geom = geometry()
tree = cKDTree(unit(X.ra.values, X.dec.values)); hits = {}
for r in p.itertuples():
    idx = tree.query_ball_point(unit([r.ra_cen], [r.dec_cen])[0], chord(0.62 * 3600))
    if not idx: continue
    idx = np.array(idx); u, v = to_uv(X.ra.values[idx], X.dec.values[idx], r.ra_ref, r.dec_ref, r.roll_ref)
    for d, poly in geom.items():
        if d not in have.get(r.exp, ()): continue
        mm = inside_poly(u, v, poly, 5.0)
        for k in idx[mm]: hits.setdefault(int(k), set()).add((r.prog, r.filt))
X["progs"] = [" ".join(sorted({str(a) for a, b in hits.get(k, ())})) for k in range(len(X))]; X["filts"] = [" ".join(sorted({b for a, b in hits.get(k, ())})) for k in range(len(X))]
XE = X[X.progs != ""].copy(); XE.to_csv(W + "/simbad_extra.csv", index=False)
print("SIMBAD WD* objects with no Gentile Fusillo row within 3 arcsec: %d; of these inside a Roman imaging footprint: %d" % (len(X), len(XE)))
print(XE.groupby("progs").size().sort_values(ascending=False).head(40).to_string())
# (3) published lists
def read_viz(f):
    out = []; L = open(f).read().split("\n"); i = 0; tab = ""
    while i < len(L):
        l = L[i]
        if l.startswith("#Name:"): tab = l.split(":", 1)[1].strip()
        if l and not l.startswith("#") and i + 2 < len(L) and L[i + 2].startswith("---"):
            hdr = l.split("\t"); k = i + 3; rows = []
            while k < len(L) and L[k].strip() and not L[k].startswith("#"): rows.append(L[k].split("\t")); k += 1
            if rows: out.append((tab, pd.DataFrame([r[:len(hdr)] + [""] * (len(hdr) - len(r)) for r in rows], columns=[h.strip() for h in hdr])))
            i = k
        else: i += 1
    return out
def sexa2deg(a, d):
    try:
        h = [float(x) for x in a.split()]; g = d.strip().split(); sg = -1 if g[0].startswith("-") else 1; g = [abs(float(x)) for x in g]
        return 15 * (h[0] + h[1] / 60 + h[2] / 3600), sg * (g[0] + g[1] / 60 + g[2] / 3600)
    except Exception: return np.nan, np.nan
for f in sorted(glob.glob(W + "/ext/viz_*.tsv")):
    name = os.path.basename(f)[4:-4]
    for tab, d in read_viz(f):
        ra = dec = None
        for a, b in (("_RAJ2000", "_DEJ2000"), ("RAJ2000", "DEJ2000"), ("RA_ICRS", "DE_ICRS"), ("_RA.icrs", "_DE.icrs")):
            if a in d.columns and b in d.columns:
                x = d[a].str.strip(); y = d[b].str.strip()
                if x.str.contains(" ").any(): c = np.array([sexa2deg(u_, v_) for u_, v_ in zip(x, y)]); ra, dec = c[:, 0], c[:, 1]
                else: ra, dec = pd.to_numeric(x, errors="coerce").values, pd.to_numeric(y, errors="coerce").values
                break
        if ra is None: print("  %-14s %-34s rows %6d  NO COORDINATES FOUND (columns %s)" % (name, tab, len(d), list(d.columns)[:8])); continue
        ok = np.isfinite(ra) & np.isfinite(dec); j, sep = match(ra[ok], dec[ok], S); m = j >= 0
        idc = [c for c in d.columns if c in ("Name", "WDJ", "WD", "SDSS", "Gaia", "GaiaDR3", "GaiaEDR3", "ID", "Source", "DR3Name", "WDJname")]; dd = d[ok].reset_index(drop=True)
        info = [c for c in d.columns if c in ("SpT", "Type", "Class", "Excess", "Flag", "IRexcess", "Comp", "SpType", "Sp", "Cand", "n_Name", "Note")]
        K.append(pd.DataFrame(dict(iwd=S.iwd.values[j[m]], wd=S.WDJname.values[j[m]], list=name + ":" + tab, name=[" ".join(str(dd[c].values[i]).strip() for c in idc[:2]) for i in np.where(m)[0]], info=[" ".join("%s=%s" % (c, str(dd[c].values[i]).strip()) for c in info) for i in np.where(m)[0]], sep=sep[m])))
        jx = cKDTree(unit(XE.ra.values, XE.dec.values)).query(unit(ra[ok], dec[ok]), distance_upper_bound=chord(3.0))[0] if len(XE) else np.array([np.inf])
        print("  %-14s %-34s rows %6d with coordinates %6d  in parent sample %4d  in simbad_extra %3d" % (name, tab, len(d), ok.sum(), m.sum(), int(np.isfinite(jx).sum())))
K = pd.concat(K, ignore_index=True); K.to_csv(W + "/known_in_sample.csv", index=False)
pl = pd.read_parquet(W + "/plan.parquet"); pg = pl.groupby("iwd").prog.unique().map(lambda x: " ".join(map(str, sorted(x)))); K["progs"] = K.iwd.map(pg)
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 70); print(K[~K.list.str.startswith("simbad")].to_string())
print("SIMBAD spectral types of sample objects:"); print(K[K.list.str.startswith("simbad") & (K["info"] != "")].assign(cls=lambda t: t["info"].str.slice(0, 3)).groupby("cls").size().sort_values(ascending=False).head(25).to_string())
print(K[K.list.str.startswith("simbad") & K["info"].str.contains(r"\+|M|dM", regex=True)].to_string())
