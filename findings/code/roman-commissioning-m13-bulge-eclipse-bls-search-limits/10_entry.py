"""Build the muse_eclipse Skydex draft (scoped limits entry with BLS
completeness; unresolved pixel-pass candidates listed, none claimed as an
eclipsing binary). Reads results tables; writes skydex/muse_eclipse/<id>/.
Usage: 10_entry.py
"""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import glob, shutil
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
WORK = os.path.join(ROOT, "work/muse_eclipse")
ID = "roman-commissioning-m13-bulge-eclipse-bls-search-limits"
DEST = os.path.join(ROOT, "skydex/muse_eclipse", ID)
ASSETS = os.path.join(DEST, "assets"); CODE = os.path.join(DEST, "code")


def yq(s):
    return "'" + str(s).replace("'", "''") + "'"


def main():
    cnt = pd.read_csv(os.path.join(WORK, "results/stage_counts.csv"))
    summ = cnt.groupby(["src", "mode"])[["n_usable", "n_trigger", "n_A2", "n_single", "n_pass"]].sum().reset_index()
    def tot(src, mode, col):
        r = summ[(summ['src'] == src) & (summ['mode'] == mode)]
        return int(r[col].iloc[0]) if len(r) else 0
    inj = pd.read_csv(os.path.join(WORK, "results/injection_cells.csv")) if os.path.exists(os.path.join(WORK, "results/injection_cells.csv")) else pd.DataFrame()
    pv_path = os.path.join(WORK, "results/pixel_vet.csv")
    pv = pd.read_csv(pv_path) if os.path.exists(pv_path) else pd.DataFrame()
    pp = pv[pv.get("pix_pass", 0) == 1] if len(pv) and "pix_pass" in pv else pd.DataFrame()
    chk_path = os.path.join(WORK, "results/passer_catalogue_checks.csv")
    chk = pd.read_csv(chk_path) if os.path.exists(chk_path) else pd.DataFrame()
    sim_path = os.path.join(WORK, "results/simbad_vsx_checks.csv")
    sim = pd.read_csv(sim_path) if os.path.exists(sim_path) else pd.DataFrame()
    os.makedirs(ASSETS, exist_ok=True); os.makedirs(CODE, exist_ok=True)
    # efficiency figure
    figfile = None
    if len(inj):
        fig, ax = plt.subplots(1, 2, figsize=(9, 3.2), sharey=True)
        for axx, src in zip(ax, ["m13", "bulge1054"]):
            sub = inj[inj.src == src]
            for dep, mk in [(0.10, "o"), (0.25, "s"), (0.50, "^")]:
                for duty in (0.05, 0.15):
                    s2 = sub[(sub.depth_inj == dep) & (sub.duty_inj == duty)]
                    if len(s2):
                        axx.plot(s2.P_inj, s2.rec, mk + "-", label=f"d={dep} q={duty}")
            axx.set_xscale("log"); axx.set_xlabel("injected period (d)"); axx.set_title(src)
            axx.set_ylim(-0.02, 1.02); axx.grid(alpha=0.3); axx.legend(fontsize=7)
        ax[0].set_ylabel("recovery fraction (frozen cuts)")
        fig.tight_layout()
        tmp = os.path.join(WORK, "figs/efficiency.png"); fig.savefig(tmp, dpi=110); plt.close(fig)
        out = os.path.join(ASSETS, "efficiency.webp")
        Image.open(tmp).convert("RGB").save(out, "WEBP", quality=82)
        figfile = "efficiency.webp"
    # passer figures (pixel-pass only, up to 6, matched by order in figs/)
    # screen-plane figure (from 11_summary.py) as secondary asset
    screen_asset = None
    sp = os.path.join(WORK, "figs/screen_plane.png")
    if os.path.exists(sp):
        Image.open(sp).convert("RGB").save(os.path.join(ASSETS, "screen_plane.webp"), "WEBP", quality=82)
        screen_asset = "screen_plane.webp"
    passer_assets = []
    if len(pp):
        figs = sorted(glob.glob(os.path.join(WORK, "figs/passer_*.png")))
        for i, (_, r) in enumerate(pp.head(6).iterrows()):
            # find fig mentioning sid
            cand = [f for f in figs if f"sid{int(r['sid'])}" in f and str(r["det"]) in f]
            if cand:
                out = os.path.join(ASSETS, f"cand{i+1}.webp")
                Image.open(cand[0]).convert("RGB").save(out, "WEBP", quality=82)
                passer_assets.append(f"cand{i+1}.webp")
    # bundle tables
    with open(os.path.join(CODE, "tables.txt"), "w") as f:
        for name in ["stage_counts.csv", "passer_catalogue_checks.csv", "pixel_vet.csv",
                     "injection_cells.csv", "simbad_vsx_checks.csv", "injection_summary.txt", "skydex_matches.csv", "summary.txt"]:
            p = os.path.join(WORK, "results", name)
            f.write(f"### {name}\n")
            f.write(open(p).read() if os.path.exists(p) else "(missing)\n")
            f.write("\n")
    scripts = ["01_m13.py", "02_bulge.py", "03_inject_m13.py", "04_inject_bulge.py", "05_collect.py",
               "06_pixelvet.py", "07_figures.py", "08_simbad.py", "09_inject_summary.py",
               "10_entry.py", "11_summary.py", "bls_lib.py", "common.py", "lcprep.py", "calcut.py",
               "vizier_copy.py", "run_queue.py", "run_all.sh"]
    for s in scripts:
        srcp = os.path.join(ROOT, "code/muse_eclipse", s)
        if os.path.exists(srcp):
            shutil.copy(srcp, os.path.join(CODE, s))
    n_m13 = tot("m13", "real", "n_usable"); n_bul = tot("bulge1054", "real", "n_usable")
    lines = []
    A = lines.append
    A("---")
    A(f"id: {ID}")
    A("name: 'Roman M13 and bulge eclipsing-binary BLS census: search and completeness limits'")
    A(f"batch_count: {len(pp)}") if len(pp) >= 2 else None  # validator: batch_count must be >=2 or omitted
    short = f"BLS eclipse search of {n_m13+n_bul} star series (M13 + bulge night 2); {len(pp)} unresolved pixel-pass candidate(s)"
    A(f"short_description: {yq(short[:120])}")
    claim = (f"A Box Least Squares search for short, deep eclipses (periods 0.03-0.75 d in M13 program 1055 and "
             f"0.03-0.21 d in the bulge program 1054 second night; depths at least 10%) was run on {n_m13} M13 and "
             f"{n_bul} bulge usable star time series with frozen cuts fixed before the search, against time-scrambled "
             f"and inverted controls through the identical pipeline. {len(chk)} deduplicated catalogue passers were "
             f"found in the real data ({tot('m13','real','n_pass')} M13, {tot('bulge1054','real','n_pass')} bulge, "
             f"before deduplication), against {tot('m13','scrambled','n_pass')+tot('bulge1054','scrambled','n_pass')} scrambled and "
             f"{tot('m13','inverted','n_pass')+tot('bulge1054','inverted','n_pass')} inverted passers. Passers were vetted on "
             f"Level-2 pixels (whole-PSF dimming) and against on-disk catalogues and the Skydex index; "
             f"{len(pp)} pass pixel vetting and are listed individually as unresolved candidates (nature not established), "
             f"and no new eclipsing binary is claimed. Injected box eclipses through the identical pipeline give the "
             f"recovery fractions in the attached tables, which bound the census completeness. This search covers "
             f"periods below the 2.4 h floor of the published M13 exoplanet BLS, all usable stars rather than its "
             f"target populations, and the bulge field, which that search did not cover.")
    A(f"claim: {yq(claim)}")
    A("claim_type: null-result")
    A("status: candidate")
    A("kind: eclipse-bls-search-limits")
    A("moving: false")
    A("discoverer: '@pmcao, Anna Cao, Alex Cao'")
    A("discovered_date: '2026-12-12'")
    A("viewer: figure")
    A("images:")
    A("  cutout: null"); A("  cutout_label: null"); A("  fov_arcsec: 36"); A("  survey: auto"); A("  blink_surveys: []"); A("  scale_label: null")
    if figfile:
        A(f"  figure: findings/assets/{ID}/{figfile}")
        A("  figure_caption: 'Recovery fraction for injected box eclipses through the identical trigger+BLS+frozen cuts, vs period, depth and duty cycle.'")
    else:
        A("  figure: null"); A("  figure_caption: null")
    A("coords:"); A("  ra_deg: null"); A("  dec_deg: null"); A("  epoch_mjd: null")
    A("identifiers:")
    A("- Roman programs 1055 (M13) and 1054 night 2 (bulge), F146 high-cadence time series")
    A("summary_rows:")
    A(f"- label: star time series searched (real)")
    A(f"  value: '{n_m13+n_bul}'")
    A(f"  dim: 'M13 {n_m13} (36 sets, 720+728 exposures) + bulge night 2 {n_bul} (108 units, 35 exposures); bulge night 1 excluded (trailed)'")
    A("- label: catalogue passers (real / scrambled / inverted)")
    A(f"  value: '{tot('m13','real','n_pass')+tot('bulge1054','real','n_pass')} / {tot('m13','scrambled','n_pass')+tot('bulge1054','scrambled','n_pass')} / {tot('m13','inverted','n_pass')+tot('bulge1054','inverted','n_pass')}'")
    A(f"  dim: 'deduplicated by position: {len(chk)}; pixel-pass unresolved: {len(pp)}'")
    A("- label: cuts frozen")
    A("  value: '2026-12-12 17:27 UTC'")
    A("  dim: 'before any BLS search; Amendment A1 17:35 UTC (event/in-point guards, from pilot controls only) in tables'")
    if len(inj):
        best = inj[(inj.depth_inj == 0.5) & (inj.duty_inj == 0.15)]
        A("- label: injection recovery (depth 50%, duty 15%)")
        A(f"  value: '{'; '.join(f'{r.src} P={r.P_inj:g}d: {r.rec:.2f}' for _, r in best.iterrows())}'")
        A("  dim: 'box eclipses on real curves through identical detrending, trigger, BLS and cuts; full cells in tables'")
    A("reproduce:")
    A(f"  command: sh findings/code/{ID}/run_all.sh")
    A("  files:")
    for fn, lab in [("tables.txt", "Concatenated result tables: stage counts, passer checks, pixel vetting, injection cells, catalogue checks"),
                    ("run_all.sh", "Full chain: gated search (1 worker, load<27), collect, figures, pixel vetting, catalogue checks, injections"),
                    ("01_m13.py", "M13 BLS search per set (real/inverted/scrambled)"),
                    ("02_bulge.py", "Bulge night-2 BLS search per unit"),
                    ("bls_lib.py", "Box trigger, distinct windows, BLS bands, folded metrics and frozen cuts"),
                    ("03_inject_m13.py", "M13 eclipse injections"),
                    ("04_inject_bulge.py", "Bulge eclipse injections"),
                    ("05_collect.py", "Stage counts, deduplication, bycatch matches"),
                    ("06_pixelvet.py", "Pixel-level vetting on L2 cutouts"),
                    ("07_figures.py", "Folded-curve figures for every passer"),
                    ("08_simbad.py", "SIMBAD/VSX checks with controls"),
                    ("09_inject_summary.py", "Injection recovery summary"),
                    ("10_entry.py", "This entry generator"), ("11_summary.py", "Recomputed stage counts, summary tables and screen-plane figure"),
                    ("lcprep.py", "Detrending copied from the lmcshort/muse_occulters pipeline"),
                    ("common.py", "Shared helpers"), ("calcut.py", "L2 cutout range-request reader"),
                    ("vizier_copy.py", "Read-only TAP client"), ("run_queue.py", "Load-gated job queue (max 1 worker, load<27)")]:
        A(f"  - path: findings/code/{ID}/{fn}")
        A(f"    label: {yq(lab)}")
    A("  data_inputs: Sister-search light-curve matrices for programs 1055 (work/m13/lc) and 1054 night 2 (work/bulge/lc) in the public Roman bucket s3://stpubdata/roman/public/ (anonymous), as rebuilt by the sister scripts; L2 calibrated images by HTTP range request for vetting; Skydex index and on-disk bycatch tables; SIMBAD/VSX TAP attempts recorded in the tables")
    A("credit:")
    A("  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'")
    A("  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'")
    A("  observed_by: 'Nancy Grace Roman Space Telescope, programs 1055 and 1054 (public commissioning release)'")
    A("reported_to: not yet")
    A("---"); A("")
    A("# Roman M13 and bulge eclipsing-binary BLS census: search and completeness limits"); A("")
    A("## What was searched"); A("")
    for _, r in summ.iterrows():
        A(f"- {r['src']} {r['mode']}: usable {int(r['n_usable'])}, trigger {int(r['n_trigger'])}, "
          f"repeat-prescreen (A2) {int(r['n_A2'])}, single-event class {int(r['n_single'])}, catalogue pass {int(r['n_pass'])}")
    A("")
    A("## Method in brief"); A("")
    A("Cuts were frozen on 2026-12-12 at 17:27 UTC before any BLS search; Amendment A1 (17:35 UTC, from pilot "
      "control behaviour only) added minimum in-eclipse point/event guards against sparse scrambled alignments. "
      "Detrending is copied read-only from the sister occulters/lmcshort pipeline (per-star median, per-exposure "
      "common mode by magnitude and position, per-star pixel-phase decorrelation for M13). The pipeline is: "
      "sliding-box dip trigger on all usable stars, a distinct-window repeat prescreen, then astropy "
      "BoxLeastSquares in period bands (M13 0.03-0.75 d; bulge 0.03-0.21 d) with frozen folded-depth, event-count, "
      "odd-even, aperture-confirmation, anti-sinusoid and centroid cuts, applied identically to real, "
      "time-scrambled and inverted data and to the injections. Bulge night 1 is excluded entirely (trailed first "
      "exposures). Periods longer than one series, eclipses whose individual events never reach the trigger, and "
      "the 33-day two-date class of the published M13 transit-like object (PR 567, position-checked and excluded "
      "from any new claim here) are outside this census and are stated limits.")
    A("")
    A("## Completeness (injections)"); A("")
    if len(inj):
        A("Box eclipses injected into raw fluxes of sampled usable stars and run through identical detrending, "
          "trigger, BLS and cuts. Recovery (period within 3%) by cell:"); A("")
        A("```"); A(inj.to_string(index=False)); A("```"); A("")
    else:
        A("Injection tables not yet built."); A("")
    A("## Catalogue passers and vetting"); A("")
    if len(chk):
        A(chk.to_string(index=False)); A("")
    else:
        A("No deduplicated catalogue passers."); A("")
    if len(pp):
        A(f"{len(pp)} passer(s) also pass pixel-level whole-PSF vetting and have no known-object match in the "
          "checks recorded in the tables; they are unresolved candidates (nature not established), not claimed "
          "eclipsing binaries. Their folded curves, measurements and pixel/latent/catalogue outcomes are in the "
          "attached tables and figures."); A("")
        for i, (_, r) in enumerate(pp.iterrows()):
            extra = f" (Figure: findings/assets/{ID}/cand{i+1}.webp)" if i < len(passer_assets) else ""
            A(f"{i+1}. RA {r['ra']:.6f}, Dec {r['dec']:.6f}; {r['src']} {r['det']} sid {int(r['sid'])}, "
              f"mag {r['mag']:.2f}, P={r['bls_period']:.5f} d, duration {r['bls_duration']:.4f} d, "
              f"depth {r['depth']:.3f}, folded SNR {r['snr']:.1f}; pixel depth (6 px) {r.get('pix_depth6', float('nan')):.3f}, "
              f"single-pixel share {r.get('pix_share1', float('nan')):.2f}, deficit offset {r.get('pix_cen_off', float('nan')):.2f} px, "
              f"predecessor-saturation flag {int(r.get('pix_sat_prev', 0))}.{extra}")
        A("")
    A("## Boundary with published searches"); A("")
    A("The published M13 exoplanet BLS (PR 567/568) searched periods from 2.4 h upward for main-sequence/member "
      "target populations only; this census covers 0.03 d (43 min) upward, all usable stars, deep eclipses, and "
      "the bulge field. The occulters search (PR 714) covered single 1-3 exposure dips; the M13 periodic-variable "
      "catalogue (PR 607) and the PFAC sine search (PR 754) are sine-based and have poor eclipse sensitivity, "
      "which this BLS search remedies in these fields. Single-event candidates here are listed in the tables "
      "only and are not claimed.")
    A("")
    A("## Files"); A("")
    if figfile:
        A(f"- findings/assets/{ID}/{figfile} — injection recovery figure")
    if screen_asset:
        A(f"- findings/assets/{ID}/{screen_asset} — frozen screen plane: catalogue depth vs folded SNR for real/scrambled/inverted A2 rows (cuts depth 0.10, SNR 10 dashed); real passers do not exceed controls")
    for fn in passer_assets:
        A(f"- findings/assets/{ID}/{fn} — folded curve for unresolved pixel-pass candidate")
    for fn in scripts:
        if os.path.exists(os.path.join(CODE, fn)):
            A(f"- findings/code/{ID}/{fn}")
    A(f"- findings/code/{ID}/tables.txt — concatenated result tables")
    A("")
    with open(os.path.join(DEST, ID + ".md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("wrote", os.path.join(DEST, ID + ".md"), "pixel-pass:", len(pp), "passers:", len(chk))


if __name__ == "__main__":
    main()
