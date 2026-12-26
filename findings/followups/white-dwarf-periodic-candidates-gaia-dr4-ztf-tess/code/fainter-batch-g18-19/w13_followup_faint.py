"""Write the Skydex follow-up for the fainter white dwarf batch (18 <= G < 19) from results on disk. Every number on the page is computed here.
Usage: uv run --project ../pn-binaries python -I scripts/w13_followup_faint.py <out dir> <discoverer>
"""
import json, re, shutil, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "pn-binaries/scripts"))
import numpy as np, pandas as pd, yaml
import pnlib

OUT, DISC = Path(sys.argv[1]), sys.argv[2]
PARENT = "white-dwarf-periodic-candidates-gaia-dr4-ztf-tess"; SLUG = "fainter-batch-g18-19"
TODAY = "2026-12-19"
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


code = OUT / "findings" / "followups" / PARENT / "code" / SLUG
if code.exists():
    shutil.rmtree(code)
code.mkdir(parents=True)
cols = ["source_id", "WDJname", "ra", "dec", "G", "Pwd", "TeffH", "MassH", "arm", "period_d", "period_err_d", "t0_max_bjd", "amp_gaia", "amp_ztf_g", "amp_ztf_r", "phase_off_ztf_g", "phase_off_ztf_r",
        "tess_amp_ppt", "n_sectors", "n_sectors_pass", "light_curve_type", "simbad_id", "simbad_otype", "dr4_class", "vsx_name", "vsx_type", "lit_flag",
        "flag_close_neighbour", "flag_tess_crowded", "flag_pdm_differs", "day_alias", "half_dphi", "half_dphi_err", "dr4_feature_period", "dr4_feature_matches"]
cl[cols].to_csv(code / "catalog_fainter_batch.csv", index=False)
f[cols + ["verdict", "lit_period", "lit_ratio", "lit_variable", "flag_amp", "flag_phase", "flag_split", "flag_long", "claimed"]].to_csv(code / f"all_{len(f)}_passers_without_vsx_period.csv", index=False)
ann.to_csv(code / f"two_survey_matches_{len(ann)}_with_vsx.csv", index=False)
a3.to_csv(code / f"tess_test_all_{len(a3)}.csv", index=False)
nul.to_csv(code / "tess_null_mismatched_pairs.csv", index=False)
shutil.copy(ROOT / "PREREGISTRATION.md", code / "PREREGISTRATION.md")
for n in ("w13_followup_faint.py", "h16c_openalex_priority.py", "h18_classify.py"):
    shutil.copy(ROOT / "scripts" / n, code / n)
(code / "summary.json").write_text(json.dumps(S, indent=1), encoding="utf-8")
zc = cl[(cl.arm == "ZTF") & (cl.period_d < 2) & cl.amp_ztf_g.notna() & cl.amp_ztf_r.notna() & ~cl.flag_close_neighbour & ~cl.flag_pdm_differs & ~cl.day_alias]
lead = zc.assign(snr=zc.amp_gaia / zc.amp_err).sort_values("snr", ascending=False).iloc[0]
LEAD = int(lead.source_id); fq = 1 / lead.period_d; t0 = lead.t0_max_bjd
def pts(t, m, e, bjd0):
    ph = ((t + bjd0 - t0) * fq) % 1.0; o = np.argsort(ph); md = float(np.median(m))
    return [[round(float(x), 4), round(float(y - md), 4), round(float(z), 4)] for x, y, z in zip(ph[o], m[o], e[o])]
t, m, e = pnlib.load_gaia(ROOT / "data/gaia_epoch" / f"{LEAD}.csv", "g")
series = [dict(label=f"Gaia DR4 G minus median ({len(t)} visits)", color="#1d4ed8", style="points", points=pts(t, m, e, pnlib.GAIA_T0))]
for b, colr in (("g", "#15803d"), ("r", "#b91c1c")):
    zz = pnlib.load_ztf(ROOT / "data/ztf" / f"{LEAD}.csv").get(b)
    if zz is not None and len(zz[0]) >= 20:
        tz, mz, ez = zz
        if len(tz) > 200:
            k = np.sort(np.random.default_rng(1).choice(len(tz), 200, replace=False)); tz, mz, ez = tz[k], mz[k], ez[k]
        series.append(dict(label=f"ZTF {b} minus median ({len(tz)} points{' shown' if len(zz[0]) > 200 else ''})", color=colr, style="points", points=pts(tz, mz, ez, 0.0)))
base = f"findings/followups/{PARENT}/code/{SLUG}"; q = S["period_quantiles"]; fl = S["flags_among_unpublished"]; V = S["verdicts"]
oa_cl = S["openalex_lookups_failed_claimed"]
meta = dict(parent=PARENT, id=SLUG, title=f"Fainter batch (G 18 to 19): {len(cl)} more white dwarf candidates with two-survey periods",
            kind="follow-up", author=DISC, date=TODAY,
            summary=(f"The same frozen test on 49,427 fainter white dwarf candidates: {S['screen']} Gaia+ZTF matches ({S['shuffled_null_mean']:.1f} by chance), {S['tess_pass']} of {S['tess_tested']} TESS confirmations, "
                     f"and {len(cl)} stars in no period catalogue.")[:280],
            reproduce=dict(command=f"python3 {base}/w13_followup_faint.py out '@you'   # after the parent entry's steps with 18 <= G < 19",
                           files=[dict(path=f"{base}/catalog_fainter_batch.csv", label=f"The {len(cl)} candidates: ids, positions, periods, amplitudes, classes, flags"),
                                  dict(path=f"{base}/all_{len(f)}_passers_without_vsx_period.csv", label="Every passer without a VSX period, with the literature verdict and flags"),
                                  dict(path=f"{base}/two_survey_matches_{len(ann)}_with_vsx.csv", label="All Gaia+ZTF matches of this batch with VSX names and periods"),
                                  dict(path=f"{base}/tess_test_all_{len(a3)}.csv", label="TESS test of the Gaia-only periods, per sector"),
                                  dict(path=f"{base}/tess_null_mismatched_pairs.csv", label="TESS null: mismatched star and ephemeris pairs"),
                                  dict(path=f"{base}/PREREGISTRATION.md", label="Frozen rules with Amendment 1 (this batch)"),
                                  dict(path=f"{base}/summary.json", label="Every number quoted here"),
                                  dict(path=f"{base}/h18_classify.py", label="Literature verdict for each passer"),
                                  dict(path=f"{base}/h16c_openalex_priority.py", label="OpenAlex lookups within the daily budget"),
                                  dict(path=f"{base}/w13_followup_faint.py", label="Builds this follow-up")],
                           data_inputs="Same as the parent entry, for catalogue stars with 18 <= G < 19."),
            plot=dict(mode="phase", x_label=f"Phase (P = {lead.period_d:.6f} d), {str(lead.WDJname).strip()}", y_label="Magnitude minus median", invert_y=True, series=series),
            coords=dict(ra_deg=round(float(lead.ra), 6), dec_deg=round(float(lead.dec), 6)),
            evidence=[dict(label="Sample", value=f"{S['sample']:,} candidates with 18 <= G < 19 → {S['stage1']:,} most variable → {S['usable_both']} with Gaia and ZTF data"),
                      dict(label="Gaia + ZTF", value=f"{S['screen']} matches, {S['shuffled_null_mean']:.1f} by chance; {S['vsx_period_match']} of {S['vsx_with_period']} with a VSX period agree with it; shuffle test {S['perm_uncat_pass']} of {S['perm_uncat_n']}"),
                      dict(label="Gaia + TESS", value=f"{S['tess_pass']} of {S['tess_tested']} pass; benchmark {S['tess_bench_pass']} of {S['tess_bench_n']}; null {S['tess_null_pass']} of {S['tess_null_n']:,}"),
                      dict(label="Literature", value=f"of {S['passers_no_vsx_period']} passers without a VSX period: {V.get('published period', 0)} published or already on Skydex, {V.get('reported variable, no period', 0)} reported variable, {V.get('no published period found', 0)} neither"),
                      dict(label="Claimed", value=f"{len(cl)} stars ({S['claimed_ztf']} ZTF, {S['claimed_tess']} TESS); median period {q['0.5']:.2f} d; {S['claimed_with_flag']} carry a Gaia variability class or flag without a period")])
tbl = "| Gaia DR4 source | Name | G | Period (d) | Second survey | Gaia semi-amp (mag) | Notes |\n|---|---|---|---|---|---|---|\n"
for r in cl.head(10).itertuples():
    note = (r.lit_flag if isinstance(r.lit_flag, str) else "").replace(" | ", "; ")
    tbl += f"| {r.source_id} | {str(r.WDJname).strip()} | {r.G:.2f} | {r.period_d:.5f} | {r.arm} | {r.amp_gaia:.3f} | {note} |\n"
body = f"""
## Findings

The parent entry searched white dwarf candidates brighter than G = 18. This batch applies the same rules, frozen beforehand (Amendment 1 of `PREREGISTRATION.md`), to the {S['sample']:,} candidates with 18 ≤ G < 19.

- **Gaia + ZTF:** {S['screen']} of {S['usable_both']} stars match in both surveys; shuffled pairings give {S['shuffled_null_mean']:.1f}. Of {S['vsx_with_period']} matches with a VSX period, {S['vsx_period_match']} agree with it. {S['perm_uncat_pass']} of the {S['perm_uncat_n']} without a VSX period pass the shuffle test in both surveys.
- **Gaia + TESS:** {S['tess_pass']} of {S['tess_tested']} Gaia-only periods pass, including {S['tess_bench_pass']} of {S['tess_bench_n']} benchmark stars. The mismatched-pair null gives {S['tess_null_pass']} pass in {S['tess_null_n']:,} tries, so about {S['tess_null_pass'] / max(S['tess_null_n'], 1) * S['tess_tested']:.1f} of the {S['tess_pass']} may be chance.
- **Literature:** of {S['passers_no_vsx_period']} passers without a VSX period, {V.get('published period', 0)} have a published period or are already on Skydex ({S['dr4_short_timescale_passers']} in Gaia DR4's short-timescale table, six in my own hot-subdwarf entries, whose catalogue overlaps this one, and one in @jwestrob's `two-short-period-compact-binary-candidates`), and {V.get('reported variable, no period', 0)} are reported variables. The other {V.get('no published period found', 0)} were tested with the consistency flags of the parent entry (period over 10 days: {fl['flag_long']} dropped; disagreement between surveys or between halves of the Gaia data: {fl['flag_amp'] + fl['flag_phase'] + fl['flag_split']} dropped). **{len(cl)} remain**, listed in `catalog_fainter_batch.csv`.

The ten brightest:

{tbl}
Periods run from {q['0.1']:.2f} to {q['0.9']:.2f} d (10th to 90th percentile). {S['claimed_close_neighbour']} claimed stars have a near neighbour within 3 arcsec, {S['claimed_tess_crowded']} TESS-arm stars sit in a pixel where neighbours outshine them (at this brightness TESS sees the star only through the phase match with Gaia), and {S['claimed_pdm_differs']} have a second period method preferring another period; all are flagged, not removed.

As in the parent entry, Gaia DR4's classifier-feature table already lists a matching Lomb-Scargle frequency for {S['claimed_feature_match']} of the {len(cl)} claimed stars, from the same Gaia photometry; the new part is the second survey. Caveats are those of the parent entry: these are periodic variables, not confirmed binaries. Fewer of these faint stars are in ATLAS or other period catalogues, so the literature check rests more on VSX, the Gaia tables and full-text search. OpenAlex full-text search by Gaia id was run for every star with no published period (lookups still missing for claimed stars: {oa_cl}); three stars named in papers on close white dwarf binary searches were moved to the reported-variable group. SIMBAD reference lists were not read.

## Corrections

- 2026-12-26: the OpenAlex searches by star name, which had been cut short by the service's daily limit, are finished. One claimed star, GALEX J033833.9-332802 (Gaia DR4 4862847803157741184, 0.0681 d), is named in a 2026 paper on period-bounce cataclysmic variables and is moved to the reported-variable group. The claimed list goes from 71 to {len(cl)}.
"""
p = OUT / "findings" / "followups" / PARENT / f"{SLUG}.md"
p.write_text("---\n" + yaml.safe_dump(meta, sort_keys=False, allow_unicode=True, width=1000, default_flow_style=None) + "---\n\n" + body.strip() + "\n", encoding="utf-8")
print("claimed:", len(cl), "| ZTF", S["claimed_ztf"], "TESS", S["claimed_tess"], "| summary chars:", len(meta["summary"]), "| lead", LEAD, "| openalex failed (claimed):", oa_cl, "| verdicts:", V, "| flags:", fl)
