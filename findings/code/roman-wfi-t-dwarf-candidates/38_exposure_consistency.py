"""Second part of the latent-image test: the signature. A latent image is absent in the first exposure of a dither
sequence and present in the later ones; a real source is present in every exposure that covers it. For every stage-B
survivor and each of F106, F129 and F158: the weighted mean forced flux over all exposures, then every exposure in which
that mean predicts S/N >= 6: it is "missing" if the measured S/N there is below 2.5.
usage: 38_exposure_consistency.py <tag>     Output: work/ucd/final/exposure_consistency_<tag>.csv and a summary line"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from ucdlib import *
import glob
tag = sys.argv[1]; V = pd.read_csv(W + "/visual_%s.csv" % tag); rows = []
for sb in sorted(glob.glob(W + "/*/stageB_%s.csv" % tag)):
    D = os.path.dirname(sb); field = os.path.basename(D); S = pd.read_csv(sb).merge(V, on="name", how="left"); S = S[S.pass_B & ~S.verdict.astype(str).str.startswith("reject")]
    F = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(D + "/forced_%s_*.parquet" % tag))], ignore_index=True); F = F[(F.kind == "cand") & F.name.isin(S.name) & np.isfinite(F.f02) & (F.e02 > 0)].drop_duplicates(["name", "ie", "det"])
    for name, g in F.groupby("name"):
        rec = dict(name=name, field=field, n_expected=0, n_missing=0, missing="")
        for f in ("f106", "f129", "f158"):
            q = g[g.filt == f]
            if len(q) < 2: continue
            w = 1 / q.e02.values ** 2; fbar = float((w * q.f02.values).sum() / w.sum()); exp_sn = fbar / q.e02.values; sn = q.f02.values / q.e02.values; k = exp_sn >= 6
            rec["n_expected"] += int(k.sum()); m = k & (sn < 2.5); rec["n_missing"] += int(m.sum()); rec["chi2_const_" + f] = round(float((w * (q.f02.values - fbar) ** 2).sum()), 1); rec["nexp_" + f] = len(q)
            if m.any(): rec["missing"] += " ".join("%s:%s(expected %.0f, measured %.1f)" % (f, e, a, b) for e, a, b in zip(q.exp.values[m], exp_sn[m], sn[m])) + " "
        rows.append(rec)
X = pd.DataFrame(rows); X.to_csv(W + "/final/exposure_consistency_%s.csv" % tag, index=False)
print("stage-B survivors kept by eye: %d; exposures in F106, F129, F158 where the mean flux predicts S/N >= 6: %d; of these with measured S/N < 2.5: %d, in %d objects" % (len(X), X.n_expected.sum(), X.n_missing.sum(), int((X.n_missing > 0).sum())))
print(X[X.n_missing > 0][["name", "field", "n_expected", "n_missing", "missing"]].to_string(index=False))
