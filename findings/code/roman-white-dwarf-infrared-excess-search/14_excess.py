"""Excess search (rules S4, P4, C2, C3, M1-M4, E1-E5, N2, N3) on the real photometry.
usage: 14_excess.py [--blind]     (--blind: write calibration, controls and counts only; do not print or list individual candidates)
Outputs in work/wd/: wd_table.csv (one row per white dwarf), wd_filter.csv (one row per white dwarf x filter), calib_wd.json and calib_wd.csv
(delta, sigma_sys per filter; per program), controls.json (mirror counts, offset control, blend expectation), candidates.csv (unless --blind),
excess_state.pkl (inputs frozen for the injection script)."""
import sys; sys.path.insert(0, "code/wd")
from wdlib import *
import pandas as pd, json, pickle
import wdmodel as wm
from wdexcess import *
BLIND = "--blind" in sys.argv
S = pd.read_csv(W + "/sample_parent.csv", low_memory=False)
if os.path.exists(W + "/sample_extra.csv"): S = pd.concat([S, pd.read_csv(W + "/sample_extra.csv")], ignore_index=True)      # rule S2 additions (sample = simbad)
S = S.set_index("iwd"); F = pd.read_parquet(W + "/phot_filter.parquet"); E = pd.read_parquet(W + "/phot_exposure.parquet")
BR = json.load(open(W + "/calib_bright.json")); DEN = pd.read_parquet(W + "/local_density.parquet"); OFF = pd.read_parquet(W + "/offset_control.parquet")
CROWDED_PROGS = {1006, 1008, 1018, 1019, 1028, 1029, 1032, 1041, 1047, 1053, 1054, 1055, 1059, 1060}
def expclass(t): return "<50s" if t < 50 else ("50-120s" if t < 120 else ("120-250s" if t < 250 else ">250s"))
key_filt = E.drop_duplicates("key").set_index("key").filt
DEN["filt"] = key_filt.reindex(DEN.key.values).values
# ---------------- per object inputs
objs = {}
for iwd, t in F.groupby("iwd"):
    if iwd not in S.index: continue
    w = S.loc[iwd].to_dict(); gaia = gaia_fluxes(w); flux = {}; err = {}; info = {}; dropped = {}
    for r in t.itertuples():
        info[r.filt] = r
        if r.n_valid > 0 and np.isfinite(r.flux) and r.flux > 0:
            lim = BR.get(r.filt, {}).get("bright_limit_ab", 14.0)
            if abmag(r.flux) < lim: dropped[r.filt] = "bright (P4)"; continue
            flux[r.filt] = float(r.flux); err[r.filt] = float(np.hypot(r.err, r.flux * 0.921 * (r.zp_err if np.isfinite(r.zp_err) else 0.03)))      # zero-point error of the catalogues (A7) in quadrature
    objs[iwd] = dict(w=w, gaia=gaia, flux=flux, err=err, info=info, dropped=dropped, progkey={f: info[f].progs for f in info})
print("white dwarfs with a plan row:", len(objs), "; with >=1 usable Roman filter:", sum(1 for o in objs.values() if o["flux"]))
# per-visit fluxes (rule E3 ii, second branch)
V = E[E.valid].copy(); V["w"] = 1 / V.psf_flux_err ** 2; V["wf"] = V.w * V.psf_flux
vis = V.groupby(["iwd", "filt", "visit"]).agg(sw=("w", "sum"), swf=("wf", "sum")).reset_index(); vis["f"] = vis.swf / vis.sw; vis["e"] = 1 / np.sqrt(vis.sw)
for (iwd, filt), t in vis.groupby(["iwd", "filt"]):
    if iwd in objs: objs[iwd].setdefault("visits", {})[filt] = list(zip(t.f.values, t.e.values))
# ---------------- first pass (catalogue temperatures): predictions, neighbours, crowding
for iwd, o in objs.items():
    o["P0"] = predict_one(o["w"], o["flux"], o["err"], o["gaia"], {}, {}, allow_fit=False)
    for f in list(o["flux"]):      # P4 as amended (A6): also dropped if the predicted magnitude is brighter than the limit
        pf = o["P0"]["pred"].get(f, np.nan)
        if np.isfinite(pf) and abmag(pf) < BR.get(f, {}).get("bright_limit_ab", 14.0): o["dropped"][f] = "bright by prediction (P4)"; del o["flux"][f]; del o["err"][f]
# V1 neighbours: any exposure with a source within 1 arcsec brighter than 3% of the white dwarf (its measured flux in that filter, else the prediction)
nbflag = {}; nbdetail = {}
for (iwd, filt), t in E[E.nb1_n > 0].groupby(["iwd", "filt"]):
    if iwd not in objs: continue
    o = objs[iwd]; ref = o["flux"].get(filt, o["P0"]["pred"].get(filt, np.nan)); rel = t.nb1_fmax.max() / ref if np.isfinite(ref) and ref > 0 else np.inf
    if rel >= 0.03: nbflag[iwd] = True; nbdetail.setdefault(iwd, []).append("%s:%.2f@%.2f\"" % (filt, rel, t.nb1_dmin.min()))
# S4 crowding: density of sources brighter than 0.10 F_pred within 3-60 arcsec, per filter; P_1 in the reddest filter with coverage
for iwd, o in objs.items(): o["P1"] = {}; o["rho"] = {}
for (iwd, filt), t in DEN.groupby(["iwd", "filt"]):
    if iwd not in objs: continue
    p = objs[iwd]["P0"]["pred"].get(filt, np.nan)
    if not np.isfinite(p): continue
    n = np.mean([(fl >= 0.10 * p).sum() for fl in t.fluxes]); rho = n / t.area.iloc[0]; objs[iwd]["rho"][filt] = rho; objs[iwd]["P1"][filt] = 1 - np.exp(-np.pi * rho)
for iwd, o in objs.items():
    fs = [f for f in ALLF[::-1] if f in o["P1"]]; o["P1_red"] = o["P1"][fs[0]] if fs else np.nan; o["crowded"] = bool(fs and o["P1_red"] > 0.05); o["nb"] = bool(nbflag.get(iwd, False))
    o["progs"] = sorted({int(p) for f in o["info"] for p in o["info"][f].progs.split()}); o["crowded_prog"] = all(p in CROWDED_PROGS for p in o["progs"])
def is_cal(o):
    w = o["w"]; return (w["Pwd"] >= 0.75) and np.isfinite(w.get("TeffH", np.nan)) and 7000 <= w["TeffH"] <= 40000 and not o["crowded"] and not o["nb"] and w.get("brNflag", 0) != 1
cal = [i for i, o in objs.items() if is_cal(o) and o["flux"]]
print("calibration white dwarfs (C2):", len(cal))
def resid_table(pkey, ids):
    rows = []
    for i in ids:
        o = objs[i]; P = o[pkey]
        for f in o["flux"]:
            if f in P["pred"]: rows.append(dict(iwd=i, filt=f, pkind=P["pkind"], r=np.log(o["flux"][f] / P["pred"][f]), stat=o["err"][f] / o["flux"][f], sig_pred=P["sig_pred"][f], progs=o["progkey"][f], sep=o["info"][f].sep_med))
    return pd.DataFrame(rows)
R0 = resid_table("P0", cal); d0 = {}; s0 = {}
for f, t in R0.groupby("filt"):
    if len(t) >= 5:
        d0[f] = float(np.median(t.r)); s0[f] = solve_sys(t.r - d0[f], t.stat ** 2 + t.sig_pred ** 2)
print("first pass (catalogue temperature, normalised to Gaia G): delta0 =", {f: round(v, 4) for f, v in d0.items()}, " sys0 =", {f: round(v, 4) for f, v in s0.items()}, " n =", R0.groupby("filt").size().to_dict())
# ---------------- second pass: fitted predictions where anchors exist (M4)
for iwd, o in objs.items():
    o["P"] = predict_one(o["w"], o["flux"], o["err"], o["gaia"], d0, s0, allow_fit=True)
R = resid_table("P", cal); C = dict(delta={}, sys={}, sysB={}, delta_prog={}, d0=d0, s0=s0); crow = []
for f, t in R.groupby("filt"):
    groups = [("all", t)] + [(k, tt) for k, tt in t.groupby("pkind") if len(tt) >= 10]
    for k, tt in groups:
        if len(tt) < 5: continue
        d = float(np.median(tt.r)); sy = solve_sys(tt.r - d, tt.stat ** 2 + tt.sig_pred ** 2); C["delta"][(f, k)] = d; C["sys"][(f, k)] = sy
        crow.append(dict(filt=f, pkind=k, prog="all", n=len(tt), delta=d, delta_err=float(1.2533 * rsd(tt.r) / np.sqrt(len(tt))), rsd=float(rsd(tt.r)), sigma_sys=sy, med_stat=float(tt.stat.median()), med_sig_pred=float(tt.sig_pred.median())))
        if k == "all": continue
        for pg, tp in tt.groupby("progs"):
            if len(tp) >= 10:
                dp = float(np.median(tp.r)); se = float(1.2533 * rsd(tp.r) / np.sqrt(len(tp))); applied = abs(dp - d) > 3 * se
                if applied: C["delta_prog"][(f, k, pg)] = dp
                crow.append(dict(filt=f, pkind=k, prog=pg, n=len(tp), delta=dp, delta_err=se, rsd=float(rsd(tp.r)), sigma_sys=np.nan, med_stat=float(tp.stat.median()), med_sig_pred=float(tp.sig_pred.median()), applied=bool(applied)))
# sysB per (filter, anchor, kind)
rowsB = []
for i in cal:
    o = objs[i]; P = o["P"]
    for f in IR:
        if f not in o["flux"] or f not in P["pred"]: continue
        a = anchor_for(f, o["flux"], P["pkind"])
        if a is None or PIV[a] >= PIV[f] or a not in P["pred"]: continue
        da = C["delta"].get((a, P["pkind"]), C["delta"].get((a, "all"), 0.0)); df = C["delta"].get((f, P["pkind"]), C["delta"].get((f, "all"), 0.0))
        dd = (np.log(o["flux"][f] / P["pred"][f]) - df) - (np.log(o["flux"][a] / P["pred"][a]) - da)
        rowsB.append(dict(filt=f, anchor=a, pkind=P["pkind"], d=dd, var=(o["err"][f] / o["flux"][f]) ** 2 + (o["err"][a] / o["flux"][a]) ** 2 + ((P["slope"][f] - P["slope"][a]) * P["elnT_used"]) ** 2))
RB_ = pd.DataFrame(rowsB)
if len(RB_):
    for (f, a), t in RB_.groupby(["filt", "anchor"]):
        for k, tt in [("all", t)] + [(k, tt) for k, tt in t.groupby("pkind") if len(tt) >= 10]:
            if len(tt) >= 5: C["sysB"][(f, a, k)] = solve_sys(tt.d - np.median(tt.d), tt["var"]); crow.append(dict(filt=f + "-" + a, pkind=k, prog="all", n=len(tt), delta=float(np.median(tt.d)), rsd=float(rsd(tt.d)), sigma_sys=C["sysB"][(f, a, k)]))
# ensemble diagnostics of the calibration sample (binned medians only): residual against predicted magnitude and against temperature
tr = []; R["predmag"] = [float(abmag(objs[i]["P"]["pred"][f])) for i, f in zip(R.iwd, R.filt)]; R["T"] = [objs[i]["P"]["T_used"] for i in R.iwd]; R["G"] = [objs[i]["w"]["Gmag"] for i in R.iwd]
for f, t in R.groupby("filt"):
    d_ = np.median(t.r)
    for nm, col, edges in (("predmag", "predmag", [0, 18, 19, 19.5, 20, 20.5, 21, 21.5, 22, 30]), ("T", "T", [0, 8000, 9500, 11000, 13000, 16000, 20000, 30000, 1e6]), ("G", "G", [0, 17, 18, 19, 19.5, 20, 20.5, 30])):
        for lo, hi in zip(edges[:-1], edges[1:]):
            x = t.r[(t[col] >= lo) & (t[col] < hi)]
            if len(x) >= 4: tr.append(dict(filt=f, var=nm, lo=lo, hi=hi, n=len(x), median_r_minus_delta=float(np.median(x) - d_), err=float(1.2533 * rsd(x) / np.sqrt(len(x))), rsd=float(rsd(x))))
pd.DataFrame(tr).to_csv(W + "/calib_wd_trends.csv", index=False)
cal_tab = pd.DataFrame(crow); cal_tab.to_csv(W + "/calib_wd.csv", index=False); pd.set_option("display.width", 220); print(cal_tab.to_string())
# ---------------- statistics and decision
rows = []; frow = []
for iwd, o in objs.items():
    w = o["w"]; P = o["P"]; res, dp, dm = stats_one(P, o["flux"], o["err"], C, o.get("visits"), o["progkey"]); o["res"] = res; o["dec"] = dp; o["decm"] = dm
    fi = dp["f_i"]; vet = []
    if o["nb"]: vet.append("V1 neighbour " + ",".join(nbdetail.get(iwd, [])))
    if o["crowded"]: vet.append("V5 crowded P1=%.2f" % o["P1_red"])
    if w.get("brNflag", 0) == 1: vet.append("V7 Gaia bright neighbour")
    if w["sample"] == "simbad":      # amendment A4
        plx = w.get("Plx", np.nan); epl = w.get("e_Plx", np.nan); sig = np.isfinite(plx) and np.isfinite(epl) and plx / epl >= 3
        MG = w["Gmag"] + 5 * np.log10(plx / 100.0) if sig else np.nan
        if not ((sig and MG > 8) or ((not sig) and w["Gmag"] > 18)): vet.append("S2 not a white dwarf by Gaia parallax (M_G = %.1f)" % MG)
    def shape(f):
        i = o["info"][f]; v = []
        if i.frac_ext >= 0.5: v.append("V2 extended in %s" % f)
        if np.isfinite(i.star_q04) and abs(i.q04 - i.star_q04) > 4 * np.hypot(i.star_q04_rsd, i.q04_err): v.append("V2 aper04/psf %.3f vs stars %.3f in %s" % (i.q04, i.star_q04, f))
        if i.sep_med > 0.20: v.append("V6 offset %.2f in %s" % (i.sep_med, f))
        return v
    vshape = shape(fi) if fi else []; fim = dm["f_i"]; vshape_m = shape(fim) if fim else []
    tier = dp["tier"]; tierm = dm["tier"]
    if P["mkind"] != "DA":
        tier = 2 if tier == 1 else tier; tierm = 2 if tierm == 1 else tierm
    row = dict(iwd=iwd, wd=w["WDJname"], gaia=w["GaiaEDR3"], ra=w["RA_ICRS"], dec=w["DE_ICRS"], sample=w["sample"], Pwd=w["Pwd"], G=w["Gmag"], bprp=w["BPmag"] - w["RPmag"], plx=w["Plx"], e_plx=w["e_Plx"], rgeo=w.get("rgeo", np.nan), pm=np.hypot(w["pmRA"], w["pmDE"]),
               TeffH=w.get("TeffH", np.nan), e_TeffH=w.get("e_TeffH", np.nan), loggH=w.get("loggH", np.nan), meanAV=w.get("meanAV", np.nan), progs=" ".join(map(str, o["progs"])), crowded_prog=o["crowded_prog"],
               filters=" ".join(f for f in ALLF if f in o["flux"]), n_ir=sum(f in o["flux"] for f in IR), n_anchor=sum(f in o["flux"] for f in ANCH), dropped=";".join("%s:%s" % kv for kv in o["dropped"].items()),
               mkind=P["mkind"], pkind=P["pkind"], T_used=P["T_used"], elnT_used=P["elnT_used"], fit_chi2=P["fit_chi2"], fit_dof=P["fit_dof"], fit_p=P["fit_p"], P1_red=o["P1_red"], crowded=o["crowded"], neighbour=o["nb"], calib=iwd in cal,
               v7=bool(w.get("brNflag", 0) == 1), s2_not_wd=any(v.startswith("S2") for v in vet), tier_raw=tier, f_i=fi, second=dp.get("second"), single=dp["single"], vetoes="; ".join(vet + vshape), tier=tier if not (vet or vshape) else 0,
               mirror_tier_raw=tierm, mirror_f_i=fim, mirror_single=dm["single"], mirror_tier=tierm if not (vet or vshape_m) else 0)
    for f in ALLF:
        if f in o["flux"] and f in P["pred"]:
            i = o["info"][f]; rr = np.log(o["flux"][f] / P["pred"][f]) - C["delta_prog"].get((f, P["pkind"], o["progkey"][f]), const_get(C, "delta", f, P["pkind"], 0.0))
            frow.append(dict(iwd=iwd, wd=w["WDJname"], filt=f, flux=o["flux"][f], err=o["err"][f], ab=float(abmag(o["flux"][f])), pred=P["pred"][f], sig_pred=P["sig_pred"][f], r=rr, frac_excess=float(np.expm1(rr)), A=res["A"].get(f, np.nan), B=res["B"].get(f, np.nan),
                             anchor=res["anchor"].get(f, ""), n_used=i.n_used, n_visit=i.n_visit_valid, nvisA3=res["nvisA3"].get(f, 0), progs=i.progs, sep=i.sep_med, frac_ext=i.frac_ext, q04=i.q04, star_q04=i.star_q04, P1=o["P1"].get(f, np.nan), rho=o["rho"].get(f, np.nan)))
            row["A_" + f] = res["A"].get(f, np.nan); row["B_" + f] = res["B"].get(f, np.nan); row["fx_" + f] = float(np.expm1(rr))
    rows.append(row)
T = pd.DataFrame(rows); FT = pd.DataFrame(frow)
# status of every object of the sample (amendments A4, A5, A8): what was and was not searched, and why
def status(r):
    pg = set(r.progs.split())
    if r.s2_not_wd: return "not searched: not a white dwarf by Gaia parallax (A4)"
    if r.n_ir == 0:
        if not r.filters:
            if pg == {"1087"}: return "not searched: program 1087 (A8)"
            if r.crowded_prog: return "not searched: crowded (S4)" if r.crowded else "not crowded, not searched (crowded program: no star-based zero point)"
            return "not searched: no valid photometry (" + (r.dropped if r.dropped else "catalogue cuts") + ")"
        return "not searched: anchor filters only"
    if r.crowded: return "not searched: crowded (S4)"
    if r.neighbour: return "vetoed: neighbour within 1 arcsec (V1), see resolved list"
    return "searched"
T["status"] = [status(r) for r in T.itertuples()]
PL = pd.concat([pd.read_parquet(W + "/plan.parquet", columns=["iwd", "prog"]).drop_duplicates(), pd.read_parquet(W + "/plan_extra.parquet", columns=["iwd", "prog"]).drop_duplicates()]); pp = PL.groupby("iwd").prog.apply(lambda x: " ".join(map(str, sorted(set(x)))))
rest = []
for iwd in S.index.difference(T.iwd):
    w = S.loc[iwd]; pg = pp.get(iwd, ""); ps = set(pg.split())
    if w["sample"] == "simbad": stt = "not searched: not a white dwarf by Gaia parallax (A4)" if not w.get("a4_pass", False) else "not fetched"
    elif ps and ps <= {"1087"}: stt = "not searched: program 1087 (A8), not fetched"
    elif ps and ps <= {"1006", "1087"}: stt = "not searched: program 1006 not fetched (A3)" + (", program 1087 (A8)" if "1087" in ps else "")
    else: stt = "not fetched (exposure caps of A3/A5)"
    rest.append(dict(iwd=iwd, wd=w["WDJname"], gaia=w["GaiaEDR3"], ra=w["RA_ICRS"], dec=w["DE_ICRS"], sample=w["sample"], Pwd=w["Pwd"], G=w["Gmag"], progs=pg, status=stt))
REST = pd.DataFrame(rest); print("status counts:"); print(pd.concat([T.status, REST.status]).value_counts().to_string())
# ---------------- controls from ensemble quantities
ctrl = dict(n_objects=len(T), n_with_ir=int((T.n_ir > 0).sum()), n_searchable=int(((T.n_ir > 0) & ~T.crowded & ~T.neighbour).sum()), n_searched=int((T.status == "searched").sum()), status_counts=pd.concat([T.status, REST.status]).value_counts().to_dict(),
            excess=dict(tier1=int((T.tier == 1).sum()), tier2=int((T.tier == 2).sum()), tier1_before_veto=int((T.tier_raw == 1).sum()), tier2_before_veto=int((T.tier_raw == 2).sum()), single=int(T.single.sum())),
            mirror=dict(tier1=int((T.mirror_tier == 1).sum()), tier2=int((T.mirror_tier == 2).sum()), tier1_before_veto=int((T.mirror_tier_raw == 1).sum()), tier2_before_veto=int((T.mirror_tier_raw == 2).sum()), single=int(T.mirror_single.sum())))
# A distribution of non-crowded, neighbour-free objects (z scores) per filter
zrows = []
for f, t in FT[FT.iwd.isin(T[~T.crowded & ~T.neighbour].iwd) & FT.filt.isin(IR)].groupby("filt"):
    zrows.append(dict(filt=f, n=len(t), A_median=float(t.A.median()), A_rsd=float(rsd(t.A)), n_ge3=int((t.A >= 3).sum()), n_le_m3=int((t.A <= -3).sum()), n_ge4=int((t.A >= 4).sum()), n_le_m4=int((t.A <= -4).sum())))
ctrl["A_distribution"] = zrows
# deficit tail (mirror side only) by filter, prediction kind, model kind and program: a control on the error model, available before unblinding
FT["mkind"] = FT.iwd.map(T.set_index("iwd").mkind); FT["pkind"] = FT.iwd.map(T.set_index("iwd").pkind); FT["clean"] = FT.iwd.isin(T[~T.crowded & ~T.neighbour].iwd)
dt = FT[FT.clean & FT.filt.isin(IR)].groupby(["filt", "pkind", "mkind", "progs"]).agg(n=("A", "size"), n_le_m3=("A", lambda x: int((x <= -3).sum())), n_le_m4=("A", lambda x: int((x <= -4).sum())), A_median=("A", "median")).reset_index()
dt.to_csv(W + "/deficit_tail_by_group.csv", index=False); print("deficit tail by group (groups with any A <= -3):"); print(dt[dt.n_le_m3 > 0].to_string())
# N2: offset positions. Fraction with a source within 1 arcsec brighter than 3% (veto threshold) and 10% of the predicted photosphere; unresolved-blend expectation
OFF["filt"] = key_filt.reindex(OFF.key.values).values; OFF["pred"] = [objs[i]["P0"]["pred"].get(f, np.nan) if i in objs else np.nan for i, f in zip(OFF.iwd, OFF.filt)]
OFF["crowded_prog"] = OFF.iwd.map(T.set_index("iwd").crowded_prog); OO = OFF[np.isfinite(OFF.pred)]
n2 = OO.groupby("crowded_prog").apply(lambda t: pd.Series(dict(n_positions=len(t), frac_ge3pct=float((t.fmax >= 0.03 * t.pred).mean()), frac_ge10pct=float((t.fmax >= 0.10 * t.pred).mean()))), include_groups=False).reset_index()
ctrl["offset_control"] = n2.to_dict("records")
# per object: fraction of its offset positions (any filter, any exposure) that would trigger the neighbour veto
ov = OO.assign(hit=(OO.fmax >= 0.03 * OO.pred)).groupby(["iwd", "k"]).hit.max().groupby("iwd").mean(); T["offset_veto_frac"] = T.iwd.map(ov)
# expected chance unresolved blends: density of sources brighter than the flux that would give A = 4 in each red filter, times pi (0.15 arcsec)^2
bl = []
for iwd, o in objs.items():
    P = o["P"]; best = np.nan
    for f in RED:
        if f in o["flux"] and f in P["pred"]:
            sy = const_get(C, "sys", f, P["pkind"]); tot = np.sqrt((o["err"][f] / o["flux"][f]) ** 2 + P["sig_pred"][f] ** 2 + sy ** 2); fexc = np.expm1(4 * tot) * P["pred"][f]
            d = DEN[(DEN.iwd == iwd) & (DEN.filt == f)]
            if len(d): rho = np.mean([(fl >= fexc).sum() for fl in d.fluxes]) / d.area.iloc[0]; pb = 1 - np.exp(-np.pi * rho * 0.15 ** 2); best = np.nanmax([best, pb])
    bl.append((iwd, best))
T["p_blend"] = T.iwd.map(dict(bl)); m = ~T.crowded & ~T.neighbour & (T.n_ir > 0)
ctrl["expected_unresolved_blends"] = dict(sum_noncrowded=float(T.p_blend[m].sum()), n=int(T.p_blend[m].notna().sum()), sum_all=float(T.p_blend.sum()))
ctrl["crowding"] = T.groupby("crowded_prog").apply(lambda t: pd.Series(dict(n=len(t), n_crowded=int(t.crowded.sum()), n_neighbour=int(t.neighbour.sum()), median_P1=float(t.P1_red.median()), median_offset_veto_frac=float(t.offset_veto_frac.median()))), include_groups=False).reset_index().to_dict("records")
if BLIND:      # unblinding order: the excess-side counts are not shown or written before the injection step
    ex_ = ctrl.pop("excess")
    for z in ctrl["A_distribution"]: z.pop("n_ge3"); z.pop("n_ge4")
json.dump(ctrl, open(W + ("/controls_blind.json" if BLIND else "/controls.json"), "w"), indent=1, default=str); print(json.dumps(ctrl, indent=1, default=str))
json.dump(dict(delta={"|".join(k): v for k, v in C["delta"].items()}, sys={"|".join(k): v for k, v in C["sys"].items()}, sysB={"|".join(k): v for k, v in C["sysB"].items()}, delta_prog={"|".join(map(str, k)): v for k, v in C["delta_prog"].items()}, d0=d0, s0=s0), open(W + "/calib_wd.json", "w"), indent=1)
pickle.dump(dict(objs={i: {k: o[k] for k in ("w", "gaia", "flux", "err", "visits", "progkey", "crowded", "nb") if k in o} for i, o in objs.items()}, C=C), open(W + "/excess_state.pkl", "wb"))
if BLIND:
    T.drop(columns=[c for c in T.columns if c[:2] in ("A_", "B_") or c[:3] == "fx_" or c in ("tier", "tier_raw", "f_i", "second", "single", "vetoes", "mirror_tier", "mirror_tier_raw", "mirror_f_i", "mirror_single")]).to_csv(W + "/wd_table_blind.csv", index=False)
    # deficit side only (mirror control): the objects of the A <= -3 tail with their measurement diagnostics, to find what makes non-astrophysical outliers
    PF = F.set_index(["iwd", "filt"]); mt = FT[FT.clean & FT.filt.isin(IR) & (FT.A <= -3)].copy()
    for c in ("zp_corr", "zp_corr_max", "zp_source", "fwhm", "sharp", "star_sharp", "star_q04_rsd", "err_formal", "err_emp", "chi2", "n_clipped", "ma", "exptime_med", "n_zp_anomalous", "n_det_distinct"): mt[c] = [PF.loc[(i, f), c] for i, f in zip(mt.iwd, mt.filt)]
    mt["G"] = mt.iwd.map(T.set_index("iwd").G); mt["T_used"] = mt.iwd.map(T.set_index("iwd").T_used); mt["Pwd"] = mt.iwd.map(T.set_index("iwd").Pwd); mt.to_csv(W + "/mirror_tail_blind.csv", index=False)
    print("BLIND run: individual statistics not written.")
else:
    T.to_csv(W + "/wd_table.csv", index=False); FT.to_csv(W + "/wd_filter.csv", index=False); pd.concat([T, REST], ignore_index=True).to_csv(W + "/wd_table_all.csv", index=False)
    cand = T[(T.tier_raw > 0) | T.single | (T.mirror_tier_raw > 0) | T.mirror_single]; cand.to_csv(W + "/candidates.csv", index=False)
    print("tier 1:", T[T.tier == 1].wd.tolist()); print("tier 2:", T[T.tier == 2].wd.tolist()); print("vetoed tier>0:", T[(T.tier_raw > 0) & (T.tier == 0)][["wd", "tier_raw", "f_i", "vetoes"]].to_string())
