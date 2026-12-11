"""After the catalogue-stage selection: freeze the survivor list, match known variables (S2), measure how often the
achromatic requirement rejects catalogued variables, and write the input list for the VVV stage (S3).
Output: work/bulge2/select/survivors.csv (frozen list: class A a6, class B odd-E2 b4, class C c1, real mode),
        work/bulge2/select/variables_achromatic.csv, work/bulge2/select/s3_input.csv"""
import os, sys, numpy as np, pandas as pd
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
BRIGHT = os.environ.get("BULGE2_CHANNEL", "") == "bright"      # amendment 3 channel (not blind)
SEL = os.path.join(WORK, "select_bright" if BRIGHT else "select"); PRE = "BR" if BRIGHT else "B2"
A = pd.read_csv(os.path.join(SEL, "pass_A.csv")); B = pd.read_csv(os.path.join(SEL, "pass_B.csv"))
C = pd.read_csv(os.path.join(SEL, "pass_C.csv")) if os.path.exists(os.path.join(SEL, "pass_C.csv")) else pd.DataFrame()
a = A[(A["mode"] == "real") & A.a6].assign(cls="A"); b = B[(B["mode"] == "oddE2") & B.b4].assign(cls="B")
c = C[C["mode"] == "real"].assign(cls="C") if len(C) else C
S = pd.concat([a, b, c], ignore_index=True)
S["cls"] = S.groupby(["tile", "idx"]).cls.transform(lambda x: "".join(sorted(set(x))))
S["tier"] = S.groupby(["tile", "idx"]).tier.transform("min")
S = S.drop_duplicates(["tile", "idx"]).reset_index(drop=True)
V = pd.read_csv(os.path.join(WORK, "known_variables.csv"), low_memory=False)
vt = cKDTree(np.c_[V.ra * C0, V.dec] * 3600)
def vmatch(ra, dec, r=1.0):
    d, j = vt.query(np.c_[ra * C0, dec] * 3600, distance_upper_bound=r); m = np.isfinite(d); j = np.where(m, j, 0)
    return m, np.where(m, V.name.values[j], ""), np.where(m, V.src.values[j] + ":" + V.cls.values[j].astype(str), ""), np.where(m, d, np.nan)
S["known_var"], S["var_name"], S["var_cls"], S["var_sep"] = vmatch(S.ra.values, S.dec.values)
S["id"] = [f"{PRE}_{t}_{i}" for t, i in zip(S.tile, S.idx)]
S.to_csv(os.path.join(SEL, "survivors.csv"), index=False)
print("frozen survivor list:", len(S)); print(S.groupby(["cls", "tier"]).agg(n=("id", "size"), known_var=("known_var", "sum")).to_string())
# --- how the achromatic requirement treats catalogued variables
G = pd.read_csv(os.path.join(SEL, "pass_sig213.csv"))
G["known"], G["vname"], G["vcls"], _ = vmatch(G.ra.values, G.dec.values)
def grp(v):
    v = v.upper()
    if v == "": return "not catalogued"
    if "LPV:M" in v or v.endswith(":M") or "OCVS:LPV" in v or v.endswith(":M:") or "SR|M" in v: return "Mira"
    if "O3LPV" in v or ":SR" in v or ":L" in v or "LPV" in v: return "SR/OSARG/LPV"
    if "ECL" in v or ":E" in v or "ELL" in v: return "eclipsing/ellipsoidal"
    if "RR" in v or "CEP" in v or "DSCT" in v: return "RR Lyr/Cepheid/dSct"
    return "other"
G["grp"] = G.vcls.map(grp)
with np.errstate(all="ignore"):
    G["has184"] = np.isfinite(G.D184); G["ratio"] = G.D184 / G.D213
    G["has062"] = np.isfinite(G.D062) & np.isfinite(G.s062); G["ratio062"] = G.D062 / G.D213
rows = []
for tier, m in (("T1 (|D213|>=0.3)", G.D213.abs() >= 0.3), ("T2 (0.1-0.3)", G.D213.abs() < 0.3)):
    for g, d in G[m].groupby("grp"):
        rows.append(dict(tier=tier, group=g, n_sig_F213=len(d), pass_A1_F184_confirms=d.a1.mean(), pass_A2_achromatic_F184=d.a2.mean(), n_with_F062=int((d.a2 & d.has062).sum()),
                         pass_A3_given_F062=(d.a3 & d.has062).sum() / max(1, (d.a2 & d.has062).sum()), pass_all=d.a6.mean(), med_ratio_F184=d.ratio.median(), med_ratio_F062=d[d.has062].ratio062.median()))
T = pd.DataFrame(rows); T.to_csv(os.path.join(SEL, "variables_achromatic.csv"), index=False)
pd.set_option("display.width", 250); print("\nstars with a significant F213 change 10-08 -> 10-19, by catalogue class: fraction passing the achromatic cuts"); print(T.round(3).to_string(index=False))
keep = ["id", "tile", "idx", "ra", "dec", "cls", "tier", "ref_F213", "known_var", "var_name", "var_cls"] + [f"r_F213_{e}" for e in ("E1", "E2", "E3", "E5")]
S[keep].to_csv(os.path.join(SEL, "s3_input.csv"), index=False)
