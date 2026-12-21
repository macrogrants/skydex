"""Cross-match the census candidates with published variable-star catalogues.

- VarWISE extended (Paz et al. 2026; IRSA varwiseext), TAP upload, 3".
- Gaia DR3 long-period variables (I/358/vlpv) and AAVSO VSX (B/vsx/vsx), VizieR CfA mirror, 3".
- Lorenz et al. 2011 LPVs in NGC 147/185 (J/A+A/532/A78), whole catalogue, 2"; period comparison.
Inputs: results/census_candidates_clean.csv. Output: results/census_xmatch.csv, census_xmatch.txt.
"""
import time
from pathlib import Path
import numpy as np, pandas as pd
import astropy.units as u
from astropy.coordinates import SkyCoord
from astropy.table import Table

ROOT = Path(__file__).resolve().parents[1]; R = ROOT / "results"
C = pd.read_csv(R / "census_candidates_clean.csv")
C["cid"] = np.arange(len(C))
cc = SkyCoord(C.ra.values * u.deg, C.dec.values * u.deg)
out_lines = []
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); out_lines.append(s)

def nearest(cat_ra, cat_dec, rad):
    if len(cat_ra) == 0:
        return np.full(len(C), -1), np.full(len(C), np.nan)
    k = SkyCoord(np.asarray(cat_ra, float) * u.deg, np.asarray(cat_dec, float) * u.deg)
    idx, sep, _ = cc.match_to_catalog_sky(k)
    s = sep.arcsec
    return np.where(s < rad, idx, -1), np.where(s < rad, s, np.nan)

# --- VarWISE (TAP upload)
import pyvo
svc = pyvo.dal.TAPService("https://irsa.ipac.caltech.edu/TAP")
up = Table({"cid": C.cid.values, "ra": C.ra.values, "dec": C.dec.values})
vw = []
for i in range(0, len(up), 500):
    q = ("SELECT u.cid, v.designation, v.ra, v.dec, v.vartype, v.confidence, v.period1, v.w1_amp, v.w1mag "
         "FROM varwiseext v, TAP_UPLOAD.c u "
         "WHERE CONTAINS(POINT('ICRS', v.ra, v.dec), CIRCLE('ICRS', u.ra, u.dec, 3.0/3600.0)) = 1")
    for attempt in range(4):
        try:
            vw.append(svc.run_sync(q, uploads={"c": up[i:i + 500]}).to_table().to_pandas()); break
        except Exception as e:
            print("varwise retry", i, attempt, str(e)[:80]); time.sleep(10)
VW = pd.concat(vw) if vw else pd.DataFrame(columns=["cid"])
VW = VW.sort_values("confidence", ascending=False).drop_duplicates("cid")
C = C.merge(VW.rename(columns={c: "vw_" + c for c in VW.columns if c != "cid"}), on="cid", how="left")

# --- VizieR region catalogues
from astroquery.vizier import Vizier
def viz_region(cat, cols, rad=3.0):
    V = Vizier(vizier_server="vizier.cfa.harvard.edu", row_limit=-1, columns=cols + ["_RAJ2000", "_DEJ2000"])
    rows = []
    for i in range(0, len(C), 40):
        sub = SkyCoord(C.ra.values[i:i + 40] * u.deg, C.dec.values[i:i + 40] * u.deg)
        for attempt in range(6):
            try:
                res = V.query_region(sub, radius=rad * u.arcsec, catalog=cat); break
            except Exception as e:
                print(cat, "retry", i, attempt, str(e)[:60], flush=True); time.sleep(8 * (attempt + 1))
        else:
            raise RuntimeError(f"{cat} failed at batch {i}")
        if len(res):
            rows.append(res[0].to_pandas())
    return pd.concat(rows) if rows else pd.DataFrame(columns=["_RAJ2000", "_DEJ2000"])

G = viz_region("I/358/vlpv", ["Source", "Freq", "Amp", "isCstar"])
i, s = nearest(G._RAJ2000, G._DEJ2000, 3)
C["gaialpv_source"] = np.where(i >= 0, G.Source.values[np.maximum(i, 0)] if len(G) else 0, 0)
C["gaialpv_period"] = np.where(i >= 0, 1 / G.Freq.values[np.maximum(i, 0)] if len(G) else np.nan, np.nan)
C["gaialpv_sep"] = s

X = viz_region("B/vsx/vsx", ["OID", "Name", "Type", "Period"])
i, s = nearest(X._RAJ2000, X._DEJ2000, 3)
C["vsx_name"] = np.where(i >= 0, X.Name.values[np.maximum(i, 0)] if len(X) else "", "")
C["vsx_type"] = np.where(i >= 0, X.Type.values[np.maximum(i, 0)] if len(X) else "", "")
C["vsx_period"] = np.where(i >= 0, X.Period.values[np.maximum(i, 0)] if len(X) else np.nan, np.nan)
C["vsx_sep"] = s

# --- Lorenz et al. 2011 NGC 147/185 LPVs (whole table)
V = Vizier(vizier_server="vizier.cfa.harvard.edu", row_limit=-1)
L = V.get_catalogs("J/A+A/532/A78")[0].to_pandas()
lc = SkyCoord(L.RAJ2000.astype(str).values, L.DEJ2000.astype(str).values, unit=(u.hourangle, u.deg))
L["ra"], L["dec"] = lc.ra.deg, lc.dec.deg
i, s = nearest(L.ra, L.dec, 2)
C["lorenz_id"] = np.where(i >= 0, L.Vno.astype(str).values[np.maximum(i, 0)], "")
C["lorenz_ngc"] = np.where(i >= 0, L.NGC.values[np.maximum(i, 0)], 0)
C["lorenz_per"] = np.where(i >= 0, pd.to_numeric(L.Per1, errors="coerce").values[np.maximum(i, 0)], np.nan)
C["lorenz_Imag"] = np.where(i >= 0, pd.to_numeric(L.Imag, errors="coerce").values[np.maximum(i, 0)], np.nan)
C["lorenz_sep"] = s
C.to_csv(R / "census_xmatch.csv", index=False)

# --- summary
for kind in ["halo", "control"]:
    for clean in [True, False]:
        d = C[(C.kind == kind) & (C.clean == clean)]
        if not len(d): continue
        say(f"{kind} clean={clean} n={len(d)}: VarWISE {d.vw_designation.notna().sum()}, "
            f"Gaia DR3 LPV {(d.gaialpv_source != 0).sum()}, VSX {(d.vsx_name != '').sum()}, "
            f"Lorenz NGC147/185 {(d.lorenz_id != '').sum()}")
h = C[(C.kind == "halo") & C.clean]
say("VarWISE recovery vs W1 (clean halo):")
for lo, hi in [(15.0, 15.5), (15.5, 16.0), (16.0, 16.5)]:
    d = h[(h.w1 >= lo) & (h.w1 < hi)]
    say(f"  W1 {lo}-{hi}: {d.vw_designation.notna().sum()}/{len(d)}")
if h.vw_designation.notna().any():
    say("  VarWISE types of matches:", h.vw_vartype.value_counts().to_dict())
say("VSX types:", h[h.vsx_name != ""].vsx_type.value_counts().head(10).to_dict())

# Lorenz: how many of their LPVs are inside our footprint and bright enough, and period agreement
src_147 = SkyCoord(8.3005 * u.deg, 48.5087 * u.deg); src_185 = SkyCoord(9.7415 * u.deg, 48.3374 * u.deg)
say(f"Lorenz 2011 catalogue: {len(L)} LPVs; NGC 147 {int((L.NGC == 147).sum())}, NGC 185 {int((L.NGC == 185).sum())}")
m = h[h.lorenz_id != ""]
near = h[(SkyCoord(h.ra.values * u.deg, h.dec.values * u.deg).separation(src_147).deg < 0.35) |
         (SkyCoord(h.ra.values * u.deg, h.dec.values * u.deg).separation(src_185).deg < 0.35)]
say(f"Our clean candidates within 21' of NGC 147/185: {len(near)}; matched to Lorenz LPV within 2\": {len(m)}")
if len(m):
    r = m.period_d / m.lorenz_per
    say("  period ratio ours/Lorenz: median", round(float(np.nanmedian(r)), 3),
        "| within 15%:", int((abs(r - 1) < 0.15).sum()), "of", int(r.notna().sum()))
    say(m[["ra", "dec", "w1", "period_d", "lorenz_ngc", "lorenz_id", "lorenz_per", "lorenz_Imag", "lorenz_sep"]]
        .round(3).to_string(index=False))
# Lorenz LPVs bright in Ks that we miss (they have Ksmag for some)
L["Ks"] = pd.to_numeric(L.Ksmag, errors="coerce")
say("Lorenz LPVs with Ks < 16.5:", int((L.Ks < 16.5).sum()), "(our W1 limit 16.5 ~ Ks 17 for K-W1 ~ 0.5)")
(R / "census_xmatch.txt").write_text("\n".join(out_lines) + "\n")
