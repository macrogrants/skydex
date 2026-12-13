"""Figures, tables bundle and Skydex draft entry. Usage: 08_figs_entry.py"""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import glob, json, shutil
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
here = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(here, "..", ".."))
sys.path.insert(0, here)
import rr_lib as R
W = os.path.join(ROOT, "work/muse_bulgerrl")
ID = "roman-program-1054-bulge-rr-lyrae-search"
DRAFT = os.path.join(ROOT, "skydex/muse_bulgerrl", ID)


def readcsv(p):
    return pd.read_csv(p) if os.path.exists(p) else pd.DataFrame()


def savefig(fig, name):
    os.makedirs(os.path.join(W, "figs"), exist_ok=True)
    p = os.path.join(W, "figs", name + ".png")
    fig.savefig(p, dpi=110)
    plt.close(fig)
    from PIL import Image
    im = Image.open(p).convert("RGB")
    arr = np.asarray(im)
    assert arr.std() > 1.0, f"figure {name} looks empty (std={arr.std()})"
    wp = os.path.join(W, "figs", name + ".webp")
    im.save(wp, quality=82)
    print(name, "png std", round(float(arr.std()), 2), "webp KB", os.path.getsize(wp) // 1024)
    return wp


def main():
    harm_r = readcsv(os.path.join(W, "results/harmonic_real.csv"))
    harm_s = readcsv(os.path.join(W, "results/harmonic_scrambled.csv"))
    disp = readcsv(os.path.join(W, "results/disposition.csv"))
    pix = readcsv(os.path.join(W, "results/pixel_results.csv"))
    col = readcsv(os.path.join(W, "results/colour_results.csv"))
    inj = readcsv(os.path.join(W, "results/injections.csv"))
    kr = readcsv(os.path.join(W, "results/known_rr_recovery.csv"))
    th = json.load(open(os.path.join(W, "results/threshold.json"))) if os.path.exists(os.path.join(W, "results/threshold.json")) else {}
    S_min = th.get("S_min", np.nan)
    builds = [json.load(open(p)) for p in sorted(glob.glob(os.path.join(W, "results/build_f*.json")))]
    n_trig = sum(b.get("n_joined_trig", 0) for b in builds)
    n_pool = sum(b.get("n2_pooled", 0) for b in builds)
    # final candidates: disp not-known + pixel pass + colour pass
    final = []
    if len(disp) and len(pix):
        pp = pix[pix.get("pix_pass", 0) == 1] if "pix_pass" in pix else pd.DataFrame()
        cc = col[(col.kind == "candidate_prefilter") & (col.colour_checked == 1) & (col.colour_pass == 1)] if len(col) else pd.DataFrame()
        for _, r in pp.iterrows():
            okc = False
            if len(cc):
                d2 = ((cc.ra - r.ra) ** 2 + (cc.dec - r.dec) ** 2)
                okc = bool((d2 < (2 / 3600) ** 2).any())
            if okc:
                mrow = disp[(np.abs(disp.ra - r.ra) < 1e-9) & (np.abs(disp.dec - r.dec) < 1e-9)]
                rec = dict(ra=float(r.ra), dec=float(r.dec), mag=float(mrow.mag.iloc[0]) if len(mrow) else np.nan,
                           period=float(r.period_best), amp=float(r.amp_mag), dchi=float(r.dchi_harm))
                final.append(rec)
    # ---- Fig1 injections
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.6), sharey=True)
    if len(inj):
        inj = inj.copy(); inj["rec_alias"] = inj.passC1C6 * inj.alias_ok
        for ax, typ in zip(axes, ("RRab", "RRc")):
            sub = inj[inj.typ == typ]
            for A, g in sub.groupby("amp_inj"):
                gg = g.groupby("P_inj").agg(x=("rec_alias", "size"), y=("rec_alias", "mean")).reset_index()
                ax.plot(gg.P_inj, gg.y, "o-", label=f"amp {A:.2f} mag (n={int(gg.x.sum())})")
            ax.set_title(f"{typ} template injections"); ax.set_xlabel("injected period (d)")
            ax.set_ylim(-0.05, 1.05); ax.grid(alpha=0.3); ax.legend(fontsize=8)
        axes[0].set_ylabel("recovery (C1-C6 + alias-family period)")
    else:
        axes[0].text(0.5, 0.5, "no injections run", ha="center")
    fig.tight_layout(); savefig(fig, "recovery_vs_period")
    # ---- Fig2 folded curves
    examples = []
    if final:
        for c in final[:6]:
            examples.append(("candidate", c["ra"], c["dec"], c["period"], c["amp"]))
    fold_rows = []
    if len(harm_r):
        pr = harm_r[harm_r.passC1C6 == 1].sort_values("dchi_harm", ascending=False).head(4)
        for _, r in pr.iterrows():
            fold_rows.append((r, "C1-C6 passer (see disposition)"))
    if len(kr):
        kk = kr[(kr.in_harmonic == 1) & (kr.get("alias_period_ok", 0) == 1)].head(2) if "alias_period_ok" in kr else pd.DataFrame()
        for _, r in kk.iterrows():
            mrow = harm_r[(harm_r.field == r.field) & (harm_r.unit2 == r.unit2) & (harm_r.sid2 == r.sid2)]
            if len(mrow):
                fold_rows.append((mrow.iloc[0], f"known {r.cls} catP={r.cat_period:.3f}d"))
    n_panels = max(1, min(6, (len(final[:6]) or len(fold_rows))))
    fig, axes = plt.subplots(1, n_panels, figsize=(3.2 * n_panels, 3.4), squeeze=False)
    axl = axes[0]
    if final:
        items = [(None, c) for c in final[:6]]
        labels = [f"candidate P={c['period']:.3f} A={c['amp']:.2f}" for _, c in items]
        src = []
        for _, c in items:
            mrow = harm_r[(np.abs(harm_r.ra - c["ra"]) < 1e-9) & (np.abs(harm_r.dec - c["dec"]) < 1e-9)]
            src.append(mrow.iloc[0] if len(mrow) else None)
    else:
        src = [r for r, _ in fold_rows[:6]]; labels = [lab for _, lab in fold_rows[:6]]
    for ax, r, lab in zip(axl, src, labels):
        if r is None:
            ax.text(0.5, 0.5, "no example", ha="center"); continue
        F = int(r.field); i = int(r.idx)
        d = np.load(os.path.join(W, "joined", f"f{F}_triggered.npz"))
        t = np.array(d["t"], "f8"); seg = np.array(d["seg"]); y = np.array(d["Y"][i], "f8"); mask = np.array(d["MASK"][i])
        coef = np.array([float(x) for x in str(r.coef_str).split(";")])
        fbest = 1.0 / float(r.period_best)
        ph = ((t - t.min()) * fbest) % 1.0
        grid = np.linspace(0, 1, 200); tt = t.min() + grid / fbest
        Xg = R.design(tt, np.ones(len(tt), int), fbest); Xg[:, 0] = 0
        mod = Xg @ coef
        ax.plot(grid, mod, "-", lw=1.2)
        for sg, mk in ((0, "s"), (1, "o")):
            mm = mask & (seg == sg)
            ax.plot(ph[mm], y[mm], mk, ms=3, alpha=0.8, label=f"night{sg+1}")
        ax.set_title(lab, fontsize=9); ax.set_xlabel("phase"); ax.grid(alpha=0.3)
    axl[0].set_ylabel("fractional flux residual")
    fig.tight_layout(); savefig(fig, "folded_examples")
    # ---- Fig3 screen plane
    fig, ax = plt.subplots(figsize=(8, 4.2))
    if len(harm_s):
        ax.scatter(harm_s.amp_mag, harm_s.dchi_harm, s=8, marker="x", alpha=0.5, label=f"scrambled harmonic (n={len(harm_s)})")
    if len(harm_r):
        pp = harm_r[harm_r.passC1C6 == 1]; ff = harm_r[harm_r.passC1C6 == 0]
        ax.scatter(ff.amp_mag, ff.dchi_harm, s=10, alpha=0.6, label=f"real, fail C1-C6 (n={len(ff)})")
        if len(pp):
            ax.scatter(pp.amp_mag, pp.dchi_harm, s=35, color="red", label=f"real pass C1-C6 (n={len(pp)})")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.axhline(100, color="k", ls="--", lw=1, label="C1 dchi_harm=100")
    ax.set_xlabel("harmonic amplitude (mag, F146 peak-to-peak)")
    ax.set_ylabel("delta-chi2 harmonic")
    ax.set_title("Stage-H plane: real vs scrambled"); ax.legend(fontsize=8); ax.grid(alpha=0.3, which="both")
    fig.tight_layout(); savefig(fig, "stageH_plane")
    # ---- tables bundle
    def txt_of(path, max_lines=400):
        if not os.path.exists(path):
            return "(missing)"
        lines = open(path).read().splitlines()
        return "\n".join(lines[:max_lines]) + (f"\n... truncated at {max_lines} lines" if len(lines) > max_lines else "")
    kr_lines = []
    if len(kr):
        kr_lines.append(f"VSX RR matched rows parsed={len(kr)} in_triggered_joined={int(kr.in_triggered_joined.sum())} "
                        f"in_harmonic={int(kr.in_harmonic.sum())} passC1C6={int(kr.passC1C6.sum())}")
        if "alias_period_ok" in kr:
            hh = kr[kr.in_harmonic == 1]
            kr_lines.append(f"alias-family period ok={int(hh.alias_period_ok.sum())} exact1pc={int(hh.exact_period_ok.sum())} of harmonic={len(hh)}")
        for cls, g in kr.groupby("cls"):
            kr_lines.append(f"{cls}: n={len(g)} trig={int(g.in_triggered_joined.sum())} harm={int(g.in_harmonic.sum())} pass={int(g.passC1C6.sum())}")
    inj_lines = []
    if len(inj):
        g = inj.groupby(["typ", "P_inj", "amp_inj"]).agg(n=("passC1C6", "size"), rec=("passC1C6", "mean"),
                                                         alias=("alias_ok", "mean"), trig=("trig_proxy_pass", "mean")).reset_index()
        inj_lines.append(g.to_csv(index=False))
    parts = []
    parts.append("### build_counts.json (concatenated per field)")
    for b in builds:
        parts.append(json.dumps(b))
    parts.append("### threshold.json"); parts.append(json.dumps(th, indent=1))
    parts.append("### known_summary.txt"); parts.append(txt_of(os.path.join(W, "results/known_summary.txt")))
    parts.append("### known_rr_recovery_binned"); parts.append("\n".join(kr_lines))
    parts.append("### injections_by_cell"); parts.append("\n".join(inj_lines))
    parts.append("### disposition_C1C6_passers"); parts.append(txt_of(os.path.join(W, "results/disposition.csv"), 200))
    parts.append("### harmonic_real_top"); 
    if len(harm_r):
        parts.append(harm_r.sort_values("dchi_harm", ascending=False).head(60).to_csv(index=False))
    parts.append("### pixel_results"); parts.append(txt_of(os.path.join(W, "results/pixel_results.csv"), 200))
    parts.append("### colour_results"); parts.append(txt_of(os.path.join(W, "results/colour_results.csv"), 200))
    parts.append("### skydex_checks"); parts.append(txt_of(os.path.join(W, "results/skydex_checks.txt"), 120))
    parts.append("### RULES.md"); parts.append(txt_of(os.path.join(W, "RULES.md"), 400))
    tables = "\n\n".join(parts)
    # ---- counts for entry
    n_harm_r = len(harm_r); n_harm_s = len(harm_s)
    n_pass_r = int(harm_r.passC1C6.sum()) if n_harm_r else 0
    n_pass_s = int(harm_s.passC1C6.sum()) if n_harm_s else 0
    n_known_rr_trig = int(kr.in_triggered_joined.sum()) if len(kr) else 0
    n_known_rr_pass = int(kr.passC1C6.sum()) if len(kr) else 0
    claim_type = "candidate" if final else "null-result"
    short = (f"Roman 1054 bulge RR Lyrae two-night period search: {n_pass_r} C1-C6 passers, "
             f"{len(final)} new candidate(s); scoped limits in entry")[:120]
    cand_txt = "\n".join(
        f"- RA {c['ra']:.5f}, Dec {c['dec']:.5f}: P={c['period']:.4f} d, F146 amp={c['amp']:.2f} mag, "
        f"F146 mag={c['mag']:.2f}, delta-chi2={c['dchi']:.0f}; pixel pass, colour pass, not in VSX/VIVACE/OGLE-OCVS on disk."
        for c in final) or "- None. Zero new RR Lyrae candidates pass period+pixel+not-known together."
    if final:
        claim = (f"A two-night (2026-09-15/16 and 2026-09-29/30) RR Lyrae period search of Roman program 1054 F146 "
                 f"light curves with frozen period, amplitude, magnitude and colour windows (rules frozen 2026-12-12, "
                 f"before the search) finds {len(final)} new candidate(s) listed below, each passing the harmonic "
                 f"period cuts, aperture confirmation, alias-margin, pixel verification and on-disk catalogue "
                 f"disposition. The search is blind to catalogued RR Lyrae periods, which are used afterwards as a "
                 f"positive control. Cadence limits (40 points in two clusters 14.1 d apart) and the alias-ambiguous "
                 f"class are stated in the entry; candidates are not claimed as confirmed RR Lyrae.")
    else:
        claim = (f"A two-night (2026-09-15/16 and 2026-09-29/30) RR Lyrae period search of Roman program 1054 F146 "
                 f"light curves with frozen period, amplitude, magnitude and colour windows (rules frozen 2026-12-12, "
                 f"before the search) finds no new RR Lyrae candidate passing period, pixel and not-known together. "
                 f"Catalogue-passers are dispositioned against the on-disk VSX, VIVACE and OGLE-OCVS tables; the "
                 f"scrambled-time control and RR-template injections at the real cadence bound the false-alarm rate "
                 f"and period recovery. The result is a scoped limit: the two-cluster cadence (at most 40 points, "
                 f"14.1 d baseline) leaves most long-period RRab signals alias-ambiguous, as quantified by the "
                 f"injection recovery versus period in the attached tables.")
    md = f"""---
id: {ID}
name: 'Roman program 1054 bulge RR Lyrae period search: two-night search, controls and limits'
short_description: '{short}'
claim: '{claim}'
claim_type: {claim_type}
status: candidate
kind: bulge-rr-lyrae-period-search
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: figure
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{ID}/recovery_vs_period.webp
  figure_caption: 'Recovery of injected RRab/RRc templates at the real two-night cadence (frozen C1-C6 cuts plus alias-family period success) vs injected period, by F146 amplitude.'
coords:
  ra_deg: null
  dec_deg: null
identifiers:
- Roman program 1054 (Galactic bulge time-domain survey), F146 nights 2026-09-15/16 and 2026-09-29/30
- On-disk catalogues: VSX (B/vsx/vsx), VIVACE (J/MNRAS/509/2566/vivace), OGLE-OCVS bulge classes, all obtained 2026-12-11
summary_rows:
- label: 'triggered joined stars searched'
  value: '{n_trig}'
  dim: 'from {n_pool} night-2 pooled stars in 6 fields; 5 kept night-1 points (first-of-visit dropped) + 35 night-2 points, 14.1 d baseline'
- label: 'stage-H passers C1-C6 (real / scrambled)'
  value: '{n_pass_r} / {n_pass_s}'
  dim: 'screen S_min={S_min:.1f} from scrambled p99; harmonic stars {n_harm_r} real / {n_harm_s} scrambled'
- label: 'known VSX RR in universe / pass C1-C6'
  value: '{n_known_rr_trig} / {n_known_rr_pass}'
  dim: 'blind positive control; period recovery in tables'
- label: 'new candidates'
  value: '{len(final)}'
  dim: 'period + pixel + not-known + colour all pass (see Candidates)'
- label: cuts frozen
  value: '2026-12-12 22:33 UTC'
  dim: 'before any period search; Amendments A1-A3 in tables (within-visit sigma; screen threshold; cadence-feasible phase coverage and F087 colour partner)'
reproduce:
  command: sh findings/code/{ID}/run_all.sh
  files:
  - path: findings/code/{ID}/tables.txt
    label: 'Concatenated result tables: build counts, threshold, known-RR recovery, injection cells, disposition, pixel and colour checks, Skydex check, frozen rules'
  - path: findings/code/{ID}/run_all.sh
    label: 'Gated chain (1 worker, load<27): build, scrambled screen, threshold, real screen, harmonic stages, injections, known recovery, pixel/colour, this entry'
  - path: findings/code/{ID}/01_build.py
    label: 'Joined two-night light curves, detrending copied from muse_eclipse, period-blind varindex trigger'
  - path: findings/code/{ID}/02_screen.py
    label: 'Single-sinusoid screen (real and scrambled)'
  - path: findings/code/{ID}/03_threshold.py
    label: 'Screen threshold from scrambled distribution (Amendment A2 formula)'
  - path: findings/code/{ID}/04_harmonic.py
    label: 'Two-harmonic refit, alias margin, aperture and leave-one-out cuts'
  - path: findings/code/{ID}/05_known.py
    label: 'Blind known-RR recovery and VSX/VIVACE/OGLE-OCVS disposition on disk'
  - path: findings/code/{ID}/06_inject.py
    label: 'RR template injections at the real cadence into quiet stars'
  - path: findings/code/{ID}/07_pixel.py
    label: 'Level-2 pixel verification, median colours from on-disk compact catalogues, Skydex index check'
  - path: findings/code/{ID}/08_figs_entry.py
    label: 'Figures and this entry generator'
  - path: findings/code/{ID}/rr_lib.py
    label: 'Shared detrending, periodogram and harmonic-metrics library'
  - path: findings/code/{ID}/calcut.py
    label: 'Level-2 cutout range-request reader (copied from muse_eclipse)'
  - path: findings/code/{ID}/common.py
    label: 'Range-request helpers (copied from muse_eclipse)'
  data_inputs: Roman program 1054 F146 light-curve products and compact per-exposure catalogues of the earlier bulge searches (read only), the public bucket for Level-2 spot-check cutouts, varindex night-2 product, and on-disk VSX, VIVACE and OGLE-OCVS tables obtained 2026-12-11; no new external catalogue queries were made
credit:
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  observed_by: 'Nancy Grace Roman Space Telescope, program 1054 (public commissioning release)'
reported_to: not yet
---

# Roman program 1054 bulge RR Lyrae period search

## What was searched

Roman program 1054 F146 light curves on the two nights 2026-09-15/16 (60 exposures; 5 kept per star here after dropping trailed first-of-visit exposures) and 2026-09-29/30 (210 exposures; 35 per star), joined per star across nights by position within each of the six fields (14.1 d baseline, at most 40 points). This is a search for RR Lyrae pulsation periods in the Roman data themselves. It is distinct from the published bulge variable recovery census (cross-match of catalogued variables against frozen Roman variability flags, no Roman period fitted), from the coarse 0.4-12 h single-sine within-night index in the bulge varindex product (night 2 only, used here only as a period-blind trigger), from the BLS eclipse search on the same night-2 curves (which explicitly rejects sine-like signals), and from the single-dip occulter search. The dated rules were frozen on 2026-12-12 before any period search. Amendments A1-A2 were made from a field-0 timing test and aggregate scrambled statistics only; Amendment A3 (cadence-feasible phase-coverage cut and the F087 colour partner, after aggregate diagnostics showed the frozen forms were not feasible on this cadence/footprint) was applied uniformly to real, scrambled, injection and known samples before the reported candidate list was produced, and supersedes the first-pass results. All amendments are in the tables bundle.

Detrending is copied from the bulge eclipse/occulters pipeline (per-star median, per-exposure common mode, within-visit noise sigma per Amendment A1). The search universe is period-blind: stars in the F146 magnitude window 15.5-19.0 (bulge distance modulus 14.5-14.7, RR Lyrae M_F146 about -0.6..0.0, A_F146 about 0.8-4.0, widened; the matched known RR population has median F146 16.75) whose night-2 varindex flag passes the 99th-percentile visit-chi2 or 99.9th-percentile sinusoid threshold and which match across both nights: {n_trig} stars from {n_pool} pooled night-2 stars. No catalogue period, class or position entered the trigger or search.

Two stages: a single-sinusoid screen over frequencies 0.952-5.556/day (periods 0.18-1.05 d; RRab 0.38-1.05 d, RRc 0.18-0.45 d) with a free offset per night, thresholded by a formula fixed on the scrambled control before the real screen (S_min={S_min:.1f}); then a two-harmonic refit with amplitude, aperture-confirmation, phase-coverage, leave-one-out and alias-margin cuts (frozen C1-C6 in the rules). An alias margin below 12 demotes a star to alias-ambiguous, never a candidate: with two clusters 14.1 d apart, frequency sidelobes every 0.071/day are expected, and night 2 alone spans 0.21 d, less than one RRab cycle. Colour is used only as a wide sanity window for passers (median colours from the near-simultaneous F087 compact catalogues and the later-epoch F213 catalogues; bulge reddening makes colour a weak RR discriminator here, stated in the rules (the F062 footprint does not cover most of these fields; Amendment A3)).

## Controls and positive controls

Scrambled-time control (one permutation per star within each night, seed 20261212) through the identical screen and harmonic stages: {n_harm_s} scrambled harmonic stars, {n_pass_s} passing C1-C6, against {n_harm_r} real harmonic stars and {n_pass_r} real C1-C6 passers. The stage-H plane figure shows both.

Blind known-RR recovery: VSX RRAB/RRC/RRD rows matched to the night-2 varindex sample by the earlier census ({n_known_rr_trig} fall in the joined triggered universe) were carried through the identical search with their catalogue periods withheld; {n_known_rr_pass} pass C1-C6, and period recovery (alias-family and exact-1-percent) by class is in the tables. This rate, not the raw passer count, is the sensitivity statement for known RR Lyrae at these magnitudes.

Injections: RRab/RRc templates at six periods (0.25-0.90 d) and three F146 amplitudes (0.20/0.35/0.50 mag) multiplied into quiet joined stars at the real cadence (two templates x 18 cells, counts in tables; pixel stage excluded). Recovery versus period (figure) falls with period as the cadence audit predicts; cells are reported individually in the tables bundle, including the trigger-proxy pass fraction (labelled a proxy).

## Candidates

{cand_txt}

Every C1-C6 passer was dispositioned against the on-disk VSX, VIVACE and OGLE-OCVS tables (1 arcsec, offsets from the earlier census; provenance and query dates in the tables). Not-known prefilter passers were pixel-verified on Level-2 cutouts (whole-PSF max/min amplitude, difference-image centroid and single-pixel share, preceding-exposure latent check) and colour-checked; the Skydex index was queried with the AT 2026amvp control (recorded in the tables). Any element that could not be checked is recorded as not checked in the tables and downgrades the affected claim accordingly; nothing was reported anywhere.

## Scoped limits (read with the candidate list)

- Periods outside 0.18-1.05 d, F146 peak-to-peak amplitudes below 0.12 mag (RRc) or 0.22 mag (RRab), and stars outside F146 15.5-19.0 or unmatched across the two nights are outside this search. Night-1 coverage matches only about 40 percent of pooled night-2 stars in a field, so the joined universe is a subset of the night-2 sample.
- Within the searched window, recovery is cadence-limited: the injection grid and the blind known-RR recovery (tables) quantify it versus period, amplitude and magnitude. Alias-ambiguous stars (alias margin < 12 or insufficient per-night phase coverage) are counted in the tables, not claimed.
- Colour bounds are wide by construction (reddening and random-phase colour epochs); a colour pass is a sanity check, not RR confirmation. Pixel verification is catalogue-photometry versus Level-2 pixels for passers only (cap 40 by delta-chi2 in the rules); passers beyond the cap, if any, are listed in the tables as not pixel-vetted.
- Catalogue disposition uses only the on-disk tables obtained 2026-12-11 (VSX, VIVACE, OGLE-OCVS via the earlier census products). Gaia and SIMBAD were not queried; objects absent from those three tables are "not in the on-disk tables", not proven new.

## Not checked

No new external queries were made. Direct VSX/VIVACE/OGLE queries beyond the on-disk tables, Gaia and SIMBAD checks, and any Skydex entries added after the local index was last built are recorded as not checked where they arise. Night-1 first-of-visit exposures were excluded entirely (trailed). No light curve was corrected for Blazhko modulation; strong Blazhko RR Lyrae may fail the harmonic or phase-coverage cuts and are part of the stated incompleteness.
"""
    os.makedirs(os.path.join(DRAFT, "assets"), exist_ok=True)
    os.makedirs(os.path.join(DRAFT, "code"), exist_ok=True)
    with open(os.path.join(DRAFT, ID + ".md"), "w") as f:
        f.write(md)
    for name in ("recovery_vs_period", "folded_examples", "stageH_plane"):
        shutil.copy(os.path.join(W, "figs", name + ".webp"), os.path.join(DRAFT, "assets", name + ".webp"))
    with open(os.path.join(DRAFT, "code", "tables.txt"), "w") as f:
        f.write(tables)
    for fn in glob.glob(os.path.join(here, "*.py")) + glob.glob(os.path.join(here, "*.sh")):
        shutil.copy(fn, os.path.join(DRAFT, "code"))
    print("entry written; final candidates:", len(final), "claim_type:", claim_type)


if __name__ == "__main__":
    main()
