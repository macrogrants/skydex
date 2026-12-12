"""Stage A: catalogue-level selection of T/Y-dwarf candidates in one field, from the master catalogue. The rules and thresholds are
read from work/ucd/RULES.json (written with RULES_preregistered_<date>.txt before any candidate was looked at).
usage: 11_select.py <field> [--tag T] [--noise-mc N]
Output: work/ucd/<field>/stageA_cutflow<tag>.txt, stageA_candidates<tag>.csv; with --noise-mc N also the expected number of
objects scattered into the selection by photometric noise alone (control b)."""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from ucdlib import *
import json, re
from pixlib import in_quad
args = sys.argv[1:]; tag = ""; nmc = 0
if "--tag" in args: i = args.index("--tag"); tag = "_" + args[i + 1]; del args[i:i + 2]
if "--noise-mc" in args: i = args.index("--noise-mc"); nmc = int(args[i + 1]); del args[i:i + 2]
field = args[0]; D = W + "/" + field
R = json.load(open(W + "/RULES.json"))["stageA"]
M = pd.read_parquet(D + "/master.parquet")
filts = sorted(c[2:] for c in M.columns if re.match(r"f_f\d\d\d$", c))
need = ["f106", "f129", "f158"]
if not all(f in filts for f in need): sys.exit("field lacks one of F106/F129/F158: " + " ".join(filts))
for f in filts:
    M["m_" + f] = abmag(M["f_" + f]); M["sn_" + f] = M["f_" + f] / M["e_" + f]


def stage_a(M, flux=None):
    """returns ordered dict of boolean masks (cumulative logic is applied by the caller). flux: optional dict of perturbed fluxes."""
    g = lambda f: (flux[f] if flux is not None else M["f_" + f].values)
    with np.errstate(invalid="ignore", divide="ignore"):
        m = {f: 31.4 - 2.5 * np.log10(g(f)) for f in filts}
        sn129 = g("f129") / M.e_f129.values
    det = {f: (M["n_" + f].values >= 1) & (g(f) > 0) for f in filts}
    c = {}
    c["P1 detected in F106, F129 and F158"] = det["f106"] & det["f129"] & det["f158"]
    c["P2 >= %d distinct detector positions" % R["ndpos_min"]] = M.ndpos.values >= R["ndpos_min"]
    c["P3 S/N(F129) >= %g" % R["sn129_min"]] = sn129 >= R["sn129_min"]
    c["P4 one catalogue row per exposure (n == nexp)"] = M.n.values == M.nexp.values
    c["P5 >= %g px from a detector edge in every detection" % R["edge_min"]] = M.edge_min.values >= R["edge_min"]
    c["K1 F129-F158 < %g" % R["c_129_158_max"]] = (m["f129"] - m["f158"]) < R["c_129_158_max"]
    if R.get("k1_nsig", 0) > 0:        # amendment 1: the K1 colour must be below the threshold by k1_nsig times its own error
        with np.errstate(invalid="ignore", divide="ignore"):
            ec = 1.0857 * np.hypot(M.e_f129.values / g("f129"), M.e_f158.values / g("f158"))
        c["K1s (F129-F158) below the K1 threshold by >= %g sigma" % R["k1_nsig"]] = (R["c_129_158_max"] - (m["f129"] - m["f158"])) >= R["k1_nsig"] * ec
    c["K2 %g < F106-F129 < %g" % (R["c_106_129_min"], R["c_106_129_max"])] = ((m["f106"] - m["f129"]) > R["c_106_129_min"]) & ((m["f106"] - m["f129"]) < R["c_106_129_max"])
    if "f087" in filts: c["V1 not (detected in F087 with F087-F106 < %g)" % R["c_087_106_min"]] = ~(det["f087"] & ((m["f087"] - m["f106"]) < R["c_087_106_min"]))
    if "f062" in filts: c["V2 not (detected in F062 with F062-F106 < %g)" % R["c_062_106_min"]] = ~(det["f062"] & ((m["f062"] - m["f106"]) < R["c_062_106_min"]))
    if "f184" in filts: c["V3 not (detected in F184 with F129-F184 > %g)" % R["c_129_184_max"]] = ~(det["f184"] & ((m["f129"] - m["f184"]) > R["c_129_184_max"]))
    return c


c = stage_a(M); keep = np.ones(len(M), bool); lines = ["field %s  objects %d  filters %s" % (field, len(M), " ".join(filts))]
for k, v in c.items():
    keep &= v; lines.append("%-70s %9d" % (k, keep.sum()))
S = M[keep].copy()
# coverage of the veto filters at the candidate positions (an undetected filter only counts if the position was observed)
FP = pd.read_csv(D + "/footprints.csv"); E = pd.read_csv(D + "/exposures.csv"); N = pd.read_csv(D + "/noise.csv")
polys = [np.array(re.findall(r"-?\d+\.\d+", s), float).reshape(-1, 2) for s in FP.s_region]
sig = N.set_index(["ie", "det"]).sig_psf
for f in filts: S["ncov_" + f] = 0; S["lim5_" + f] = np.nan
if len(S):
    best = {f: np.full(len(S), np.inf) for f in filts}
    for k, p in enumerate(polys):
        ins = in_quad(p, S.ra.values, S.dec.values, margin_arcsec=4.0)
        if not ins.any(): continue
        f = FP.filt.values[k]; S.loc[S.index[ins], "ncov_" + f] += 1
        sg = sig.get((FP.ie.values[k], FP.det.values[k]), np.nan)
        if np.isfinite(sg): best[f][ins] = np.minimum(best[f][ins], sg)
    for f in filts: S["lim5_" + f] = abmag(5 * np.where(np.isfinite(best[f]), best[f], np.nan))
    cov = np.ones(len(S), bool)
    for f in ("f087", "f184"):
        if f in filts: cov &= S["ncov_" + f].values >= 1
    lines.append("%-70s %9d" % ("C1 position covered by >= 1 exposure in F087 and in F184", cov.sum()))
    S = S[cov].copy()
S["name"] = ["RUC J%s" % __import__("astropy.coordinates", fromlist=["SkyCoord"]).SkyCoord(a, b, unit="deg").to_string("hmsdms", sep="", precision=1).replace(" ", "") for a, b in zip(S.ra, S.dec)] if len(S) else []
S["field"] = field
cols = ["name", "field", "rid", "ra", "dec", "mjd", "n", "nexp", "ndpos", "nep", "nn", "edge_min"] + sum([["n_" + f, "ncov_" + f, "m_" + f, "sn_" + f, "lim5_" + f] for f in filts], []) + \
       ["ext_f129", "sharp_f129", "fwhm_f129", "ap2_f129", "ap4_f129", "eap2_f129", "eap4_f129", "frac_imflag0"]
S[[c_ for c_ in cols if c_ in S]].to_csv(D + "/stageA_candidates%s.csv" % tag, index=False)
if nmc:
    # control b: photometric noise alone. Every object passing P1-P5 that FAILS the colour/veto cuts is perturbed by its own
    # catalogue errors; the mean number that then pass is the expected count of noise-scattered contaminants.
    rng = np.random.default_rng(1062); pre = np.ones(len(M), bool)
    for k, v in [kv for kv in c.items() if kv[0].startswith('P')]: pre &= v
    base = pre & ~keep; Mb = M[base].reset_index(drop=True); cnt = []
    for it in range(nmc):
        fl = {f: Mb["f_" + f].values + rng.standard_normal(len(Mb)) * np.nan_to_num(Mb["e_" + f].values, nan=0.0) for f in filts}
        cc = stage_a(Mb, fl); kk = np.ones(len(Mb), bool)
        for v in cc.values(): kk &= v
        cnt.append(int(kk.sum()))
    lines.append("control b (noise scatter): %d objects pass P1-P5 but fail the colour/veto cuts; after perturbing their fluxes by the catalogue errors, %d draws give %.2f +/- %.2f passing per draw"
                 % (base.sum(), nmc, np.mean(cnt), np.std(cnt)))
open(D + "/stageA_cutflow%s.txt" % tag, "w").write("\n".join(lines) + "\n"); print("\n".join(lines))
