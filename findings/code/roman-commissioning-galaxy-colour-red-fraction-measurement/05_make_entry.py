import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import json
import numpy as np
import pandas as pd

ID = "roman-commissioning-galaxy-colour-red-fraction-measurement"
TH = json.load(open("work/muse_quench/thresholds.json"))
SZ = pd.read_csv("work/muse_quench/results/stepzero_summary.csv", dtype={"prog": str})
FR = pd.read_csv("work/muse_quench/results/fractions_primary.csv", dtype={"prog": str})
SEC = pd.read_csv("work/muse_quench/results/fractions_secondary.csv", dtype={"prog": str})
SHS = pd.read_csv("work/muse_quench/results/shuffle_slopes.csv", dtype={"prog": str})
SPL = pd.read_csv("work/muse_quench/results/splits.csv", dtype={"prog": str})
INJ = pd.read_csv("work/muse_quench/results/inject_colour.csv", dtype={"prog": str})
LAB = {"1049": "COSMOS 1049", "1062": "EDFS 1062", "1084": "PFAC 1084"}
COLNAME = {"1049": "F062-F158", "1062": "F062-F158", "1084": "F106-F184"}
COLS = {"1049": "#257de0", "1062": "#f47230", "1084": "#2aa56b"}


def fmt(x, d=3):
    try:
        return "%.*g" % (d, float(x))
    except Exception:
        return "?"


def sep(p):
    return TH["colours"][f"{p}|{COLNAME[p]}"]["separator"]


def bim(p):
    return TH["colours"][f"{p}|{COLNAME[p]}"]["bimodal"]


def rel(p):
    t = FR[(FR.prog == p) & (FR.reliable == True)]  # noqa: E712
    if not len(t):
        return (np.nan, np.nan, 0)
    return (float(t.mag_lo.min()), float(t.mag_hi.max()), len(t))


def fat(p, lo):
    t = FR[(FR.prog == p) & np.isclose(FR.mag_lo, lo)]
    return t.iloc[0] if len(t) else None


def injat(p, kind, mag):
    t = INJ[(INJ.prog == p) & (INJ.kind == kind) & np.isclose(INJ.mag_true, mag)]
    return float(t.frac_recovered.iloc[0]) if len(t) else np.nan


# --- figure conversion PNG -> webp <=150KB ---
os.makedirs(f"skydex/muse_quench/{ID}", exist_ok=True)
from PIL import Image
for name in ("stepzero_histograms", "colour_vs_mag", "redfraction_vs_mag", "completeness"):
    im = Image.open(f"work/muse_quench/figs/{name}.png").convert("RGB")
    im.thumbnail((1400, 1400))
    dstp = f"skydex/muse_quench/{ID}/{name}.webp"
    for q in (80, 65, 50, 40, 30):
        im.save(dstp, quality=q)
        if os.path.getsize(dstp) <= 150000:
            break
    while os.path.getsize(dstp) > 150000 and im.size[0] > 500:
        w, h = im.size
        im = im.resize((int(w * 0.85), int(h * 0.85)))
        im.save(dstp, quality=40)
    print(name, "webp", os.path.getsize(dstp), "bytes")
    assert os.path.getsize(dstp) <= 150000

# --- tables bundle ---
with open(f"skydex/muse_quench/{ID}/tables.txt", "w") as f:
    for name, df in [
        ("fractions_primary.csv colour-selected red fraction vs m158, primary colour per field", FR),
        ("fractions_secondary.csv secondary colours + S/N>=3 sensitivity (diagnostics only)", SEC),
        ("shuffle_slopes.csv colour-shuffle slope control summary", SHS),
        ("shuffle_bins.csv per-bin real vs shuffled-median fractions", pd.read_csv("work/muse_quench/results/shuffle_bins.csv", dtype={"prog": str})),
        ("splits.csv RA/Dec half-field splits", SPL),
        ("inject_colour.csv catalogue-level colour-recovery by red/blue templates", INJ),
        ("stepzero_summary.csv bimodality/GMM diagnostics per colour", SZ),
        ("stepzero_hist.csv step-zero colour histograms (0.1 mag bins)", pd.read_csv("work/muse_quench/results/stepzero_hist.csv", dtype={"prog": str})),
    ]:
        f.write("### %s\n" % name)
        f.write(df.to_csv(index=False))
        f.write("\n")
    f.write("### thresholds.json (frozen separators, Amendment A1)\n")
    f.write(json.dumps(TH, indent=1, sort_keys=True) + "\n")
    f.write("### RULES.md\n")
    f.write(open("work/muse_quench/RULES.md").read() + "\n")

# --- dynamic numbers for body ---
def rel_text(p):
    lo, hi, n = rel(p)
    if n == 0:
        return "no headline-reliable bin"
    return f"{lo:.1f}-{hi:.1f} mag ({n} bins)"


def endpoints_text(p):
    lo, hi, n = rel(p)
    if n == 0:
        return "no reliable bin to quote"
    a = fat(p, lo)
    b = fat(p, hi - 0.5)
    return ("faintest reliable bin %.1f-%.1f: f=%s+-%.3f (N_col=%d); brightest reliable bin %.1f-%.1f: f=%s+-%.3f (N_col=%d)"
            % (hi - 0.5, hi, fmt(b.f_red), b.f_err, int(b.n_col), lo, lo + 0.5, fmt(a.f_red), a.f_err, int(a.n_col)))


def slope_text():
    out = []
    for r in SHS.itertuples():
        out.append("%s: real slope %s per mag vs shuffled median %s (16-84%% %s to %s; fraction of shuffled |slope| >= |real| is %s)"
                   % (LAB[r.prog], fmt(r.slope_real_permag, 3), fmt(r.slope_shuffle_median, 3),
                      fmt(r.slope_shuffle_p16, 3), fmt(r.slope_shuffle_p84, 3),
                      fmt(r.frac_shuffle_slopes_ge_abs_real, 3)))
    return "; ".join(out)


def split_text():
    out = []
    h = SPL[SPL.headline == True]  # noqa: E712
    for (prog, axis, glo), g in h.groupby(["prog", "axis", "mag_lo"]):
        lo = g[g.half == "lo"]
        hi = g[g.half == "hi"]
        if len(lo) and len(hi):
            lo, hi = lo.iloc[0], hi.iloc[0]
            z = abs(lo.f_red - hi.f_red) / max(np.sqrt(lo.f_err ** 2 + hi.f_err ** 2), 1e-9)
            out.append(f"{prog} {axis} {glo:.0f}-{glo+2:.0f}: {fmt(lo.f_red)} vs {fmt(hi.f_red)} ({z:.1f} sigma)")
    return "; ".join(out) if out else "no headline half-field comparison had both halves"


def sec_text():
    out = []
    for (prog, colour), g in SEC.groupby(["prog", "colour"]):
        gg = g[(g.n_col >= 100)]
        if not len(gg):
            continue
        r = gg.sort_values("mag_c")
        out.append(f"{prog} {colour}: f={fmt(r.iloc[0].f_red)} at {fmt(r.iloc[0].mag_c,3)} to f={fmt(r.iloc[-1].f_red)} at {fmt(r.iloc[-1].mag_c,3)} over bins with N_col>=100")
    return "; ".join(out)


body = []
body.append("## What was measured\n")
body.append(
    "The colour-selected red fraction of catalogue galaxies as a function of apparent magnitude in the three Roman commissioning "
    "deep fields (1049 COSMOS, 1062 EDFS, 1084 PFAC), from the pooled per-filter median L4 catalogues built for the faint-counts "
    "measurement (1.5 arcsec dedup; reuse stated in the attached rules, rebuild scripts in that bundle). The galaxy sample applies "
    "the faint-counts frozen morphology cut (F158 S/N at least 5, median psf_flags 0, r50 at least 0.15 arcsec, fwhm at least "
    "0.22 arcsec, kron/psf at least 1.25; no cut on image_flags, no colour cut on the sample itself). Colours are kron-flux AB "
    "colours, measurable only where both bands have S/N at least 5. The primary colour is F062-F158 in 1049 and 1062 (the only "
    "blue-to-near-IR pair both fields share at comparable area) and F106-F184 in 1084 (1084 has no F062; F106 and F184 are its "
    "widest-baseline pair at comparable area). Because the 1084 colour differs, its red fraction is a different observed-frame "
    "selection and is not directly comparable with the other two fields as a physical quantity. This is a measurement entry; "
    "no individual object is claimed.\n")

body.append("## Why this is called a colour-selected red fraction, not a quiescent fraction (dust/redshift degeneracy)\n")
body.append(
    "A red observed-frame colour is not a unique physical state. An old, passively evolving galaxy, a star-forming galaxy reddened "
    "by dust, a galaxy at a redshift that moves its Balmer/4000-angstrom break or dust features between these bands, and an "
    "obscured AGN can all land redward of the same two-band separator, and can be blueward of it at other redshifts. Two catalogue "
    "colours cannot separate age, dust and redshift, so this entry measures and reports only the fraction of galaxies redward of "
    "a frozen observed-frame colour separator, per apparent-magnitude bin and field. No age, metallicity, star-formation rate or "
    "quenched/quiescent classification is inferred for any galaxy or bin. The 1084 F106-F184 selection is additionally a different "
    "rest-frame window at any given redshift than F062-F158.\n")

body.append("## Step-zero bimodality and the frozen separator\n")
parts = []
for p in ("1049", "1062", "1084"):
    th = TH["colours"][f"{p}|{COLNAME[p]}"]
    if th["bimodal"]:
        parts.append(
            "%s (%s, step-zero n=%d, S/N at least 10 in both bands, 20<=m158<=24): bimodal=True by the frozen valley rule "
            "(valley/peak %.3f at %.2f mag; peaks at %.2f and %.2f mag), separator %.3f mag from the %s; "
            "2-component GMM means %.2f/%.2f mag with weights %.2f/%.2f and equal-responsibility crossing %.3f mag"
            % (LAB[p], COLNAME[p], th["n_stepzero"], th["valley_ratio"], th["valley_mag"],
               th["peak1_mag"], th["peak2_mag"], th["separator"], th["sep_source"],
               th["gmm_mu_lo"], th["gmm_mu_hi"], th["gmm_w_lo"], th["gmm_w_hi"], th["gmm_crossing"]))
    else:
        parts.append(
            "%s (%s, step-zero n=%d, S/N at least 10 in both bands, 20<=m158<=24): bimodal=False by the frozen rule "
            "(no second local peak at least 0.8 mag from and at least 20%% of the main peak at %.2f mag; the distribution is "
            "single-peaked with a red tail), so the separator %.3f mag is the 2-component GMM equal-responsibility crossing "
            "(GMM means %.2f/%.2f mag, weights %.2f/%.2f), not a valley between two populations"
            % (LAB[p], COLNAME[p], th["n_stepzero"], th["peak1_mag"], th["separator"],
               th["gmm_mu_lo"], th["gmm_mu_hi"], th["gmm_w_lo"], th["gmm_w_hi"]))
body.append(
    "Step-zero was run on bright high-S/N aggregates only (histograms attached and plotted), under an algorithm frozen in the "
    "attached rules before any colour was inspected. Separators were then frozen into thresholds.json (Amendment A1) before any "
    "fraction was counted; no separator was adjusted afterwards. "
    + "; ".join(parts)
    + ". Where bimodal=False the separator is a GMM crossing, not a valley between two populations, and the split must be read "
    "as an arbitrary colour cut through a single-peaked distribution, not as two galaxy populations.\n")

body.append("## Red fraction vs magnitude (headline)\n")
parts = []
for p in ("1049", "1062", "1084"):
    parts.append("%s (%s, separator %.3f): headline-reliable range %s; %s"
                 % (LAB[p], COLNAME[p], sep(p), rel_text(p), endpoints_text(p)))
body.append(
    "Per 0.5-mag m158 bin, the fraction of colour-measurable galaxies at or redward of the frozen separator. "
    "A bin is headline-reliable only if N_colour at least 100, the faint-counts catalogue-level galaxy completeness at that bin "
    "is at least 0.30, and the empirical colour-measurable fraction of the galaxy sample is at least 0.30 (frozen rule). "
    + "; ".join(parts)
    + ". Full per-bin counts, binomial errors, Wilson intervals, colour-measurable fractions and reliability flags are in the "
    "attached primary fractions table; unreliable bins are plotted open/grey and excluded from headline statements. "
    "Warning, quantified in the next section: passing the frozen reliable rule does NOT make a faint bin unbiased. In the "
    "F062-F158 fields red templates drop out of the measurable-colour sample far faster than blue ones faintward, so the "
    "faint-end decline of the measured fraction is at least partly, and at the faintest bins dominantly, a colour-dropout "
    "selection effect; those bins are lower bounds on the colour-selected red fraction and no physical decline is inferred. "
    "Fractions in different colour systems (1084 vs the rest) must not be subtracted from each other as if they measured the "
    "same population.\n")

body.append("## Completeness and the colour-dropout bias\n")
parts = []
for p in ("1049", "1062", "1084"):
    t = FR[(FR.prog == p) & np.isclose(FR.mag_c, 24.25)]
    cm = float(t.colour_meas_frac.iloc[0]) if len(t) else np.nan
    cg = float(t.faintcounts_Cgal.iloc[0]) if len(t) else np.nan
    parts.append("%s at m158 24.25: empirical colour-measurable fraction %s, faint-counts catalogue-level galaxy completeness %s; "
                 "colour-injection recovery at true 24.25 is %s (red templates) vs %s (blue), and at 25.75 is %s vs %s"
                 % (LAB[p], fmt(cm), fmt(cg), fmt(injat(p, "red", 24.25)), fmt(injat(p, "blue", 24.25)),
                    fmt(injat(p, "red", 25.75)), fmt(injat(p, "blue", 25.75))))
body.append(
    "Completeness is stated, not assumed, three ways (figure and attached tables): the empirical fraction of the galaxy sample "
    "with both colour bands at S/N at least 5 in each bin; the faint-counts catalogue-level galaxy completeness reused read-only "
    "(pixel detection/deblending not modelled there); and a catalogue-level colour injection here (bright red/blue templates "
    "split by the frozen separator, dimmed preserving their colours, errors resampled from real sources of similar magnitude; "
    "no pixel re-detection). "
    + "; ".join(parts)
    + ". The injection is the key bias diagnostic: a red galaxy fades out of the BLUE band of the colour pair first, so at faint "
    "magnitudes red objects are preferentially lost from the colour-measurable denominator and the measured red fraction is "
    "biased low (toward blue) wherever red-template recovery falls below blue-template recovery. Bins where that gap is large "
    "must be read as lower bounds on the colour-selected red fraction, and the reliable-range rule above (which includes the "
    "empirical colour-measurable fraction) is the guard used here. A looser S/N-at-least-3 sensitivity table is attached; it "
    "moves the dropout faintward but admits noisier colours and is not headline.\n")

body.append("## Controls: colour shuffle, half-field splits, secondary colours\n")
body.append(
    "Colour shuffle (500 realisations per field, colours permuted across all magnitudes within the field, seed 20261212): "
    + slope_text()
    + ". The shuffled fraction-vs-magnitude curve is flat at the field-mean fraction by construction (dashed in the figure, "
    "per-bin table attached), so a real slope outside the shuffled slope distribution shows the magnitude trend lives in the "
    "colour-magnitude association itself, not in binning or separator placement. Half-field splits (RA-median and Dec-median "
    "halves, grouped bins): " + split_text()
    + ". Half-to-half differences at this level are the expected size for binomial noise plus large-scale structure between "
    "halves of a single pointing; no half is treated as a separate field measurement. Secondary colours (each with its own "
    "step-zero separator; attached table): " + sec_text()
    + ". Secondary colours use different baselines with different redshift/dust sensitivity, so only the sense of any trend is "
    "compared, never numerical equality of fractions between colour systems.\n")

body.append("## Colour-magnitude view\n")
body.append(
    "The colour-vs-m158 scatter (subsample, attached figure) shows the same information as step-zero plus fractions: where the "
    "red cloud separates from the blue cloud, where the separator line cuts it, and where the colour-measurable sample thins out "
    "faintward (the dropout described above). The scatter is a subsample for legibility; all numbers come from the full tables.\n")

body.append("## What was not checked\n")
body.append(
    "- No physical quiescent/passive classification: no redshifts, spectra, ages, metallicities or dust corrections are measured; "
    "as stated above, two observed-frame colours cannot separate age, dust and redshift.\n"
    "- Pixel-level injections and re-detection: not done. Both completeness estimates used are catalogue-level; true end-to-end "
    "completeness (detection, deblending, the is_extended classifier) is likely lower at the faint end.\n"
    "- Within-field depth non-uniformity (especially 1084, whose F158 footprint mixes deep and shallower visits, and whose colour "
    "bands cover only part of the F158 footprint): fractions are averages over the colour-measurable intersection footprint, "
    "stated per bin via N_col/N_gal; no spatially uniform-depth correction is applied.\n"
    "- Cosmic variance between single pointings is not modelled; field-to-field fraction differences are not interpreted physically.\n"
    "- Known-object and external-catalogue cross-checks: not applicable (no individual candidates; a population fraction), "
    "recorded here as not checked with that reason.\n"
    "- Latent (persistence) images: no single-date or single-visit source is claimed, so the latent-image test required for "
    "single-date claims is not applicable to any individual object here.\n"
    "- The pooled input catalogues are reused read-only from the faint-counts bundle (their build/dedup is not repeated here); "
    "any error in that pooled catalogue propagates unchanged and is not re-validated here.\n")

body.append("## Reproduce\n")
body.append(
    "run_all.sh in the attached code bundle lists, in order: step-zero bimodality/separator search on bright aggregates only, "
    "the separator freeze (thresholds.json + dated Amendment A1), fractions vs magnitude with the colour-shuffle and half-field "
    "controls, the catalogue-level colour-recovery injection, plotting, and this entry generator. The pooled galaxy catalogues "
    "are rebuilt by the faint-counts bundle scripts named in the rules and are not bundled. The frozen dated rules (including "
    "the novelty-gate record and the separator-freedom rule that no fraction was counted before the separator was frozen) are "
    "in the attached tables bundle.\n")

claim = (
    "Colour-selected red fractions vs apparent magnitude are measured for catalogue galaxies in programs 1049 (COSMOS), 1062 "
    "(EDFS) and 1084 (PFAC), using F062-F158 in 1049/1062 and F106-F184 in 1084. Step-zero histograms of bright high-S/N "
    "galaxies (20-24 mag) were searched for bimodality under a frozen valley algorithm; separators (1049/1062/1084: %s / %s / %s mag) "
    "were frozen before any fraction was counted. Headline-reliable ranges (N_colour>=100, galaxy completeness>=0.30, "
    "colour-measurable fraction>=0.30) are %s (1049), %s (1062), %s (1084); fractions in the brightest and faintest reliable "
    "bins are in the entry body with binomial errors. Completeness is stated empirically per bin, from the faint-counts "
    "catalogue-level injections, and from a red/blue-template colour-recovery injection; red galaxies drop out of the blue band "
    "first, so faint-bin red fractions are lower bounds. Controls: 500x colour shuffle vs magnitude, RA/Dec half-field splits, "
    "secondary colours. This is an observed-frame colour-selected fraction only: dust, redshift and age are degenerate in two "
    "colours, so no quiescent/age/metallicity claim is made. No individual object is claimed."
    % (fmt(sep("1049"), 3), fmt(sep("1062"), 3), fmt(sep("1084"), 3),
       rel_text("1049"), rel_text("1062"), rel_text("1084")))

front = []
front.append("---")
front.append(f"id: {ID}")
front.append('name: "Roman commissioning deep fields: galaxy colour bimodality and colour-selected red fraction vs magnitude (1049/1062/1084)"')
front.append('short_description: "Red fraction vs magnitude in COSMOS/EDFS/PFAC; step-zero bimodality, frozen separators, completeness stated"')
front.append('claim: "%s"' % claim.replace('"', "'"))
front.append("claim_type: measurement")
front.append("status: candidate")
front.append("kind: galaxy-colour-red-fraction-measurement")
front.append("moving: false")
front.append('discoverer: "@pmcao, Anna Cao, Alex Cao"')
front.append('discovered_date: "2026-12-12"')
front.append("viewer: data-plot")
front.append("images:")
front.append("  cutout: null")
front.append("  cutout_label: null")
front.append("  cutouts:")
for nm, lab in [
    ("stepzero_histograms", "Step-zero colour histograms (bright S/N>=10, 20-24 mag) per primary colour: smoothed counts, frozen separator (dashed), GMM crossing (dotted)"),
    ("colour_vs_mag", "Colour vs m158 scatter subsample per field (primary colour, both-band S/N>=5); dashed = frozen separator"),
    ("redfraction_vs_mag", "Colour-selected red fraction vs m158 per field: solid = headline-reliable bins, open = tabulated-only bins, dashed = colour-shuffled median with 16-84% band"),
    ("completeness", "Completeness per field: empirical colour-measurable fraction, faint-counts catalogue-level galaxy completeness, and red/blue colour-injection recovery"),
]:
    front.append(f"  - src: findings/assets/{ID}/{nm}.webp")
    front.append(f'    label: "{lab}"')
front.append("  crosshair: false")
front.append("  fov_arcsec: null")
front.append("  survey: auto")
front.append("  blink_surveys: []")
front.append("  scale_label: null")
front.append("  figure: null")
front.append("  figure_caption: null")
front.append("coords:")
front.append("  ra_deg: null")
front.append("  dec_deg: null")
front.append("  epoch_mjd: null")
front.append("identifiers:")
front.append("- Roman WFI program 1049")
front.append("- Roman WFI program 1062")
front.append("- Roman WFI program 1084")
front.append("summary_rows:")
front.append("- label: Primary colours and frozen separators")
front.append('  value: "1049 F062-F158 %.3f; 1062 F062-F158 %.3f; 1084 F106-F184 %.3f mag"' % (sep("1049"), sep("1062"), sep("1084")))
front.append("  dim: step-zero valley (or GMM crossing if not bimodal); frozen before fractions; see thresholds in bundle")
front.append("- label: Headline-reliable m158 range")
front.append('  value: "1049 %s; 1062 %s; 1084 %s"' % (rel_text("1049"), rel_text("1062"), rel_text("1084")))
front.append("  dim: N_colour>=100, faint-counts completeness>=0.30, colour-measurable fraction>=0.30")
front.append("- label: Faintest reliable-bin red fraction")
def _fr(p):
    r = fat(p, rel(p)[1] - 0.5) if rel(p)[2] else None
    return f"{fmt(r.f_red)}+-{fmt(r.f_err,3)}" if r is not None else "none"
front.append('  value: "1049 %s; 1062 %s; 1084 %s (colour-selected)"' % (_fr("1049"), _fr("1062"), _fr("1084")))
front.append("  dim: 1049/1062/1084; 1084 uses a different colour, not directly comparable; errors binomial, per-bin table attached")
front.append("- label: Meaning of 'red'")
front.append('  value: "colour at/redward of separator only"')
front.append("  dim: dust/redshift/age degenerate in two colours; no quiescent classification claimed")
front.append("credit:")
front.append('  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST)."')
front.append('  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"')
front.append('  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"')
front.append("data:")
front.append("  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084")
front.append("  release: First public commissioning release (bucket listing of 2026-12-09)")
front.append("viewer_data:")
front.append("  export_pill: Colour-selected red fraction vs m158 per field; 1084 colour differs; completeness in tables")
front.append("  plot:")
front.append("    mode: line")
front.append("    x_label: m158 bin centre (kron AB)")
front.append("    y_label: Colour-selected red fraction")
front.append("    y_ref: 0.5")
front.append("    series:")
for p in ("1049", "1062", "1084"):
    t = FR[(FR.prog == p) & (FR.reliable == True)].sort_values("mag_c")  # noqa: E712
    front.append(f'    - label: "{LAB[p]} {COLNAME[p]}"')
    front.append(f'      color: "{COLS[p]}"')
    front.append("      points:")
    for r in t.itertuples():
        front.append("      - [%.2f, %.4f, 0.0]" % (r.mag_c, r.f_red))
front.append("reproduce:")
front.append('  command: "See attached code bundle and run_all.sh; step-zero first, separators frozen in thresholds.json before fractions are counted."')
front.append('  data_inputs: "Public Roman bucket L3 sky-cell L4 catalogues via the read-only pooled faint-counts catalogues (rebuild scripts in that bundle); cached read-only in the project tree"')
front.append("---")

open(f"skydex/muse_quench/{ID}/{ID}.md", "w").write("\n".join(front) + "\n\n" + "\n".join(body))
print("wrote entry", ID)
print("claim chars", len(claim))
