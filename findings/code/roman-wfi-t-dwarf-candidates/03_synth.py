"""Synthetic AB colours of ultracool dwarfs and of the contaminants in the Roman WFI filters (and Euclid, VISTA, DECam, HSC,
WISE, IRAC, NIRCam), all from spectra and filter curves fetched by 01/02/02b.
Output: work/ucd/synth/template_mags.csv (one row per template; magnitudes in an arbitrary common normalisation, i.e. colours),
        dwarf_colours_by_type.csv, check_vs_sanghi2024.csv, absmag_by_type.csv, figures."""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from synlib import *
import glob, re, gzip
from astropy.io import fits
T = W + "/templates"; O = W + "/synth"; os.makedirs(O, exist_ok=True)
rows = []

# ---------------- SpeX Prism Library ----------------
sel = pd.read_csv(T + "/spex/selected.csv")
for _, r in sel[sel.fetched].iterrows():
    try:
        with fits.open(T + "/spex/fits/" + r.FILENAME + ".gz") as h: d = np.asarray(h[0].data, float)
    except Exception as e:
        continue
    wl = d[0] * 1e4; fl = d[1]; ok = np.isfinite(wl) & np.isfinite(fl) & (wl > 0)
    if ok.sum() < 100: continue
    snr = np.nanmedian(d[1][(d[0] > 1.2) & (d[0] < 1.3)] / d[2][(d[0] > 1.2) & (d[0] < 1.3)]) if d.shape[0] > 2 else np.nan
    mg = all_mags(wl[ok], fl[ok])
    rows.append(dict(kind="spex", name=str(r.NAME), file=r.FILENAME, sptn=r.sptn, lit_type=r.LIT_TYPE, is_std=bool(r.is_std), snr_j=snr,
                     lumclass=r.LUMINOSITY_CLASS, metclass=r.METALLICITY_CLASS, gravclass=r.GRAVITY_CLASS_NIR, binary=r.BINARY, **mg))
print("spex", len(rows), flush=True)

# ---------------- model atmospheres (SVO): ATMO 2020, BT-Settl CIFIST ----------------
idx = []                                   # index from the files present (complete downloads only; *.part are ignored)
for f in sorted(glob.glob(T + "/svo/*/*_t*_g*.txt")):
    g = re.search(r"/([^/]+)_t(\d+)_g([\d.]+)\.txt$", f)
    idx.append(dict(model=g.group(1), teff=float(g.group(2)), logg=float(g.group(3)), file=os.path.relpath(f, W)))
idx = pd.DataFrame(idx); idx.to_csv(O + "/model_index_used.csv", index=False)
for _, r in idx.iterrows():
    try:
        d = np.loadtxt(W + "/" + r.file, comments="#")
    except Exception as e:
        print("skip", r.file, e); continue
    wl = d[:, 0]; fl = d[:, 1]
    m = (wl > 3000) & (wl < 6.0e4); wl = wl[m]; fl = fl[m]
    if len(wl) > 60000:           # thin very high resolution models by block-averaging (flux-conserving for broad filters)
        k = len(wl) // 30000; n = (len(wl) // k) * k
        wl = wl[:n].reshape(-1, k).mean(1); fl = fl[:n].reshape(-1, k).mean(1)
    rows.append(dict(kind=r.model, name="%s T%d g%.1f" % (r.model, r.teff, r.logg), teff=r.teff, logg=r.logg, **all_mags(wl, fl)))
print("models", len(idx), flush=True)

# ---------------- reddened stars ----------------
std = sel[sel.is_std & sel.fetched]
base = []
for spt in (0.0, 3.0, 6.0):
    q = std[std.sptn == spt]
    if len(q):
        with fits.open(T + "/spex/fits/" + q.FILENAME.iloc[0] + ".gz") as h: d = np.asarray(h[0].data, float)
        ok = np.isfinite(d[0]) & np.isfinite(d[1]); base.append(("M%d std" % spt, d[0][ok] * 1e4, d[1][ok]))
for teff in (3000, 3500, 4000):
    q = idx[(idx.model == "bt-settl-cifist") & (idx.teff == teff)]
    if len(q):
        d = np.loadtxt(W + "/" + q.file.iloc[0], comments="#"); m = (d[:, 0] > 3000) & (d[:, 0] < 6e4)
        wl = d[m, 0]; fl = d[m, 1]; k = max(len(wl) // 30000, 1); n = (len(wl) // k) * k
        base.append(("BT-Settl %d K" % teff, wl[:n].reshape(-1, k).mean(1), fl[:n].reshape(-1, k).mean(1)))
g = np.arange(3000.0, 6.0e4, 10.0)
for teff in (5000, 10000):
    base.append(("blackbody %d K" % teff, g, planck_flam(g, teff)))
for nm, wl, fl in base:
    for av in np.arange(0, 14.01, 1.0):
        rows.append(dict(kind="reddened_star", name="%s Av=%g" % (nm, av), base=nm, av=av, **all_mags(wl, redden(wl, fl, av))))
print("reddened stars", flush=True)

# ---------------- galaxies (EAZY FSPS templates) ----------------
for i in range(1, 13):
    d = np.loadtxt(T + "/eazy/tweak_fsps_QSF_12_v3_%03d.dat" % i, comments="#")
    wl0 = d[:, 0]; fl0 = d[:, 1]; m = (wl0 > 500) & (wl0 < 8e4); wl0 = wl0[m]; fl0 = fl0[m]
    for z in np.arange(0.0, 9.01, 0.05):
        wl = wl0 * (1 + z); fl = fl0 * madau_igm(wl, z)
        for av in (0.0, 1.0, 2.0, 3.0):
            rows.append(dict(kind="galaxy", name="eazy%02d z=%.2f Av=%g" % (i, z, av), base="eazy%02d" % i, z=round(z, 2), av=av,
                             **all_mags(wl, redden(wl0, fl, av) if av else fl, ROMAN + ["euclid_vis", "euclid_y", "euclid_j", "euclid_h", "decam_z", "vista_j", "vista_ks", "wise_w1", "wise_w2", "irac_1", "irac_2"])))
print("galaxies", flush=True)

# ---------------- quasars (Selsing et al. 2016 composite, 1000-11350 A rest) ----------------
d = np.loadtxt(T + "/qso/Selsing2015.dat", comments="#")
wl0 = d[:, 0]; fl0 = d[:, 1]
# extend to the blue with a flat f_lambda continuation at the 1000-1050 A level (absorbed by the IGM at z > 5 anyway)
wl0 = np.r_[np.arange(500.0, wl0[0], 2.0), wl0]; fl0 = np.r_[np.full(len(wl0) - len(fl0), np.median(fl0[:50])), fl0]
for z in np.arange(4.5, 9.01, 0.05):
    wl = wl0 * (1 + z); fl = fl0 * madau_igm(wl, z)
    for av in (0.0, 0.5, 1.0):
        rows.append(dict(kind="quasar", name="selsing z=%.2f Av=%g" % (z, av), z=round(z, 2), av=av,
                         **all_mags(wl, redden(wl0, fl, av) if av else fl, ROMAN + ["euclid_vis", "euclid_y", "euclid_j", "euclid_h", "decam_z", "vista_j", "vista_ks"])))
print("quasars", flush=True)
Tm = pd.DataFrame(rows); Tm.to_csv(O + "/template_mags.csv", index=False)

# ---------------- summaries ----------------
S = Tm[(Tm.kind == "spex")].copy()
S["dw"] = ~(S.lit_type.astype(str).str.contains("sd|esd|usd|:|pec|\\+|VL-G|INT-G|beta|gamma|delta", regex=True)) & ~(S.binary.astype(str) == "Y") & (S.snr_j > 20)
cols = [("f087", "f106"), ("f106", "f129"), ("f129", "f158"), ("f158", "f184"), ("f184", "f213"), ("f106", "f158"), ("f129", "f184"), ("f129", "f146"), ("f146", "f158"),
        ("euclid_y", "euclid_j"), ("euclid_j", "euclid_h"), ("f129", "euclid_j"), ("f158", "euclid_h"), ("f106", "euclid_y"), ("decam_z", "f106"), ("f129", "vista_j"), ("vista_j", "vista_ks"), ("f129", "twomass_j")]
out = []
for t in np.arange(0, 30, 1.0):
    q = S[S.dw & (S.sptn >= t) & (S.sptn < t + 1)]
    rec = dict(spt="MLT"[int(t // 10)] + "%d" % (t % 10), sptn=t, n=len(q))
    for a, b in cols:
        v = (q[a] - q[b]).dropna()
        if len(v): rec["%s-%s" % (a, b)] = round(v.median(), 3); rec["%s-%s_lo" % (a, b)] = round(v.quantile(0.16), 3); rec["%s-%s_hi" % (a, b)] = round(v.quantile(0.84), 3)
    out.append(rec)
B = pd.DataFrame(out); B.to_csv(O + "/dwarf_colours_by_type.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60)
print(B[["spt", "n"] + ["%s-%s" % c for c in cols[:9]]].to_string())
A = Tm[Tm.kind.str.startswith("atmo")].copy()
for a, b in cols[:5] + [("f062", "f087"), ("euclid_vis", "f106"), ("f158", "wise_w1"), ("wise_w1", "wise_w2")]: A["%s-%s" % (a, b)] = (A[a] - A[b]).round(2)
print(A[(A.logg == 5.0)][["name"] + [c for c in A.columns if "-" in c and c != "name"]].to_string())

# ---------------- published Roman synthetic photometry (Sanghi et al. 2024): check and absolute magnitudes ----------------
P = pd.read_csv(W + "/ext/JWST-Euclid-Roman-synth-phot.csv")


def num(s):
    g = re.match(r"\s*([MLTY])\s*(\d+(\.\d+)?)", str(s))
    return np.nan if not g else {"M": 0, "L": 10, "T": 20, "Y": 30}[g.group(1)] + float(g.group(2))
P["sptn"] = pd.to_numeric(P["Spectral Type"], errors="coerce")      # numeric in the published table: 10 = L0, 20 = T0
chk = []
for t in np.arange(6, 30, 1.0):
    q = P[(P.sptn >= t) & (P.sptn < t + 1)]; rec = dict(spt="MLT"[int(t // 10)] + "%d" % (t % 10), n_sanghi=len(q), n_here=int(B.loc[B.sptn == t, "n"].iloc[0]))
    for a, b in [("f106", "f129"), ("f129", "f158"), ("f158", "f184"), ("f184", "f213")]:
        v = (q["Roman_" + a.upper()] - q["Roman_" + b.upper()]).dropna(); k = "%s-%s" % (a, b)
        rec[k + "_sanghi"] = round(v.median(), 3) if len(v) else np.nan; rec[k + "_here"] = B.loc[B.sptn == t, k].iloc[0] if k in B else np.nan
        rec[k + "_diff"] = round(rec[k + "_here"] - rec[k + "_sanghi"], 3) if len(v) else np.nan
    for a, b in [("euclid_y", "euclid_j"), ("euclid_j", "euclid_h")]:
        v = (q["Euclid_%sE" % a[-1].upper()] - q["Euclid_%sE" % b[-1].upper()]).dropna(); k = "%s-%s" % (a, b)
        rec[k + "_sanghi"] = round(v.median(), 3) if len(v) else np.nan; rec[k + "_here"] = B.loc[B.sptn == t, k].iloc[0] if k in B else np.nan
    chk.append(rec)
C = pd.DataFrame(chk); C.to_csv(O + "/check_vs_sanghi2024.csv", index=False)
print(C[["spt", "n_sanghi", "n_here"] + [c for c in C.columns if c.endswith("_diff")]].to_string())
# absolute magnitudes in Roman bands from the published apparent magnitudes and parallaxes (field objects, parallax S/N > 10)
P["dm"] = 5 * np.log10(100.0 / P.plx)       # plx in mas -> distance modulus = 5 log10(d/10 pc), d = 1000/plx pc
Pq = P[(P.plx / P.plx_err > 10) & (P["Age Category"].astype(str).str.lower().isin(["field", "nan", ""]) | P["Age Category"].isna())]
print("age categories", P["Age Category"].value_counts(dropna=False).to_dict())
ab = []
for t in np.arange(6, 30, 1.0):
    q = Pq[(Pq.sptn >= t) & (Pq.sptn < t + 1)]; rec = dict(spt="MLT"[int(t // 10)] + "%d" % (t % 10), sptn=t, n=len(q))
    for b in ("F106", "F129", "F158", "F184", "F213"):
        v = (q["Roman_" + b] - q.dm).dropna()
        if len(v) >= 2: rec["M_" + b] = round(v.median(), 2); rec["M_%s_sd" % b] = round(1.4826 * np.median(np.abs(v - v.median())), 2)
    ab.append(rec)
AB = pd.DataFrame(ab); AB.to_csv(O + "/absmag_by_type.csv", index=False); print(AB.to_string())
