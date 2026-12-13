"""Build Skydex draft for muse_bulgetransit: scoped limits entry. Pixel-pass
unknown passers listed as unresolved candidates only. Usage: 09_entry.py"""
import os, sys, glob, shutil
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(here, "..", ".."))
WORK = os.path.join(ROOT, "work/muse_bulgetransit")
ID = "roman-commissioning-bulge-small-depth-transit-search-limits"
DEST = os.path.join(ROOT, "skydex/muse_bulgetransit", ID)
ASSETS = os.path.join(DEST, "assets"); CODE = os.path.join(DEST, "code")
def yq(s): return "'" + str(s).replace("'", "''") + "'"
def main():
    cnt = pd.read_csv(os.path.join(WORK, "results/stage_counts.csv"))
    summ = cnt.groupby("mode")[["n_usable","n_searched","n_trigger","n_A2","n_pass"]].sum().reset_index()
    def tot(mode, col):
        r = summ[summ["mode"] == mode]
        return int(r[col].iloc[0]) if len(r) else 0
    injp = os.path.join(WORK, "results/injection_cells.csv")
    inj = pd.read_csv(injp) if os.path.exists(injp) else pd.DataFrame()
    pvp = os.path.join(WORK, "results/pixel_vet.csv")
    pv = pd.read_csv(pvp) if os.path.exists(pvp) else pd.DataFrame()
    pp = pv[pv.get("pix_pass", 0) == 1] if len(pv) and "pix_pass" in pv else pd.DataFrame()
    chkp = os.path.join(WORK, "results/passer_catalogue_checks.csv")
    chk = pd.read_csv(chkp) if os.path.exists(chkp) else pd.DataFrame()
    os.makedirs(ASSETS, exist_ok=True); os.makedirs(CODE, exist_ok=True)
    figfile = None
    if len(inj):
        fig, axes = plt.subplots(1, 3, figsize=(10, 3.2), sharey=True)
        for ax, P in zip(axes, sorted(inj.P_inj.unique())):
            s = inj[inj.P_inj == P]
            piv = s.pivot_table(index="depth_inj", columns="dur_inj", values="rec_frac")
            im = ax.imshow(piv.values, aspect="auto", vmin=0, vmax=1)
            ax.set_xticks(range(len(piv.columns))); ax.set_xticklabels([str(x) for x in piv.columns])
            ax.set_yticks(range(len(piv.index))); ax.set_yticklabels([str(x) for x in piv.index])
            ax.set_xlabel("duration d"); ax.set_title(f"P={P} d")
            for i in range(piv.shape[0]):
                for j in range(piv.shape[1]):
                    if np.isfinite(piv.values[i, j]):
                        ax.text(j, i, f"{piv.values[i,j]:.2f}", ha="center", va="center", fontsize=8)
        axes[0].set_ylabel("depth")
        fig.suptitle("Injection recovery (catalogue-level, period within 3%)")
        fig.colorbar(im, ax=axes, fraction=0.02); fig.tight_layout(rect=[0,0,0.95,0.92])
        tmp = os.path.join(WORK, "figs/efficiency.png"); fig.savefig(tmp, dpi=110); plt.close(fig)
        Image.open(tmp).convert("RGB").save(os.path.join(ASSETS, "efficiency.webp"), "WEBP", quality=82)
        figfile = "efficiency.webp"
    screen_asset = None
    sp = os.path.join(WORK, "figs/screen_plane.png")
    if os.path.exists(sp):
        Image.open(sp).convert("RGB").save(os.path.join(ASSETS, "screen_plane.webp"), "WEBP", quality=82)
        screen_asset = "screen_plane.webp"
    passer_assets = []
    ded = pd.read_csv(os.path.join(WORK, "results/passers_dedup.csv")) if os.path.exists(os.path.join(WORK, "results/passers_dedup.csv")) else pd.DataFrame()
    if len(pp):
        for i, (_, r) in enumerate(pp.head(6).iterrows()):
            cand = None
            if len(ded):
                m = np.where((np.abs(ded.ra.values - float(r["ra"])) < 1e-9) & (np.abs(ded.dec.values - float(r["dec"])) < 1e-9))[0]
                if len(m):
                    f = os.path.join(WORK, f"figs/fold_P{int(m[0])}.png")
                    if os.path.exists(f): cand = f
            if cand:
                Image.open(cand).convert("RGB").save(os.path.join(ASSETS, f"cand{i+1}.webp"), "WEBP", quality=82)
                passer_assets.append(f"cand{i+1}.webp")
    with open(os.path.join(CODE, "tables.txt"), "w") as f:
        for name in ["stage_counts.csv","summary.txt","passer_catalogue_checks.csv","pixel_vet.csv","injection_cells.csv","injection_by_sigma.csv","injection_by_mag.csv","simbad_checks.csv","simbad_checks.txt","skydex_matches.csv","catalogue_notes.txt"]:
            p = os.path.join(WORK, "results", name)
            f.write(f"### {name}\n"); f.write(open(p).read() if os.path.exists(p) else "(missing)\n"); f.write("\n")
    scripts = ["01_bulge.py","02_inject.py","03_collect.py","04_pixelvet.py","05_catalogue.py","06_simbad.py","07_figures.py","08_inject_summary.py","09_entry.py","bls_lib.py","common.py","calcut.py","vizier_copy.py","run_queue.py","run_all.sh"]
    for s in scripts:
        srcp = os.path.join(ROOT, "code/muse_bulgetransit", s)
        if os.path.exists(srcp): shutil.copy(srcp, os.path.join(CODE, s))
    nsearch = tot("real", "n_searched"); nusable = tot("real", "n_usable")
    lines = []; A = lines.append
    A("---"); A(f"id: {ID}")
    A("name: 'Bulge small-depth transit search (program 1054 night 2): search and completeness limits'")
    if len(pp) >= 2: A(f"batch_count: {len(pp)}")
    short = f"Small-depth (0.5-5.5%) BLS transit search of {nsearch} bulge star series; {len(pp)} unresolved pixel-pass candidate(s)"
    A(f"short_description: {yq(short[:120])}")
    pixsent = (f"{len(pp)} pass pixel vetting and are listed as unresolved candidates (nature not established), and no new planet is claimed. " if len(pp) else "none passes pixel vetting, and no new planet is claimed. ")
    claim = (f"A Box Least Squares search for periodic transits with depths 0.5-5.5% was run on {nsearch} searched star time series "
        f"(from {nusable} usable; per-point fractional scatter at most 2.5%) in Roman bulge program 1054 night 2 (108 units, 35 exposures, "
        f"about 5 h each), with cuts frozen on 2026-12-13 before the search and identical time-scrambled and inverted controls. "
        f"{tot('real','n_pass')} catalogue passers were found in the real data, against {tot('scrambled','n_pass')} scrambled and "
        f"{tot('inverted','n_pass')} inverted passers. Passers were vetted on Level-2 pixels and against on-disk catalogues, the Skydex index "
        f"and SIMBAD; {pixsent}"
        f"Catalogue-level box-transit injections through the identical pipeline give the recovery fractions in the tables, which bound the sensitivity. "
        f"This depth regime is disjoint from the published bulge eclipsing-binary BLS census (PR 903: trigger depth at least 8%, claim depth at least 10%), "
        f"and the bulge field was not covered by the published M13 exoplanet transit search.")
    A(f"claim: {yq(claim)}"); A("claim_type: null-result"); A("status: candidate"); A("kind: transit-search-limits"); A("moving: false")
    A("discoverer: '@pmcao, Anna Cao, Alex Cao'"); A("discovered_date: '2026-12-13'"); A("viewer: figure"); A("images:")
    A("  cutout: null"); A("  cutout_label: null"); A("  fov_arcsec: 36"); A("  survey: auto"); A("  blink_surveys: []"); A("  scale_label: null")
    if figfile:
        A(f"  figure: findings/assets/{ID}/{figfile}")
        A("  figure_caption: 'Catalogue-level recovery fraction for injected box transits through the identical trigger+BLS+frozen cuts, vs period, depth and duration.'")
    else:
        A("  figure: null"); A("  figure_caption: null")
    A("coords:"); A("  ra_deg: null"); A("  dec_deg: null"); A("  epoch_mjd: null"); A("identifiers:")
    A("- Roman program 1054 night 2 (bulge), F146 high-cadence time series, 108 detector-field units")
    A("summary_rows:"); A("- label: star time series searched (real)")
    A(f"  value: '{nsearch}'")
    A(f"  dim: 'of {nusable} usable (sigma_frac<=0.025 searched); 108 units x 35 exposures; night 1 excluded (trailed)'")
    A("- label: catalogue passers (real / scrambled / inverted)")
    A(f"  value: '{tot('real','n_pass')} / {tot('scrambled','n_pass')} / {tot('inverted','n_pass')}'")
    A(f"  dim: 'deduplicated by position (<2 arcsec): {len(chk)}; pixel-pass unresolved: {len(pp)}'")
    A("- label: cuts frozen"); A("  value: '2026-12-13 01:39 UTC'")
    A("  dim: 'before any BLS search; Amendment A1 01:41 UTC (block-spacing guard definition, from pilot aggregate counts only)'")
    if len(inj):
        best = inj[inj.depth_inj == 0.05]
        parts = []
        for _, r in best.iterrows():
            parts.append("P=%gd dur=%gd: %.2f" % (r.P_inj, r.dur_inj, r.rec_frac))
        A("- label: injection recovery (depth 5%)")
        A("  value: '" + "; ".join(parts) + "'")
        A("  dim: 'catalogue-level box transits on real curves through identical detrending/trigger/BLS/cuts; full cells in tables'")
    A("reproduce:"); A(f"  command: sh findings/code/{ID}/run_all.sh"); A("  files:")
    filelabs = [("tables.txt","Concatenated result tables: stage counts, passer checks, pixel vetting, injection cells, catalogue checks"),
        ("run_all.sh","Full chain: gated search (1 worker, load<27), collect, figures, pixel vetting, catalogue checks, injections"),
        ("01_bulge.py","Bulge night-2 small-depth transit search per unit (real/inverted/scrambled)"),
        ("bls_lib.py","Box trigger, distinct windows, BLS band, folded metrics and frozen cuts"),
        ("02_inject.py","Catalogue-level transit injections"),
        ("03_collect.py","Stage counts and deduplication of passers"),
        ("04_pixelvet.py","Pixel-level vetting on L2 cutouts"),
        ("05_catalogue.py","Skydex index, on-disk bycatch and PR903 passer checks"),
        ("06_simbad.py","SIMBAD checks with Algol control (pixel passers)"),
        ("07_figures.py","Folded-curve and screen-plane figures"),
        ("08_inject_summary.py","Injection recovery cells and strata"),
        ("09_entry.py","This entry generator"),("common.py","Shared helpers"),("calcut.py","L2 cutout range-request reader"),
        ("vizier_copy.py","Read-only TAP client"),("run_queue.py","Load-gated job queue (max 1 worker, load<27)")]
    for fn, lab in filelabs:
        A(f"  - path: findings/code/{ID}/{fn}"); A(f"    label: {yq(lab)}")
    A("  data_inputs: Sister-search light-curve matrices for program 1054 night 2 (work/bulge/lc) in the public Roman bucket s3://stpubdata/roman/public/ (anonymous); L2 calibrated images by HTTP range request for vetting; Skydex index and on-disk bycatch tables; SIMBAD TAP attempts recorded in the tables")
    A("credit:"); A("  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'")
    A("  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'")
    A("  observed_by: 'Nancy Grace Roman Space Telescope, program 1054 (public commissioning release)'"); A("reported_to: not yet")
    A("---"); A(""); A("# Bulge small-depth transit search (program 1054 night 2): search and completeness limits"); A("")
    A("## What was searched"); A("")
    for _, r in summ.iterrows():
        A(f"- {r['mode']}: usable {int(r['n_usable'])}, searched (sigma<=0.025) {int(r['n_searched'])}, trigger {int(r['n_trigger'])}, repeat-prescreen (A2) {int(r['n_A2'])}, catalogue pass {int(r['n_pass'])}")
    A(""); A("## Method in brief"); A("")
    A("Cuts were frozen on 2026-12-13 at 01:39 UTC before any BLS search; Amendment A1 (01:41 UTC, from pilot aggregate counts only) fixed the cadence-alias guard definition. "
      "Detrending is copied read-only from the sister bulge pipeline (per-star median, per-exposure common mode; no pixel-phase decorrelation, which 35 exposures cannot support). "
      "The pipeline is a sliding-box trigger (S>=4, trigger depth 0.5-6%) on stars with per-point scatter at most 2.5%, a two-window repeat prescreen, then astropy BoxLeastSquares "
      "(periods 0.035-0.20 d, durations 0.002-0.012 d) with frozen folded SNR (>=8), depth (0.5-5.5%), event-count, drop-best-event, odd-even, aperture-confirmation, anti-sinusoid, "
      "shoulder-shape, centroid and cadence-alias cuts, applied identically to real, time-scrambled and inverted data and to the injections. Night 1 is excluded (trailed first exposures, "
      "10 exposures only). Periods above about 0.20 d (fewer than two transits in a 5 h series), stars with scatter above 2.5%, and transits whose individual events never reach the "
      "trigger are outside this search and are stated limits.")
    A(""); A("## Completeness (injections)"); A("")
    if len(inj):
        A("Catalogue-level box transits injected into raw fluxes of sampled searched stars and run through identical detrending, trigger, BLS and cuts (pixel stage excluded, as stated). Recovery (period within 3%) by cell:"); A("")
        A("```"); A(inj.to_string(index=False)); A("```"); A("")
    else:
        A("Injection tables not yet built."); A("")
    A("## Catalogue passers and vetting"); A("")
    if len(pp):
        A(f"{len(pp)} passer(s) pass pixel-level whole-PSF vetting; they are listed below as unresolved candidates (nature not established), not claimed planets. Catalogue checks are recorded in the tables (Skydex index, on-disk bycatch/PR903 tables, SIMBAD for pixel passers)."); A("")
        for i, (_, r) in enumerate(pp.iterrows()):
            extra = f" (Figure: findings/assets/{ID}/cand{i+1}.webp)" if i < len(passer_assets) else ""
            A(f"{i+1}. RA {r['ra']:.6f}, Dec {r['dec']:.6f}; {r['det']} sid {int(r['sid'])}, mag {r['mag']:.2f}, P={r['bls_period']:.5f} d, duration {r['bls_duration']:.4f} d, depth {r['depth']:.3f}, folded SNR {r['snr']:.1f}; pixel depth (6 px) {r.get('pix_depth6', float('nan')):.3f}, single-pixel share {r.get('pix_share1', float('nan')):.2f}, deficit offset {r.get('pix_cen_off', float('nan')):.2f} px, predecessor-saturation flag {int(r.get('pix_sat_prev', 0))}, nearest-neighbour distance {r.get('nn_dist', float('nan')):.2f} px.{extra}")
        A("")
    if len(chk):
        A(chk.head(30).to_string(index=False)); A(""); A(f"({len(chk)} deduplicated passers in total; full table in tables.txt; top 30 by folded SNR shown.)"); A("")
    else:
        A("No deduplicated catalogue passers."); A("")
    A("## Boundary with published searches"); A("")
    A("The eclipsing-binary BLS census PR 903 searched the same bulge night-2 series at depths >=10% (trigger >=8%, injections >=10%); this search claims only 0.5-5.5% depths (trigger at most 6%), disjoint by construction, and a position match to a PR903 passer is flagged known regardless. "
      "The M13 exoplanet transit search (PR 567/568) covered M13 target populations at periods >=2.4 h and did not search the bulge. The occulters search (PR 714) covered single 1-3 exposure dips without a periodic fold. Single-transit events and periods >0.20 d in a 5 h series are not searched here.")
    A(""); A("## Files"); A("")
    if figfile: A(f"- findings/assets/{ID}/{figfile} — injection recovery figure")
    if screen_asset: A(f"- findings/assets/{ID}/{screen_asset} — screen plane: folded depth vs SNR for real/scrambled/inverted rows (claim band 0.5-5.5%, SNR 8)")
    for fn in passer_assets: A(f"- findings/assets/{ID}/{fn} — folded curve for unresolved pixel-pass candidate")
    for fn in scripts:
        if os.path.exists(os.path.join(CODE, fn)): A(f"- findings/code/{ID}/{fn}")
    A(f"- findings/code/{ID}/tables.txt — concatenated result tables"); A("")
    open(os.path.join(DEST, ID + ".md"), "w").write("\n".join(lines) + "\n")
    print("wrote", os.path.join(DEST, ID + ".md"), "pixel-pass:", len(pp), "passers:", len(chk))
if __name__ == "__main__":
    main()
