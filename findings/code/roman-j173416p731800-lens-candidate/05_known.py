"""Known lenses / lens candidates in the COSMOS footprint: Faure et al. 2008 (VizieR J/ApJS/176/19, IDIA mirror),
COWLS (GitHub catalogue.csv), lenscat (GitHub). Merged by position (1.5 arcsec).
out: work/lens/known/known_cosmos.csv"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import io, re, numpy as np, pandas as pd
K = "work/lens/known/"
rows = []
# --- Faure 2008
txt = open(K + "faure2008.tsv").read()
blocks = txt.split("#Table\t")
def parse(block):
    lines = [l for l in block.splitlines()[1:] if l and not l.startswith("#")]
    hdr = lines[0].split("\t")
    data = [l.split("\t") for l in lines[3:] if len(l.split("\t")) == len(hdr)]
    return pd.DataFrame(data, columns=hdr)
lens = parse([b for b in blocks if b.startswith("J_ApJS_176_19_lens")][0])
t4 = parse([b for b in blocks if b.startswith("J_ApJS_176_19_table4")][0])
best = set(t4.COSMOS.str.strip())
def sex(ra, dec):
    h, m, s = [float(x) for x in ra.split()]; sg = -1 if dec.strip().startswith("-") else 1
    d, mi, se = [abs(float(x)) for x in dec.split()]
    return 15 * (h + m / 60 + s / 3600), sg * (d + mi / 60 + se / 3600)
for _, r in lens.iterrows():
    ra, dec = sex(r.RAJ2000, r.DEJ2000)
    nm = r.COSMOS.strip()
    te = t4[t4.COSMOS.str.strip() == nm].Erad
    rows.append(dict(name="Faure08 " + nm, ra=ra, dec=dec, src="Faure2008", tier="best" if (nm in best or r.n_COSMOS.strip() in ("B", "b")) else "single-arclet",
                     thE=float(te.iloc[0]) if len(te) else np.nan, rarc=float(r["r"]) if r["r"].strip() else np.nan,
                     lensmag=float(r.F814W) if r.F814W.strip() else np.nan, lensband="F814W", srcmag=np.nan, zl=float(r.zph) if r.zph.strip() else np.nan))
# --- COWLS (columns: code = name, score = tier)
c = pd.read_csv(K + "cowls_catalogue.csv")
for _, r in c.iterrows():
    rows.append(dict(name="COWLS " + str(r.code), ra=r.ra, dec=r.dec, src="COWLS", tier=str(r.score), thE=r.einstein_radius, rarc=np.nan,
                     lensmag=r.F150W_lens_magnitude_ab, lensband="F150W", srcmag=r.F150W_source_magnitude_ab,
                     zl=r.lens_spec_z if np.isfinite(r.lens_spec_z) else r.lens_cw_photo_z_med))
# --- lenscat
l = pd.read_csv(K + "lenscat.csv"); l.columns = ["name", "ra", "dec", "zlens", "type", "grading", "ref"]
l = l[(l.ra > 149.3) & (l.ra < 151.2) & (l.dec > 1.3) & (l.dec < 3.2)]
for _, r in l.iterrows():
    try: zl = float(r.zlens)
    except Exception: zl = np.nan
    rows.append(dict(name="lenscat " + str(r["name"]), ra=r.ra, dec=r.dec, src="lenscat", tier=str(r.grading), thE=np.nan, rarc=np.nan, lensmag=np.nan, lensband="",
                     srcmag=np.nan, zl=zl, ref=str(r.ref)[:80]))
d = pd.DataFrame(rows)
# merge by position
d["grp"] = -1
ra, dec = d.ra.values, d.dec.values
g = 0
for i in range(len(d)):
    if d.grp.iloc[i] >= 0:
        continue
    sep = np.hypot((ra - ra[i]) * np.cos(np.radians(dec[i])), dec - dec[i]) * 3600
    m = (sep < 1.5) & (d.grp.values < 0)
    d.loc[m, "grp"] = g; g += 1
d.to_csv(K + "known_cosmos.csv", index=False)
print(len(d), "entries;", d.grp.nunique(), "distinct positions")
print(d.groupby(["src", "tier"]).size().to_string())
