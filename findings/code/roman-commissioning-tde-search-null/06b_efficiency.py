"""Recovery of the injected nuclear point sources under the frozen rules.
usage: 06b_efficiency.py <field> [--tag inj]      (after 05_select.py <field> <rules> --tag inj)
An injection counts as recovered only in its own epoch pair and with its own sign.  Objects inside the bright-star mask are excluded here
(the mask is an area loss, reported separately).
Output: work/tde/<field>/inj_result.csv  one row per injection: per-filter true magnitude, measured z, pass flag, tier
        work/tde/<field>/eff_filter.csv  per filter and 0.5-mag bin of the injected magnitude: fraction of rows passing S1-S7 at zmin, and at z2min
        work/tde/<field>/eff_object.csv  object-level recovery (tier 1, tier 1 or 2) against blue-filter magnitude, colour class and host nuclear brightness
        work/tde/<field>/eff_summary.txt magnitudes of 50% and 80% recovery"""
import sys, argparse, tdelib as L
from tdelib import np, pd, os, json
ap = argparse.ArgumentParser(); ap.add_argument("field"); ap.add_argument("rules"); ap.add_argument("--tag", default="inj"); a = ap.parse_args()
F = L.FIELDS[a.field]; OUT = L.field_dir(a.field); C = json.load(open(a.rules)); f1, f2 = F["filts"]
T = pd.read_csv(OUT + "/%s_truth.csv" % a.tag); G = pd.read_parquet(OUT + "/sample_gaia.parquet").set_index("oid"); T["masked"] = G.masked.reindex(T.oid).values
R = pd.read_parquet(OUT + "/rows_%s.parquet" % a.tag); R = R[R.kind == "real"]
P = pd.read_parquet(OUT + "/pairs_%s.parquet" % a.tag, columns=["oid", "filt", "ea", "eb", "kind", "m03_a", "m03_b", "z"]); P = P[P.kind == "real"]
cf = OUT + "/cand_%s.csv" % a.tag; Cn = pd.read_csv(cf) if os.path.getsize(cf) > 5 else pd.DataFrame(columns=["kind", "oid", "ea", "eb", "tier", "sign"]); Cn = Cn[Cn.kind == "real"]
key = ["oid", "ea", "eb"]
for f in (f1, f2):
    r = R[R.filt == f][key + ["z", "passed"]].rename(columns={"z": "z_" + f, "passed": "pass_" + f}); T = T.merge(r, on=key, how="left")
    p = P[P.filt == f][key + ["m03_a", "m03_b", "z"]].rename(columns={"z": "zall_" + f}); p["host_" + f] = np.minimum(p.m03_a, p.m03_b); T = T.merge(p[key + ["host_" + f, "zall_" + f]], on=key, how="left")
    T["meas_" + f] = T["zall_" + f].notna(); T["pass_" + f] = T["pass_" + f].fillna(False).astype(bool) & (np.sign(T["z_" + f]) == T.sign)
    T["pass7_" + f] = T["pass_" + f] & (T["z_" + f].abs() >= C["z2min"])
T = T.merge(Cn[key + ["tier", "sign"]].rename(columns={"sign": "csign"}), on=key, how="left"); T["rec1"] = (T.tier == 1) & (T.csign == T.sign); T["rec12"] = (T.tier <= 2) & (T.csign == T.sign)
T["colour"] = T["mag_" + f1] - T["mag_" + f2]; T.to_csv(OUT + "/inj_result.csv", index=False)
U = T[~T.masked.fillna(False)].copy(); bins = np.arange(20.5, 26.51, 0.5); rows = []
for f in (f1, f2):
    u = U[U["meas_" + f]]; u = u.assign(b=pd.cut(u["mag_" + f], np.arange(18.0, 29.01, 0.5)))
    for b, q in u.groupby("b", observed=True):
        if len(q) >= 15: rows.append(dict(filt=f, mag_lo=b.left, mag_hi=b.right, n=len(q), eff=q["pass_" + f].mean(), eff_z2=q["pass7_" + f].mean()))
E1 = pd.DataFrame(rows); E1.to_csv(OUT + "/eff_filter.csv", index=False)
U = U[U["meas_" + f1] | U["meas_" + f2]]; U["b"] = pd.cut(U["mag_" + f1], bins); U["cc"] = pd.cut(U.colour, [-2.2, -1.2, -0.4, 0.6], labels=["blue (< -1.2)", "mid", "red (> -0.4)"])
hostmag = 31.4 - 2.5 * np.log10(np.clip(U["host_" + f2].fillna(U["host_" + f1]), 1, None)); U["hb"] = pd.cut(hostmag, [0, 22.5, 24.0, 25.0, 40], labels=["nucleus < 22.5", "22.5-24", "24-25", "> 25"])
rows = []
for by in ("all", "cc", "hb"):
    for k, q in (U.groupby(["b"], observed=True) if by == "all" else U.groupby(["b", by], observed=True)):
        b = k[0] if isinstance(k, tuple) else k
        if len(q) >= 10: rows.append(dict(by=by, cls="all" if by == "all" else str(k[1]), mag_lo=b.left, mag_hi=b.right, n=len(q), eff_tier1=q.rec1.mean(), eff_tier12=q.rec12.mean()))
E2 = pd.DataFrame(rows); E2.to_csv(OUT + "/eff_object.csv", index=False)
def m_at(df, col, level):
    x = (df.mag_lo + df.mag_hi).values / 2; y = df[col].values
    below = np.where(y < level)[0]
    if len(below) == 0: return np.nan
    i = below[0]
    return x[0] if i == 0 else float(x[i - 1] + (y[i - 1] - level) / max(y[i - 1] - y[i], 1e-9) * (x[i] - x[i - 1]))
with open(OUT + "/eff_summary.txt", "w") as fo:
    def w(s): print(s); fo.write(s + "\n")
    w("%s: %d injections, %d outside the bright-star mask and measured in at least one filter" % (a.field, len(T), len(U)))
    for f in (f1, f2):
        e = E1[E1.filt == f]; w("%s per-filter cuts S1-S7: plateau (brightest three bins) %.2f ; 50%% at AB %.2f ; 80%% at AB %.2f ; with |z| >= %g: 50%% at AB %.2f" % (f, e.eff.head(3).mean(), m_at(e, "eff", 0.5), m_at(e, "eff", 0.8), C["z2min"], m_at(e, "eff_z2", 0.5)))
    for by, cls in E2[["by", "cls"]].drop_duplicates().itertuples(index=False):
        e = E2[(E2.by == by) & (E2.cls == cls)]; w("object level, %s: tier 1 or 2 plateau %.2f ; 50%% at %s AB %.2f ; 80%% at %.2f ; tier 1 alone 50%% at %.2f" % (cls, e.eff_tier12.head(3).mean(), f1, m_at(e, "eff_tier12", 0.5), m_at(e, "eff_tier12", 0.8), m_at(e, "eff_tier1", 0.5)))
print(E1.round(3).to_string(index=False)); print(E2[E2.by == "all"].round(3).to_string(index=False))
