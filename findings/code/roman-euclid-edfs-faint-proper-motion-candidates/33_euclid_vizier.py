"""Field B: catalogue checks through the VizieR mirror at CfA (the CDS site was unavailable on 2026-12-11), for a list of
objects. (1) DES DR2 coadd position (windowed centroid, the same DECam exposures as Legacy Surveys DR10 but a different
pipeline; the catalogue has numbers of epochs but no dates): a software cross-check of the DR10 position, not a new epoch. (2) Cone
searches in white-dwarf and ultracool-dwarf catalogues, each with a wide-cone control that the table answers.
usage: 33_euclid_vizier.py <name> <list.csv with name,fid> <out_prefix>   Output: <prefix>_vizier.csv, <prefix>_vizier.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmcore import *
name = sys.argv[1]; L = pd.read_csv(sys.argv[2]); pref = sys.argv[3]; O = W + "/" + name
VIZ = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
T0 = pd.read_parquet(O + "/pm_all.parquet").drop_duplicates("fid").set_index("fid")
M = pd.read_parquet(O + "/roman_master.parquet", columns=["rid", "xi", "eta", "ra0", "dec0", "nexp"]); ra0, dec0 = M.ra0[0], M.dec0[0]; Mr = M[M.nexp >= 2].reset_index(drop=True); mt = cKDTree(np.c_[Mr.xi, Mr.eta])


def viz(source, ra, dec, rad_as, cols, nmax=2000):
    t0 = time.time(); r = requests.get(VIZ, params={"-source": source, "-c": "%.6f %.6f" % (ra, dec), "-c.rs": "%.1f" % rad_as, "-out.max": str(nmax), "-out.all": ""}, headers=UA, timeout=75)      # this mirror returns no rows when -out names columns
    log_query("vizier_cfa", VIZ, "%s cone %.5f %.5f %.0fas" % (source, ra, dec, rad_as), r.status_code, len(r.content), time.time() - t0)
    lines = [l for l in r.text.splitlines() if l and not l.startswith("#")]
    if len(lines) < 4: return pd.DataFrame()
    if "error" in r.text[:2000].lower() and len(lines) < 4: raise RuntimeError("VizieR error")
    return pd.read_csv(io.StringIO("\n".join([lines[0]] + lines[3:])), sep="\t", low_memory=False)


CATS = [("J/MNRAS/508/3877/maincat", "Gaia EDR3 white dwarfs (Gentile Fusillo+ 2021)"), ("B/wd/catalog", "McCook & Sion white dwarfs"), ("J/MNRAS/489/5301", "DES Y3 L and T dwarfs (Carnero Rosell+ 2019)"),
        ("J/MNRAS/522/1951", "DES Y6 ultracool dwarfs (dal Ponte+ 2023)"), ("II/371/des_dr2", "DES DR2")]
out = []; rows = []
c0 = L.iloc[0]; t = T0.loc[c0.fid]
for src, lab in CATS:      # control: does the table answer at all near the field
    try: n = max(len(viz(src, float(M.ra0[0]), float(M.dec0[0]), 3600 if "des" not in src and "vhs" not in src else 30, "_r", nmax=50)) for _ in range(2))
    except Exception as e: n = -1
    out.append("control %-28s %-48s rows within %s of the field centre: %s" % (src, lab, "1 deg" if "des" not in src and "vhs" not in src else "30 arcsec", n if n >= 0 else "query failed"))
for _, c in L.iterrows():
    t = T0.loc[c.fid]; ra, dec = t.r_ra, t.r_dec; row = dict(name=c["name"])
    for src, lab in CATS[:4]:
        try: row[src] = max(len(viz(src, ra, dec, 5, "_r")) for _ in range(2))       # asked twice: the mirror sometimes returns nothing
        except Exception as e: row[src] = -1
    # DES DR2: the mirror returns incomplete tables at random for this very large catalogue, so the cone is small, the query is
    # repeated up to 2 times and the first answer that contains a source within 0.8 arcsec is used; no local tie.
    X, Y = t.rx, t.ry; row["des"] = "no rows returned in 2 tries (the mirror sent the table header only)"
    for attempt in range(2):
        try:
            d = viz("II/371/des_dr2", ra, dec, 6, "", nmax=50)
            if len(d) == 0: continue
            for a in ["RA_ICRS", "DE_ICRS", "rmag", "imag", "zmag", "gmag"]: d[a] = pd.to_numeric(d[a], errors="coerce")
            kx, ky = tan_project(d.RA_ICRS.values, d.DE_ICRS.values, ra0, dec0); dd = np.hypot(kx - X, ky - Y); j = int(dd.argmin())
            if dd[j] > 0.8: continue
            row.update(des="found, try %d" % (attempt + 1), des_name=str(d.DES[j]).strip(), des_dx=1e3 * (kx[j] - X), des_dy=1e3 * (ky[j] - Y), des_g=d.gmag[j], des_r=d.rmag[j], des_i=d.imag[j], des_z=d.zmag[j],
                       des_class=d.ClCoad[j], des_nep_griz="%s/%s/%s/%s" % (d.Ngep[j], d.Nrep[j], d.Niep[j], d.Nzep[j])); break
        except Exception as e: row["des"] = "query failed: %s" % str(e)[:50]
    rows.append(row); print(row, flush=True)
R = pd.DataFrame(rows); R.round(2).to_csv(pref + "_vizier.csv", index=False)
pd.set_option("display.width", 250); out.append(R.round(2).to_string())
open(pref + "_vizier.txt", "w").write("\n".join(out) + "\n"); print("\n".join(out))
