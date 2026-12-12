"""Stage A: catalogue-level dropout preselection on the master lists (04_master.py), with the two noise controls run through the same code.
Rules are read from work/highz/RULES_stageA.json (written before any candidate was looked at; see work/highz/RULES_2026-12-12.md).
  real      : true filter labels
  reversed  : filter labels mirrored within the filters of the program (bluest <-> reddest, ...), then the same rules
  scrambled : filter labels of each source randomly permuted among the filters covering it (fixed seed), then the same rules
The relabelling of each source is stored (column relabel: "true>label;...") and re-applied to the pixel photometry in stage B.
Efficiency precut (amendment 2 of the rules file; implied by rule B2 of stage B, applied with a margin): the reference red flux must be
at least `precut_margin` (0.6) times the flux needed for the break of class D to be measurable against the 2-sigma limit of D, where the
noise of D is the median catalogue error (r = 0.2 arcsec, all visits combined) of the D-detected sources of the same cell, and both fluxes
are corrected with the catalogue's encircled-energy fractions.  Cells with fewer than 5 D-detected sources give no class-D source.
A source of class D (drop filter D) needs:
  - D covered by at least one visit coadd; every covered filter at or blueward of D either has no catalogue detection within 0.25 arcsec
    in any visit, or a catalogue flux (r = 0.2 arcsec) below `blue_ratio` times the flux of the red filter with the highest S/N;
  - red evidence in filters redward of D: two different filters each with catalogue S/N >= `sn_red` and present in at least
    min(2, number of covering visits) visit catalogues, or one filter with S/N >= `sn_red` in two different visits (amendment 3);
  - no catalogue detection at S/N >= `blue_cat_sn` in a filter blueward of D; catalogue red colours not redder than the B4 limits by
    more than `b4_nsig` sigma (amendment 3).
The column p1 lists the TRUE filters to be measured first in the pixels (those whose label is D or bluer).
usage: 05_preselect.py <prog> [<prog> ...]
outputs: work/highz/presel/<prog>_{real,reversed,scrambled}.csv ; work/highz/presel/counts.csv (updated)"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob, json, numpy as np, pandas as pd
sys.path.insert(0, "code/highz"); import cellwcs
RU = json.load(open("work/highz/RULES_stageA.json")); RB = json.load(open("work/highz/RULES_stageB.json")); EE = json.load(open("work/highz/ee_fractions.json"))
ORDER = ["f062", "f087", "f106", "f129", "f158", "f184", "f213"]
COLS = ["ncov_", "ndet_", "nsn5_", "f2_", "e2_", "f4_", "e4_", "snmax_", "sig_", "ee_", "fwhm_", "r50_"]
os.makedirs("work/highz/presel", exist_ok=True)
def select(M, drops, tag):
    n = len(M); F = {}; E = {}; cov = {}; ndet = {}; nsn5 = {}
    for f in ORDER:
        z = pd.Series(0, index=M.index)
        cov[f] = M.get("ncov_" + f, z).to_numpy() > 0; ndet[f] = M.get("ndet_" + f, z).to_numpy(); nsn5[f] = M.get("nsn5_" + f, z).to_numpy()
        F[f] = np.nan_to_num(M.get("f2_" + f, pd.Series(np.nan, index=M.index)).to_numpy("f8"), nan=0.0)
        e = M.get("e2_" + f, pd.Series(np.nan, index=M.index)).to_numpy("f8"); E[f] = np.where(np.isfinite(e) & (e > 0), e, np.inf)
    cls = np.full(n, "", dtype=object); ref = np.full(n, "", dtype=object)
    for D in drops:
        if "ncov_" + D not in M: continue
        d = ORDER.index(D); blue = ORDER[:d + 1]; red = [f for f in ORDER[d + 1:] if "ee_" + f in M]
        if not red: continue
        sn = np.array([np.where(cov[f] & (ndet[f] > 0), F[f] / E[f], 0.0) for f in red])
        # red evidence: two different red filters, each with stack S/N >= sn_red and present in at least min(2, covering visits) visit catalogues
        # (a source seen in one visit out of several is a per-visit artefact or a transient: it cannot pass rules B1/B5); or one filter
        # with S/N >= sn_red in two different visits
        ncv = {f: M["ncov_" + f].to_numpy() for f in red}
        rep = np.array([(sn[i] >= RU["sn_red"]) & (ndet[f] >= np.minimum(2, ncv[f])) for i, f in enumerate(red)])
        red_ok = (rep.sum(axis=0) >= 2)
        if D == "f129": red_ok |= np.array([nsn5[f] >= 2 for f in red]).any(axis=0)       # one-filter branch only where few red filters exist (amendment 6)
        ibest = sn.argmax(axis=0); fref = np.array([F[f] for f in red])[ibest, np.arange(n)]
        blue_ok = cov[D].copy()
        # efficiency precut: could the break of class D be measured at all?
        eeref = np.array([M["ee_" + f].to_numpy("f8") for f in red])[ibest, np.arange(n)]
        need = np.array([10 ** (0.4 * RB["break_min"][D].get(f, 99.0)) for f in red])[ibest]
        lim = 2 * M["sig_" + D].to_numpy("f8") / M["ee_" + D].to_numpy("f8")
        blue_ok &= np.isfinite(lim) & (fref / eeref >= RU["precut_margin"] * need * lim)
        # amendment 6: image at least as wide as the PSF in the reference filter (hot pixels and cosmic-ray residuals are sharper), and
        # present in at least half of the visit coadds of the reference filter that cover it
        fw = np.array([M["fwhm_" + f].to_numpy("f8") for f in red])[ibest, np.arange(n)]; r5 = np.array([M["r50_" + f].to_numpy("f8") for f in red])[ibest, np.arange(n)]
        blue_ok &= (fw >= RU["fwhm_min"]) & (r5 >= RU["r50_min"])
        ndr = np.array([ndet[f] for f in red])[ibest, np.arange(n)]; ncr = np.array([ncv[f] for f in red])[ibest, np.arange(n)]
        blue_ok &= ndr >= RU["detfrac_min"] * ncr
        # bright limit (amendment 4): reference magnitude from the catalogue r = 0.2 arcsec flux corrected for encircled energy
        blue_ok &= (fref / eeref) >= 10 ** (0.4 * (31.4 - RU["mag_ref_max"]))
        # drop filter: undetected in the catalogue or below blue_ratio of the reference flux
        blue_ok &= (ndet[D] == 0) | (F[D] < RU["blue_ratio"] * fref)
        # filters blueward of D (or D itself when none is covered): no catalogue detection at S/N >= blue_cat_sn (cannot pass rule B3)
        anyblue = np.zeros(n, bool)
        for b in blue[:-1]:
            blue_ok &= (~cov[b]) | (ndet[b] == 0) | (F[b] / E[b] < RU["blue_cat_sn"]); anyblue |= cov[b]
        blue_ok &= anyblue | (ndet[D] == 0) | (F[D] / E[D] < RU["blue_cat_sn"])
        # red continuum (rule B4 applied to catalogue fluxes): reject only when redder than the B4 limit by more than b4_nsig sigma
        def colour(a, b):
            if a not in red or b not in red: return None
            k = cov[a] & cov[b] & (ndet[a] > 0) & (ndet[b] > 0) & (F[a] / E[a] >= 3) & (F[b] / E[b] >= 3)
            fa, fb = F[a] / M["ee_" + a].to_numpy("f8"), F[b] / M["ee_" + b].to_numpy("f8")
            with np.errstate(invalid="ignore", divide="ignore"):
                c = -2.5 * np.log10(fa / fb); ec = 1.0857 * np.hypot(E[a] / F[a], E[b] / F[b])
            return k, c, ec
        c1 = colour("f129", "f158"); c2 = colour("f158", "f184")
        if c2 is not None: blue_ok &= ~(c2[0] & (c2[1] - RU["b4_nsig"] * c2[2] > RB["red_max_158_184"]))
        if c1 is not None and D in RB["red_max_129_158"]:
            use = c1[0] if D == "f087" else (c1[0] & ~(c2[0] if c2 is not None else False))
            blue_ok &= ~(use & (c1[1] - RU["b4_nsig"] * c1[2] > RB["red_max_129_158"][D]))
        ok = red_ok & blue_ok & (cls == "")
        cls[ok] = D; ref[ok] = np.array(red, dtype=object)[ibest[ok]]
    k = cls != ""; out = M[k].copy(); out["drop"] = cls[k]; out["ref"] = ref[k]; out["mode"] = tag
    return out
def relabel(M, have, mapping_rows):
    """mapping_rows: int array [n, nf]; column j of the output takes the data of filter index mapping_rows[i, j] (within `have`)"""
    S = M.copy()
    for c in COLS:
        A = np.array([M[c + f].to_numpy() for f in have]).T
        B_ = np.take_along_axis(A, mapping_rows, axis=1)
        for j, f in enumerate(have): S[c + f] = B_[:, j]
    return S
rng = np.random.default_rng(20261212); counts = []
for prog in sys.argv[1:]:
    M = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob("work/highz/master/%s_*.parquet" % prog))], ignore_index=True)
    M = M[M.cell.isin(cellwcs.cells(prog).index)].reset_index(drop=True)     # family-L cells only (see cellwcs.py)
    have = [f for f in ORDER if "ncov_" + f in M]; nf = len(have); n = len(M)
    for f in have:
        for c in COLS:
            if c + f not in M: M[c + f] = 0
    for f in have:     # per-cell noise of each (true) filter and its encircled-energy fraction, carried through the relabelling
        d = M[(M["ndet_" + f] > 0) & np.isfinite(M["e2_" + f])]; g = d.groupby("cell")["e2_" + f].agg(["median", "size"])
        M["sig_" + f] = M.cell.map(g["median"].where(g["size"] >= 5)).astype("f8"); M["ee_" + f] = EE[f][1]
    drops = RU.get("drops_by_prog", {}).get(prog, RU["drops"])
    ident = np.tile(np.arange(nf), (n, 1))
    real = select(M, drops, "real"); real["relabel"] = ";".join("%s>%s" % (f, f) for f in have)
    mir = ident[:, ::-1].copy(); rev = select(relabel(M, have, mir), drops, "reversed"); rev["relabel"] = ";".join("%s>%s" % (have[nf - 1 - j], have[j]) for j in range(nf))
    # scrambled: for each source permute the labels among the filters covering it
    cov = np.array([M["ncov_" + f].to_numpy() > 0 for f in have]).T
    keyr = rng.random((n, nf)); keyr[~cov] = 2.0            # uncovered filters keep their place at the end of the sort
    srt = np.argsort(keyr, axis=1)                         # random order of the covered filter indices, then the uncovered ones
    mp = ident.copy(); ncv = cov.sum(axis=1)
    for i_nc in np.unique(ncv):
        if i_nc < 2: continue
        rows = np.where(ncv == i_nc)[0]; covidx = np.array([np.where(c)[0] for c in cov[rows]])       # [m, i_nc] label slots (covered filters, in order)
        src = srt[rows, :i_nc]                                                                    # data filters in random order
        mp[rows[:, None], covidx] = src
    scr = select(relabel(M, have, mp), drops, "scrambled")
    scr["relabel"] = [";".join("%s>%s" % (have[mp[i, j]], have[j]) for j in range(nf)) for i in scr.index]
    for tag, T in (("real", real), ("reversed", rev), ("scrambled", scr)):
        T = T.reset_index(drop=True)
        p1 = []
        for rl, D in zip(T.relabel, T["drop"]):
            mp = [x.split(">") for x in rl.split(";")]; p1.append(",".join(t for t, lab in mp if ORDER.index(lab) <= ORDER.index(D)))
        T["p1"] = p1
        T.insert(0, "cid", ["%s%s_%s_%04d_%04d" % (tag[0].upper(), prog, c, int(round(x)), int(round(y))) for c, x, y in zip(T.cell, T.x, T.y)])     # stable: cell and pixel
        T.to_csv("work/highz/presel/%s_%s.csv" % (prog, tag), index=False)
        r = dict(prog=prog, mode=tag, n_master=n, n_presel=len(T)); r.update({"drop_" + d: int((T["drop"] == d).sum()) for d in ORDER}); counts.append(r)
    print(prog, "master", n, "| real", len(real), dict(real["drop"].value_counts()), "| reversed", len(rev), dict(rev["drop"].value_counts()), "| scrambled", len(scr), dict(scr["drop"].value_counts()), flush=True)
C = pd.DataFrame(counts); p = "work/highz/presel/counts.csv"
if os.path.exists(p): C = pd.concat([pd.read_csv(p, dtype={"prog": str}), C]).drop_duplicates(["prog", "mode"], keep="last")
C.to_csv(p, index=False)
