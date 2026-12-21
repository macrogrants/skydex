"""Write the Skydex entry for the white dwarf period search from results on disk. Every number on the page is computed here.
Usage: uv run --project ../pn-binaries python -I scripts/w12_package.py <out dir> <discoverer>
"""
import json, re, shutil, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "pn-binaries/scripts"))
import numpy as np, pandas as pd, yaml
import pnlib

OUT, DISC = Path(sys.argv[1]), sys.argv[2]
ID = "white-dwarf-periodic-candidates-gaia-dr4-ztf-tess"
TODAY = "2026-12-18"
rd = lambda n, **k: pd.read_csv(ROOT / "results" / n, dtype={"source_id": "int64"}, **k)
s1 = pd.read_csv(ROOT / "results/stage1.csv", dtype={"source_id": "Int64"})
pk = rd("peaks.csv"); ann = rd("screen_annot.csv", keep_default_na=False, na_values=[""]); ta = rd("wd_tierA.csv")
tb = rd("tierB.csv", keep_default_na=False); a3 = rd("tierA3_tess.csv"); a3["tierA3"] = a3.tierA3.fillna(False).astype(bool)
nul = pd.read_csv(ROOT / "results/a3_null.csv"); perm = rd("a3_perm.csv")
f = rd("a3_final.csv", keep_default_na=False, na_values=[""]); ch = rd("candidates.csv"); zo = rd("a3_zenodo_openalex.csv", keep_default_na=False)
null_ztf = [int(x) for x in re.search(r"per shuffle: \[([^\]]*)\]", (ROOT / "results/log_match.txt").read_text()).group(1).split(",")]

f = f.merge(ch[["source_id", "period_d", "period_err_d", "t0_max_bjd", "amp_ztf_g", "amp_ztf_r", "phase_off_ztf_g", "phase_off_ztf_r", "light_curve_type"]], on="source_id", how="left")
tess = f.arm == "TESS"
f.loc[tess, "period_d"] = 1 / f.f_gaia_fit[tess]; f.loc[tess, "period_err_d"] = f.f_err[tess] / f.f_gaia_fit[tess] ** 2
amp_z = f[["amp_ztf_g", "amp_ztf_r"]].max(axis=1); off = f[["phase_off_ztf_g", "phase_off_ztf_r"]].abs().min(axis=1)
f["flag_amp"] = ~tess & ((amp_z / f.amp_gaia < 1 / 3) | (amp_z / f.amp_gaia > 3))
f["flag_phase"] = ~tess & (off > 0.15)
f["flag_split"] = (f.half_dphi.abs() > 3 * f.half_dphi_err) & (f.half_dphi.abs() > 0.1)
f["flag_long"] = f.period_d > 10
f["flag_close_neighbour"] = (f.nb_n3 > 0) & (f.nb_dG3 < 2.5)
f["flag_tess_crowded"] = tess & (f.nb_flux21 > 1.0)        # summed Gaia flux of neighbours inside one TESS pixel exceeds the star's
f["flag_pdm_differs"] = [min(abs(x / k - 1) for k in (1, 0.5, 2, 1 / 3, 3)) > 0.01 for x in f.pdm_ratio]
f["consistent"] = ~(f.flag_amp | f.flag_phase | f.flag_split | f.flag_long)
f["claimed"] = (f.verdict == "no published period found") & f.consistent
cl = f[f.claimed].sort_values("G").reset_index(drop=True)
var = f[(f.verdict == "reported variable, no period") & f.consistent].sort_values("G").reset_index(drop=True)
pub = f[f.verdict == "published period"]
lit = pub[pub.lit_ratio.notna()]
same = int((abs(lit.lit_ratio - 1) < 0.02).sum()); dbl = int((abs(lit.lit_ratio / 2 - 1) < 0.02).sum()); other = len(lit) - same - dbl
ok = s1.source_id.notna() & (s1.num_selected_g_fov >= 30) & s1.std_dev_over_rms_err_mag_g_fov.notna()
ok_g = set(pk[(pk.series == "gaia_g") & pk.f1.notna()].source_id); ok_z = set(pk[pk.series.isin(["ztf_g", "ztf_r"]) & pk.f1.notna()].source_id)
vper = ann[ann.status.isin(["known_recovered", "known_other_period"])]
nn = nul[nul.kind != "real"]; g3 = a3.groupby("status").agg(n=("n_sectors", "count"), p=("tierA3", "sum"))
oa_err = int((zo.openalex_id == "?").sum())
oa_err_ids = set(zo.source_id[zo.openalex_id == "?"])
S = dict(sample=int(len(s1)), ids_found=int(s1.source_id.notna().sum()), usable_summary=int(ok.sum()), stage1=int(s1.stage1.sum()),
         usable_gaia=len(ok_g), usable_both=len(ok_g & ok_z), screen=int(len(ann)), shuffled_null=null_ztf, shuffled_null_mean=float(np.mean(null_ztf)),
         vsx_with_period=int(len(vper)), vsx_period_match=int((ann.status == "known_recovered").sum()), no_vsx_period=int(ann.status.isin(["unlisted", "known_noperiod"]).sum()),
         perm_uncat_pass=int(((ta.role == "uncatalogued") & ta.tierA).sum()), perm_uncat_n=int((ta.role == "uncatalogued").sum()),
         perm_bench_pass=int(((ta.role == "benchmark") & ta.tierA).sum()), perm_bench_n=int((ta.role == "benchmark").sum()),
         gaia_only_strong=int(len(tb)), tess_tested=int(a3.n_sectors.notna().sum()), tess_pass=int(a3.tierA3.sum()),
         tess_bench_n=int(g3.loc["known_recovered", "n"]), tess_bench_pass=int(g3.loc["known_recovered", "p"]),
         tess_null_n=int(len(nn)), tess_null_pass=int((nn.n_pass >= 2).sum()), tess_no_vsx_period=int(tess.sum()),
         passers_no_vsx_period=int(len(f)), verdicts={k: int(v) for k, v in f.verdict.value_counts().items()},
         lit_periods=int(len(lit)), lit_same=same, lit_double=dbl, lit_other=other,
         flags_among_unpublished={k: int(f.loc[f.verdict == "no published period found", k].sum()) for k in ("flag_amp", "flag_phase", "flag_split", "flag_long")},
         claimed=int(len(cl)), claimed_ztf=int((cl.arm == "ZTF").sum()), claimed_tess=int((cl.arm == "TESS").sum()),
         claimed_with_flag=int(cl.lit_flag.notna().sum()), claimed_no_report=int(cl.lit_flag.isna().sum()),
         claimed_close_neighbour=int(cl.flag_close_neighbour.sum()), claimed_tess_crowded=int(cl.flag_tess_crowded.sum()), claimed_pdm_differs=int(cl.flag_pdm_differs.sum()),
         claimed_day_alias=int(cl.day_alias.sum()), claimed_feature_match=int(cl.dr4_feature_matches.astype(str).eq("True").sum()), dr4_short_timescale_passers=int(f.lit_period.fillna("").str.contains("Gaia DR4 short-timescale").sum()), reported_variable_first_period=int(len(var)),
         period_quantiles={str(q): float(cl.period_d.quantile(q)) for q in (0.1, 0.5, 0.9)}, g_quantiles={str(q): float(cl.G.quantile(q)) for q in (0.1, 0.5, 0.9)},
         median_amp=float(cl.amp_gaia.median()), n_under_0p1d=int((cl.period_d < 0.1).sum()),
         types={k: int(v) for k, v in cl.light_curve_type.fillna("TESS arm, not classified").value_counts().items()},
         simbad_types={k: int(v) for k, v in cl.simbad_otype.fillna("none").value_counts().items()}, openalex_lookups_failed=oa_err, openalex_lookups_failed_claimed=int(cl.source_id.isin(oa_err_ids).sum()))

code = OUT / "findings" / "code" / ID
if code.exists():
    shutil.rmtree(code)
(code / "scripts").mkdir(parents=True)
cols = ["source_id", "WDJname", "ra", "dec", "G", "Pwd", "TeffH", "MassH", "arm", "period_d", "period_err_d", "t0_max_bjd", "amp_gaia", "amp_ztf_g", "amp_ztf_r", "phase_off_ztf_g", "phase_off_ztf_r",
        "tess_amp_ppt", "n_sectors", "n_sectors_pass", "light_curve_type", "simbad_id", "simbad_otype", "dr4_class", "vsx_name", "vsx_type", "lit_flag",
        "flag_close_neighbour", "flag_tess_crowded", "flag_pdm_differs", "day_alias", "half_dphi", "half_dphi_err", "dr4_feature_period", "dr4_feature_matches"]
cl[cols].to_csv(code / "catalog.csv", index=False)
var[cols + ["lit_variable"]].to_csv(code / f"reported_variable_first_period_{len(var)}.csv", index=False)
f[cols + ["verdict", "lit_period", "lit_ratio", "lit_variable", "flag_amp", "flag_phase", "flag_split", "flag_long", "claimed"]].to_csv(code / f"all_{len(f)}_passers_without_vsx_period.csv", index=False)
ann.to_csv(code / f"two_survey_matches_{len(ann)}_with_vsx.csv", index=False)
a3.to_csv(code / f"tess_test_all_{len(a3)}.csv", index=False)
nul.to_csv(code / "tess_null_mismatched_pairs.csv", index=False)
(code / "summary.json").write_text(json.dumps(S, indent=1), encoding="utf-8")
shutil.copy(ROOT / "PREREGISTRATION.md", code / "PREREGISTRATION.md")
P = ROOT.parent / "pn-binaries/scripts"
for src in [P / "pnlib.py", P / "04_get_gaia_epochs.py", P / "05_get_ztf.py", P / "06_peaks.py", P / "08_match.py", P / "25_tierA3_tess.py"] + \
        [ROOT / "scripts" / n for n in ("w01_stage1.py", "w02_vsx.py", "w02b_vsx_retry.py", "w10_annot.py", "h04_permutation.py", "w05_characterise.py", "w11_candidates.py", "h12_a3_permutation.py",
                                         "h13_a3_vet.py", "h14_a3_null.py", "h15_vizier_lit.py", "h16_zenodo_openalex.py", "h16b_openalex_retry.py", "h18_classify.py", "w12_package.py")]:
    shutil.copy(src, code / "scripts" / src.name)
(code / "README.md").write_text(f"""# Rebuild

Run from a project folder with `scripts/`, `results/` and `data/` (the scripts expect `pnlib.py` and the numbered
scripts in a sibling `pn-binaries/scripts/` folder). Python 3.11+, numpy, pandas, astropy, astroquery, scipy, requests, pyyaml.

1. Download the Gentile Fusillo et al. (2021) main catalogue rows with Pwd > 0.75 and G < 19 from VizieR
   (J/MNRAS/508/3877/maincat; columns WDJname, GaiaEDR3, RA_ICRS, DE_ICRS, Plx, Gmag, BP-RP, Pwd, TeffH, MassH) to `data/catalogs/gf21_pwd075_g19.tsv`.
2. `w01_stage1.py` (Gaia DR4 summary statistics, top 15%), `w02_vsx.py`, `w02b_vsx_retry.py`.
3. `04_get_gaia_epochs.py results/stage1_targets.csv data/gaia_epoch 10`, `05_get_ztf.py results/stage1_targets.csv source_id ra dec data/ztf 1.5 4`.
4. `06_peaks.py results/stage1_targets.csv source_id data/gaia_epoch data/ztf results/peaks.csv 16`, `08_match.py results/peaks.csv results/wd 10`.
5. `w10_annot.py`, `h04_permutation.py results/perm_list.csv results/wd_tierA.csv 12`, `w05_characterise.py`.
6. `25_tierA3_tess.py results/tierB.csv data/gaia_epoch data/tess results/tierA3_tess.csv 4 adaptive`,
   `h14_a3_null.py results/tierA3_tess.csv data/gaia_epoch data/tess results/a3_null.csv 10`,
   `h12_a3_permutation.py results/tierA3_tess.csv results/tierB.csv results/a3_perm.csv 12`.
7. `w11_candidates.py`, `h13_a3_vet.py`, `h15_vizier_lit.py`, `h16_zenodo_openalex.py`, `h16b_openalex_retry.py`, `h18_classify.py`, `w12_package.py`.

`summary.json` holds every number quoted on the page.
""", encoding="utf-8")

zc = cl[(cl.arm == "ZTF") & (cl.period_d < 2) & cl.amp_ztf_g.notna() & cl.amp_ztf_r.notna() & ~cl.flag_close_neighbour & ~cl.flag_pdm_differs & ~cl.day_alias]
lead = zc.assign(snr=zc.amp_gaia / zc.amp_err).sort_values("snr", ascending=False).iloc[0]
LEAD = int(lead.source_id); fq = 1 / lead.period_d; t0 = lead.t0_max_bjd
series = []
t, m, e = pnlib.load_gaia(ROOT / "data/gaia_epoch" / f"{LEAD}.csv", "g")
def pts(t, m, e, bjd0):
    ph = ((t + bjd0 - t0) * fq) % 1.0; o = np.argsort(ph); md = float(np.median(m))
    return [[round(float(x), 4), round(float(y - md), 4), round(float(z), 4)] for x, y, z in zip(ph[o], m[o], e[o])]
series.append(dict(label=f"Gaia DR4 G minus median ({len(t)} visits)", color="#1d4ed8", style="points", points=pts(t, m, e, pnlib.GAIA_T0)))
for b, colr in (("g", "#15803d"), ("r", "#b91c1c")):
    zz = pnlib.load_ztf(ROOT / "data/ztf" / f"{LEAD}.csv").get(b)
    if zz is not None and len(zz[0]) >= 20:
        tz, mz, ez = zz
        if len(tz) > 250:
            k = np.sort(np.random.default_rng(1).choice(len(tz), 250, replace=False)); tz, mz, ez = tz[k], mz[k], ez[k]
        series.append(dict(label=f"ZTF {b} minus median ({len(tz)} points{' shown' if len(zz[0]) > 250 else ''})", color=colr, style="points", points=pts(tz, mz, ez, 0.0)))
S["lead"] = dict(source_id=LEAD, name=str(lead.WDJname), ra=float(lead.ra), dec=float(lead.dec), G=float(lead.G), period_d=float(lead.period_d), period_err_d=float(lead.period_err_d),
                 t0_max_bjd=float(t0), amp_gaia=float(lead.amp_gaia), amp_ztf_g=float(lead.amp_ztf_g), amp_ztf_r=float(lead.amp_ztf_r), dr4_class=str(lead.dr4_class), simbad=str(lead.simbad_id))
(code / "summary.json").write_text(json.dumps(S, indent=1), encoding="utf-8")
base = f"findings/code/{ID}"
q = S["period_quantiles"]; gq = S["g_quantiles"]
meta = dict(
    id=ID, name=f"{len(cl)} White Dwarf Candidates with Two-Survey Periods in No Period Catalogue", batch_count=int(len(cl)),
    short_description=f"{len(cl)} white dwarf candidates whose Gaia DR4 period is confirmed by ZTF or TESS and is in no period catalogue",
    subtitle=f"lead: {lead.WDJname.strip()}, {lead.period_d * 24:.1f}-hour period",
    claim=(f"{len(cl)} high-confidence white dwarf candidates (Gentile Fusillo et al. 2021, G < 18) show the same photometric period (median {q['0.5']:.2f} d) in Gaia DR4 epoch photometry "
           f"and in ZTF ({S['claimed_ztf']}) or TESS ({S['claimed_tess']}), under rules frozen beforehand, and are in no period catalogue searched. Gaia DR4's classifier-feature table lists a matching Lomb-Scargle frequency for {S['claimed_feature_match']} of them, from the same Gaia photometry; what is new here is the second survey. They are candidates: spotted magnetic white dwarfs, "
           "heated companions and eclipsing or ellipsoidal binaries all give such a signal."),
    claim_type="new discovery", status="candidate", kind="white-dwarf-periodic-variable-candidates", uat=["White dwarf stars", "Periodic variable stars", "Close binary stars"],
    moving=False, discoverer=DISC, discovered_date=TODAY, viewer="data-plot",
    images=dict(cutout=None, fov_arcsec=60, survey="ps1", blink_surveys=["ps1", "dss2"]),
    coords=dict(ra_deg=round(float(lead.ra), 6), dec_deg=round(float(lead.dec), 6), epoch_mjd=None),
    identifiers=[f"Gaia DR4 {int(x)}" for x in cl.source_id.head(12)],
    summary_rows=[
        dict(label="lead star", value=f"P = {lead.period_d:.6f} d · G = {lead.G:.2f} · semi-amplitude {lead.amp_gaia:.3f} (Gaia G), {lead.amp_ztf_g:.3f} (ZTF g), {lead.amp_ztf_r:.3f} (ZTF r) mag", dim=f"Gaia DR4 {LEAD}"),
        dict(label="sample", value=f"{S['sample']:,} candidates → {S['stage1']:,} most variable → {S['usable_both']} with Gaia and ZTF data → {S['screen']} two-survey matches", dim=f"chance matches per run: {S['shuffled_null_mean']:.1f}"),
        dict(label="blind benchmark", value=f"{S['vsx_period_match']} of {S['vsx_with_period']} matches with a VSX period agree with it", dim="or its double or half"),
        dict(label="TESS arm", value=f"{S['tess_pass']} of {S['tess_tested']} Gaia-only periods confirmed; benchmark {S['tess_bench_pass']} of {S['tess_bench_n']}", dim=f"null: {S['tess_null_pass']} of {S['tess_null_n']:,} mismatched pairings pass"),
        dict(label="literature", value=f"of {S['passers_no_vsx_period']} passers without a VSX period: {S['verdicts'].get('published period', 0)} published, {S['verdicts'].get('reported variable, no period', 0)} reported variable, {S['verdicts'].get('no published period found', 0)} neither", dim=f"{len(cl)} claimed after consistency flags")],
    viewer_data=dict(plot=dict(mode="phase", x_label=f"Phase (P = {lead.period_d:.6f} d, 0 = Gaia maximum light)", y_label="Magnitude minus median", invert_y=True, series=series)),
    reproduce=dict(command=f"python3 {base}/scripts/w12_package.py out '@you'   # after the steps in README.md",
                   files=[dict(path=f"{base}/README.md", label="Step-by-step rebuild commands"),
                          dict(path=f"{base}/PREREGISTRATION.md", label="Rules frozen before any variability data were queried"),
                          dict(path=f"{base}/catalog.csv", label=f"The {len(cl)} candidates: ids, positions, periods, amplitudes, classes, flags"),
                          dict(path=f"{base}/reported_variable_first_period_{len(var)}.csv", label="Stars reported as variable elsewhere without a tabulated period"),
                          dict(path=f"{base}/all_{len(f)}_passers_without_vsx_period.csv", label="Every passer without a VSX period, with the literature verdict and flags"),
                          dict(path=f"{base}/two_survey_matches_{len(ann)}_with_vsx.csv", label="All Gaia+ZTF matches with VSX names and periods (the benchmark)"),
                          dict(path=f"{base}/tess_test_all_{len(a3)}.csv", label="TESS test of the Gaia-only periods, per sector"),
                          dict(path=f"{base}/tess_null_mismatched_pairs.csv", label="TESS null: mismatched star and ephemeris pairs"),
                          dict(path=f"{base}/summary.json", label="Every number quoted on this page"),
                          dict(path=f"{base}/scripts/pnlib.py", label="Cleaning, periodogram and frozen match rule"),
                          dict(path=f"{base}/scripts/25_tierA3_tess.py", label="TESS light curves and the frozen TESS test"),
                          dict(path=f"{base}/scripts/h18_classify.py", label="Literature verdict for each passer"),
                          dict(path=f"{base}/scripts/w12_package.py", label="Builds this page and its tables")],
                   repo=None,
                   data_inputs="Gentile Fusillo et al. (2021) white dwarf catalogue (VizieR J/MNRAS/508/3877); Gaia DR4 vari_summary and EPOCH_PHOTOMETRY (ESA archive); ZTF light curves (db.ztf.snad.space); TESS full-frame cutouts (MAST TESScut); VSX and 30 other VizieR catalogues; SIMBAD; Zenodo; OpenAlex."),
    credit=dict(observed_by="ESA Gaia (DPAC); Zwicky Transient Facility; NASA TESS", measured_by="Survey pipelines; period analysis by the submitter",
                found_by=f"{DISC}. Candidate catalogue: Gentile Fusillo et al. (2021)"),
    data=dict(survey="Gaia DR4 epoch photometry x ZTF public data release x TESS full-frame images", release="Gaia DR4; ZTF via SNAD mirror; TESS sectors 1-109",
              usage_rules="All public. Cite Gaia DPAC, ZTF, TESS and Gentile Fusillo et al. (2021)."),
    known_check=dict(date=TODAY,
                     sources=["AAVSO VSX (VizieR B/vsx copy, 3 arcsec)", "ZTF periodic variables (Chen et al. 2020)", "ATLAS variables (Heinze et al. 2018)", "ASAS-SN variables",
                              "TESS variable lists (Gao et al. 2025; Olmschenk et al. 2024; Fetherolf et al. 2023; Green et al. 2023; Kostov et al. 2025)",
                              "Gaia DR3 classifier, eclipsing-binary and short-timescale tables", "Gaia DR4 eclipsing-binary, short-timescale, rotation-modulation and compact-companion tables, and classes",
                              "Gaia DR4 classifier-feature frequencies (recorded for every star, not used to exclude)", "Gavras et al. (2023) compilation of known variables",
                              "SIMBAD object types (Harvard mirror)", "Zenodo and OpenAlex full-text search by Gaia id and name", "Skydex repository searched by Gaia id"],
                     result=(f"Of {S['passers_no_vsx_period']} passers without a VSX period, {S['verdicts'].get('published period', 0)} have a published period (mostly Gaia DR4's short-timescale table, ATLAS and the ZTF periodic catalogue) and "
                             f"{S['verdicts'].get('reported variable, no period', 0)} are reported as variable without a tabulated period; neither group is claimed. "
                             f"{S['claimed_with_flag']} of the {len(cl)} claimed stars carry a Gaia DR4 variability class or another flag without a period. "
                             f"OpenAlex full-text search by Gaia id was completed for every claimed star ({oa_err} of {len(f)} lookups for stars not claimed still failed on the service's daily limit). Not done: SIMBAD reference lists were not read (service timed out); "
                             "I found no machine-readable copy of the white-dwarf variability papers of Steen et al. (2024), Hernandez et al. (2024) or the 2026 Gaia DR3 x ZTF vetting paper, "
                             "so those were checked only through full-text search. Some claimed periods may be published there.")),
    reported_to="not yet")
tbl = "| Gaia DR4 source | Name | G | Period (d) | Second survey | Gaia semi-amp (mag) | Notes |\n|---|---|---|---|---|---|---|\n"
for r in cl.head(12).itertuples():
    note = (r.lit_flag if isinstance(r.lit_flag, str) else "").replace(" | ", "; ")
    tbl += f"| {r.source_id} | {str(r.WDJname).strip()} | {r.G:.2f} | {r.period_d:.5f} | {r.arm} | {r.amp_gaia:.3f} | {note} |\n"
fl = S["flags_among_unpublished"]; ty = S["types"]
body = f"""
## Evidence

**The search.** Gentile Fusillo et al. (2021) list {S['sample']:,} white dwarf candidates with Pwd > 0.75 and G < 18. Rules were frozen before any variability data were queried (`PREREGISTRATION.md`); the period test is the one used for [hot-subdwarf-binary-candidates-gaia-dr4-ztf](https://skydex.org/hot-subdwarf-binary-candidates-gaia-dr4-ztf), unchanged. {S['ids_found']:,} stars were found in Gaia DR4, {S['usable_summary']:,} have variability statistics from 30 or more transits, and the {S['stage1']:,} with the largest scatter relative to their errors (top 15%) went on. All {S['usable_gaia']:,} have usable Gaia light curves; {S['usable_both']} also have enough ZTF data.

**Gaia + ZTF.** {S['screen']} stars have a top-three Lomb-Scargle peak at the same frequency (or a 2:1 harmonic) in Gaia G and in ZTF. Pairing each star's Gaia peaks with another star's ZTF peaks gives {S['shuffled_null']} matches in ten runs, {S['shuffled_null_mean']:.1f} on average. {S['vsx_with_period']} matches have a VSX period, and mine agrees with it (or its double or half) for {S['vsx_period_match']}. The {S['no_vsx_period']} without a VSX period and 60 random catalogued ones were shuffle-tested in both surveys: {S['perm_uncat_pass']} of {S['perm_uncat_n']} and {S['perm_bench_pass']} of {S['perm_bench_n']} pass.

**Gaia + TESS.** {S['gaia_only_strong']} stars without usable ZTF data have a strong Gaia-only period; {S['tess_tested']} with periods under 4 d and TESS data went to the frozen TESS test (the Gaia frequency must beat 1,000 control frequencies in two or more sectors, at the phase the Gaia ephemeris predicts). {S['tess_pass']} pass, including {S['tess_bench_pass']} of {S['tess_bench_n']} whose Gaia period matches a VSX period. Testing each star's TESS data against another star's Gaia ephemeris gives {S['tess_null_pass']} passes in {S['tess_null_n']:,} tries.

**Is it new?** {S['passers_no_vsx_period']} passers have no VSX period ({S['passers_no_vsx_period'] - S['tess_no_vsx_period']} from ZTF, {S['tess_no_vsx_period']} from TESS). Each was checked against the sources under Known check. {S['verdicts'].get('published period', 0)} have a published period, {S['dr4_short_timescale_passers']} of them in Gaia DR4's short-timescale table; of the {S['lit_periods']} I could compare, {S['lit_same']} equal mine and {S['lit_double']} are twice mine (ATLAS lists the double period for sinusoidal curves); {S['lit_other']} do not match. {S['verdicts'].get('reported variable, no period', 0)} are reported as variable without a tabulated period. That leaves {S['verdicts'].get('no published period found', 0)}. Dropped from those: {fl['flag_long']} for a period over 10 days, {fl['flag_amp'] + fl['flag_phase'] + fl['flag_split']} for disagreement between surveys or between halves of the Gaia data. **{len(cl)} remain.**

## Measured

`catalog.csv` lists the {len(cl)} stars with Gaia DR4 id, position, period and error, amplitudes, classes and flags. Periods run from {q['0.1']:.2f} to {q['0.9']:.2f} d (10th to 90th percentile; median {q['0.5']:.2f} d); G from {gq['0.1']:.1f} to {gq['0.9']:.1f}; median Gaia semi-amplitude {S['median_amp']:.3f} mag. The twelve brightest:

{tbl}
Lead star for the plot, {str(lead.WDJname).strip()} (Gaia DR4 {LEAD}, RA {lead.ra:.6f}, Dec {lead.dec:.6f}, G = {lead.G:.2f}): P = {lead.period_d:.6f} ± {lead.period_err_d:.6f} d, maximum light at BJD {t0:.4f}, semi-amplitudes {lead.amp_gaia:.3f} (Gaia G), {lead.amp_ztf_g:.3f} (ZTF g), {lead.amp_ztf_r:.3f} (ZTF r) mag. It was chosen as the claimed star with the best-measured Gaia amplitude among periods under 2 d, not the brightest.

## Inferred

- These are periodic variables, not confirmed binaries. For white dwarfs the usual causes are rotation of a spotted magnetic star, light from a heated cool companion, and eclipses or ellipsoidal light in close pairs. The catalogue's light-curve type column separates near-sinusoidal curves from those with unequal alternate minima, where the true period is twice the listed one.
- {S['n_under_0p1d']} have periods under 0.1 d. The search cannot see periods under one hour, so ZZ Ceti pulsations are out of reach.
- The white dwarf classification is Gentile Fusillo et al.'s (Pwd > 0.75, from Gaia colour and parallax); SIMBAD types for the {len(cl)}: {S['simbad_types']}.

**What Gaia DR4 already holds.** DR4's `vari_classifier_feature` table gives a Lomb-Scargle frequency for every star DPAC classified. It matches my period for {S['claimed_feature_match']} of the {len(cl)} claimed stars, as it should: it comes from the same G photometry. It is an input to the classifier, not a vetted period, and DR4 gives these stars a class without a period. The independent part of this entry is ZTF and TESS.

## Confidence

That these stars vary at the listed periods: high for the set. The ZTF arm expects {S['shuffled_null_mean']:.1f} chance matches among {S['screen']}, and the TESS null found none in {S['tess_null_n']:,}. That each period is absent from period catalogues: moderate. White dwarf variability is well studied, {S['claimed_with_flag']} of the {len(cl)} already carry a Gaia DR4 variability class or similar flag without a period, and the gaps in my literature check are listed under Known check.

## Left out

- {S['reported_variable_first_period']} passers reported as variable elsewhere without a tabulated period: listed in their own file, not claimed.
- {S['claimed_close_neighbour']} claimed stars have a Gaia neighbour within 3 arcsec less than 2.5 mag fainter, {S['claimed_tess_crowded']} TESS-arm stars sit in a TESS pixel where neighbours outshine them, {S['claimed_pdm_differs']} have a second period method preferring another period, and {S['claimed_day_alias']} lie within 1% of a day alias. All are flagged in the catalogue, not removed.
- Stars with no Gaia DR4 variability statistics and the 85% with smaller scatter: low-amplitude variables are missed by design. Gaia-only periods over 4 d were not tested in TESS.

## Open questions

- Spectra for the brighter stars: magnetic field, companion lines, radial-velocity orbits.
- A check against the white-dwarf variability literature by someone who knows it.

## Reproduce

Code and tables are in `findings/code/{ID}/`. `README.md` lists the commands; `summary.json` holds every number on this page.

## Corrections

- 2026-12-19: WDJ125340.20-500311.25 (Gaia DR4 6078711198800209792) is removed from the claimed list, which goes from 46 to 45. @JMRLudan posted it 49 minutes before this entry, as [wdj125340-5003-eclipsing-wd-mdwarf-binary](https://skydex.org/wdj125340-5003-eclipsing-wd-mdwarf-binary), with the same 4.28-hour period; mine is an independent recovery. My Skydex check had run a few hours earlier.
- 2026-12-19: I had checked Gaia DR3's short-timescale table but not DR4's. DR4's `vari_short_timescale` gives a matching period for 10 more of the stars first claimed; they are removed, which takes the list from 45 to {len(cl)}. The title, summary and claim no longer say "unpublished": DR4's classifier-feature table lists a matching frequency for nearly all of these stars (see Evidence).
- 2026-12-19: the OpenAlex lookups that had failed for 18 claimed stars are done. None is named in a variability paper.
"""
p = OUT / "findings" / f"{ID}.md"
p.write_text("---\n" + yaml.safe_dump(meta, sort_keys=False, allow_unicode=True, width=1000, default_flow_style=None) + "---\n\n" + body.strip() + "\n", encoding="utf-8")
print("claimed:", len(cl), "| ZTF", S["claimed_ztf"], "TESS", S["claimed_tess"], "| reported variable:", len(var), "| lead", LEAD, str(lead.WDJname).strip(), round(float(lead.G), 2), round(float(lead.period_d), 5))
print("short_description chars:", len(meta["short_description"]), "| verdicts:", S["verdicts"], "| flags:", fl, "| openalex failed:", oa_err)
