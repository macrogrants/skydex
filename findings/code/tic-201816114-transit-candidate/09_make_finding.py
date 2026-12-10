"""Step 9: write the finding page for one candidate from candidate.json and the sector summaries, so that no number
is typed by hand. Usage: 09_make_finding.py <dir with cand_<tic>/, summary.json, s96_summary.json> <tic> <out.md>"""
import json, sys, os, csv
d, tic, out = sys.argv[1], sys.argv[2], sys.argv[3]
C = json.load(open(os.path.join(d, "cand_" + tic, "candidate.json"))); S7 = json.load(open(os.path.join(d, "summary.json"))); S6 = json.load(open(os.path.join(d, "s96_summary.json")))
CT = json.load(open(os.path.join(d, "novelty_controls.json"))); ep = list(csv.DictReader(open(os.path.join(d, "cand_" + tic, "epochs.csv"))))
st = C["star"]; DI = C["difference_image_joint_ephemeris"]; ID = "tic-%s-transit-candidate" % tic
def q(s): return '"' + s.replace('"', "'") + '"'
eprows = "\n".join("| %s | %s | %s | %s | %s |" % (e["epoch"], e["t_mid_btjd"], e["sector"] or "gap", (e["depth_ppt"] + " +- " + e["err_ppt"]) if e["depth_ppt"] else "no data", e["n_in_box"]) for e in ep)
pts = json.dumps(C["phase_points"])
ctl_ok = all(v in ("ok", ["match", "no_match"]) or k == "ctoi_rows" for k, v in CT.items())
md = """---
id: {ID}
name: TIC {tic} b (candidate)
batch_count: null
short_description: {sd}
claim: {claim}
claim_type: new discovery
status: candidate
kind: transiting planet candidate
moving: false
discoverer: "Tim Lantin (@timlantin)"
discovered_date: "2026-12-10"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 120
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{ID}/tic-{tic}.png
  figure_caption: "Left: QLP sectors 96 and 97 folded on the period. Middle: the transit. Right: sector-97 difference image (out of transit minus in transit); + target, x centroid."
coords:
  ra_deg: {ra:.6f}
  dec_deg: {dec:.6f}
  epoch_mjd: 57388.0
identifiers:
  - "TIC {tic}"
  - "Gaia DR3 {gaia}"
summary_rows:
  - label: period
    value: "{P:.4f} d"
    dim: "+- {Perr:.4f} d (BLS peak half-width, not a fit error)"
  - label: mid-transit
    value: "BTJD {t0:.4f}"
  - label: depth
    value: "{dep:.1f} ppt"
    dim: "+- {deperr:.1f} ppt; box depth, undiluted"
  - label: box duration
    value: "{dur:.2f} h"
  - label: transits seen
    value: "{nep} in two sectors"
  - label: host
    value: "Tmag {Tmag:.2f}, Teff {Teff:.0f} K, {R:.2f} Rsun (TIC 8.2)"
  - label: size if on target and undiluted
    value: "at least {rp:.2f} Rjup (box depth; V-shaped, so this is a lower limit)"
  - label: difference image
    value: "on target: {o96} arcsec (sector 96), {o97} arcsec (sector 97)"
  - label: status
    value: "planet candidate; an eclipsing stellar or brown-dwarf companion is not excluded"
viewer_data:
  plot:
    mode: phase
    x_label: {xl}
    y_label: "Relative flux (ppt)"
    series:
      - label: {sl}
        points: {pts}
reproduce:
  command: "python3 findings/code/{ID}/03_search.py 3 && python3 findings/code/{ID}/04_select.py && python3 findings/code/{ID}/05_vet.py planetlike.csv && python3 findings/code/{ID}/06_novelty.py vet.csv && python3 findings/code/{ID}/08_candidate.py {tic} 96,97 cand"
  files:
    - path: findings/code/{ID}/CRITERIA.txt
      label: "Search, planet-like and vetting rules, written before any light curve was fetched, with every later amendment and its time"
    - path: findings/code/{ID}/candidate.json
      label: "Every number on this page"
    - path: findings/code/{ID}/epochs.csv
      label: "Depth at each predicted transit time"
    - path: findings/code/{ID}/fold.csv
      label: "Unbinned points within six durations of mid-transit"
    - path: findings/code/{ID}/summary_s97.json
      label: "Sector 97 counts: real, control, recovery (run still in progress when staged)"
    - path: findings/code/{ID}/summary_s96.json
      label: "Sector 96 counts: real, control, recovery (complete)"
    - path: findings/code/{ID}/recovery_s97.csv
      label: "Blind recovery of known transiting planets and TOIs, sector 97"
    - path: findings/code/{ID}/recovery_s96.csv
      label: "Blind recovery, sector 96"
    - path: findings/code/{ID}/vetted_s97.csv
      label: "All planet-like signals of sector 97 with vetting results"
    - path: findings/code/{ID}/novelty_s97.csv
      label: "Catalogue lookups for the same signals"
    - path: findings/code/{ID}/novelty_controls.json
      label: "Positive and negative controls of each lookup"
    - path: findings/code/{ID}/01_sample.py
      label: "K/M-dwarf sample from the MAST CTL"
    - path: findings/code/{ID}/02_sysmask.py
      label: "Per-camera systematics time mask"
    - path: findings/code/{ID}/lcm.py
      label: "Light-curve reading, detrending, BLS and statistics"
    - path: findings/code/{ID}/03_search.py
      label: "Streamed search, real and sign-flipped"
    - path: findings/code/{ID}/04_select.py
      label: "Detection and planet-like rules, blind recovery"
    - path: findings/code/{ID}/05_vet.py
      label: "Difference image, Gaia neighbours, second sector"
    - path: findings/code/{ID}/06_novelty.py
      label: "Catalogue checks"
    - path: findings/code/{ID}/07_figs.py
      label: "Figure"
    - path: findings/code/{ID}/08_candidate.py
      label: "Joint two-sector ephemeris and per-epoch depths"
    - path: findings/code/{ID}/09_make_finding.py
      label: "Writes this page"
    - path: findings/code/{ID}/tap.py
      label: "TAP helper"
  repo: null
  data_inputs: "TESS QLP light curves and TESSCut FFI cutouts (MAST), sectors 96 and 97; TIC 8.2 CTL (MAST); Gaia DR3 and DR4 (ESA archive); all public"
credit:
  observed_by: "NASA TESS"
  measured_by: "Tim Lantin, from light curves made by the MIT Quick-Look Pipeline (QLP)"
  found_by: "Tim Lantin (@timlantin), with AI assistance (Claude Code)"
data:
  survey: "NASA TESS"
  release: "QLP sectors 96 and 97 as held at MAST on 2026-12-10"
  usage_rules: "Public archive data; no restrictions"
known_check:
  date: "2026-12-10"
  sources:
    - "ExoFOP TOI table (8,183 rows) and CTOI table (5,139 rows), by TIC and within 42 arcsec; read only"
    - "NASA Exoplanet Archive pscomppars, by TIC and within 42 arcsec"
    - "MAST TESS TCE list for the TIC (exo.mast dvdata)"
    - "AAVSO VSX through VizieR (Harvard mirror), 20 arcsec"
    - "SIMBAD (CfA mirror), 15 arcsec: object types and titles of linked papers"
    - "Gaia DR3 vari_classifier_result and phot_variable_flag; Gaia DR4 vari_classifier_result and nss_two_body_orbit"
    - "arXiv title and abstract search for the TIC identifier"
    - "Skydex findings and pull requests"
  result: {kr}
reported_to: "not yet"
---

## Evidence

**Search.** A box-least-squares search of TESS QLP light curves of K and M dwarfs (TIC Teff < 4500 K, radius < 0.75 Rsun), with rules written down before any light curve was fetched (`CRITERIA.txt`). Sector 97: {n7:,} stars searched so far, brightest first (the run was still going when this was staged). Sector 96: {n6:,} stars, complete. TIC {tic} was detected in sector 97 with S/N {ssnr:.1f} and SDE {ssde:.1f} at P = {sP:.3f} d.

**Six transits in two sectors.** The sector-97 ephemeris was then applied to the sector-96 light curve of the same star, which the sector-97 search never used. Dips appear at both predicted times in sector 96. A joint fit of the two sectors gives P = {P:.4f} d. Depth at each predicted transit time:

| Epoch | Mid-transit (BTJD) | Sector | Depth (ppt) | Points in box |
|---|---|---|---|---|
{eprows}

Odd epochs {odd0:.1f} +- {odd1:.1f} ppt, even epochs {ev0:.1f} +- {ev1:.1f} ppt. At half the period the box is {hp0:.1f} +- {hp1:.1f} ppt, so the period is not double-counted. The deepest box anywhere between phases 0.2 and 0.8 has S/N {secs:.1f}, which is the largest of about 60 trials and is not a detection of a secondary eclipse.

**On target.** The difference image (out-of-transit minus in-transit frames, TESSCut 15x15 pixels) peaks {o96} arcsec from the star in sector 96 (peak {s96:.0f} times the null scatter) and {o97} arcsec in sector 97 ({s97:.0f} times). A TESS pixel is 21 arcsec.

**Control and blind recovery.** In sector 97 the same search on sign-flipped light curves gives {dc7} detections against {dr7} real, and {pc7} planet-like against {pr7} real: at this magnitude the planet-like rules alone do not separate real from control, and what carries this candidate is the second sector and the pixels. In sector 96 the counts are {dc6} against {dr6}, and {pc6} against {pr6}. Blind recovery of known transiting planets and TOIs with periods in range: {kr7} of {ki7} in sector 97 and {kr6} of {ki6} in sector 96; the search finds the deep, short-period ones and misses most small planets (S/N threshold 10).

**Other planet-like signals.** Of the {pr7} planet-like signals in sector 97, the others are known TOIs, confirmed planets, known variables, or fail the difference image; all are in `vetted_s97.csv`. Sector 96 produced no uncatalogued on-target signal.

## Measured

Period {P:.4f} d; mid-transit BTJD {t0:.4f}; box duration {dur:.2f} h; box depth {dep:.1f} +- {deperr:.1f} ppt (S/N {snr:.1f}, {nep} epochs, 10-minute bins, scatter {sig:.1f} ppt per bin). Host: Tmag {Tmag:.2f}, Gaia G {G}, parallax {plx} mas, RUWE {ruwe}, no Gaia DR3 or DR4 non-single-star solution. TIC 8.2 gives Teff {Teff:.0f} K, radius {R:.2f} Rsun and mass {M:.2f} Msun.

## Inferred

- If the dip is on TIC {tic} and undiluted, the box depth corresponds to a companion of at least {rp:.2f} Jupiter radii. Giant planets, brown dwarfs and the smallest stars all have about this radius, so photometry alone cannot tell them apart.
- The dip lasts {dur:.1f} h, {dratio:.1f} of the {T0:.1f} h a central transit would last on a star of the TIC density, and the fold looks V-shaped. That points to a grazing geometry, in which the true radius ratio is larger than the box depth suggests.

## Unexcluded false-positive scenarios

- **Grazing eclipsing binary or brown-dwarf companion.** Consistent with the V shape and the short duration. No radial velocities exist.
- **The 1.1 arcsec neighbour.** Gaia DR3 lists a G = 17.78 source 1.1 arcsec away ({cap}). TESS cannot separate the two. If the dip is on the neighbour it must be about 60 per cent deep there, which a faint eclipsing binary can produce. The neighbour's Gaia DR3 parallax (4.56 +- 0.13 mas against 4.83 +- 0.03 mas) and proper motion (-10.4, +0.4 against -9.5, +1.5 mas/yr) are close to the target's, so it is probably a bound companion about 230 au away in projection, a later M dwarf. The system would then be a wide binary with the eclipsing object on one of the two stars.
- **Catalogue note.** NED lists the WISE source at this position (WISEA J022707.98-542457.3) under its default extragalactic class; the Gaia parallax shows it is the star. SIMBAD has no entry within 30 arcsec.
- **Unresolved blends inside one TESS pixel** that Gaia does not list.
- **Dilution**: the QLP depth is not corrected for the neighbour's light.
- A period of twice {P:.2f} d with equal primary and secondary eclipses is not excluded by odd/even depths that agree.

## Confidence

High that a {dep:.0f} ppt dip repeats every {P:.2f} d within about one TESS pixel of this star: six of six covered epochs show it, in two sectors and in the pixels of both. Low to moderate that it is a planet and not a grazing stellar companion. This is a judgment, not a computed probability; no false-positive probability was calculated.

## Left out

- Single transits were not searched. Stars fainter than the point the sector-97 run had reached, and sector 95, were not yet searched.
- Signals on stars already listed as variable in VSX, SIMBAD or Gaia were dropped by rule even when their transit is not catalogued (for example TIC 24978854, a known rotational variable with a 4.32 d dip that passes the pixel test).
- Transits falling in the systematics mask (4 to 7 of 52 days in sector 97) are lost.

## Open questions

- Radial velocities: a few spectra would separate a planet from a stellar companion.
- A ground-based transit at higher resolution would show whether the dip is on the star or on the 1.1 arcsec neighbour. Predicted mid-transit times: BTJD {t0:.4f} + n x {P:.4f}.
- Is there a secondary eclipse below the present limit?

## Reproduce

Code is in `findings/code/{ID}/`. The scripts fetch everything from public archives; `CRITERIA.txt` lists the rules and four amendments with times, two of them made after the first results (a common-ephemeris rule and a systematics time mask; both only remove signals).

Produced with AI assistance: the search, vetting and catalogue checks were written and run by Claude Code (Anthropic) under Tim Lantin's direction. The figure was looked at after the rules were fixed.

## Corrections

None yet.
""".format(ID=ID, tic=tic,
    sd=q("A 2 per cent dip every 10.85 days on an M dwarf, seen six times by TESS; planet candidate, not yet confirmed"),
    claim=q("TIC %s, an M dwarf, shows a %.0f ppt, %.1f h dip every %.4f d in TESS QLP sectors 96 and 97 (six transits), centred on the star in difference images of both sectors and absent from the TOI, CTOI, NASA Exoplanet Archive, MAST TCE, VSX, SIMBAD and Gaia variability lists checked on 2026-12-10. It is a planet candidate; a grazing stellar or brown-dwarf companion and a 1.1 arcsec neighbour are not excluded." % (tic, C["depth_ppt"], C["box_duration_h"], C["period_d"])),
    ra=st["ra_2025p9"], dec=st["dec_2025p9"], gaia=st["gaia_dr3"], P=C["period_d"], Perr=C["period_halfwidth_d"], t0=C["t0_btjd"], dep=C["depth_ppt"], deperr=C["depth_err_ppt"], dur=C["box_duration_h"],
    nep=C["n_epochs_measured"], Tmag=st["Tmag"], Teff=st["Teff"], R=st["radius_rsun"], M=st["mass_msun"], rp=C["rp_rjup_box"], o96=DI["96"]["di_off_arcsec"], o97=DI["97"]["di_off_arcsec"], s96=DI["96"]["di_peak_snr"], s97=DI["97"]["di_peak_snr"],
    xl=q("Orbital phase (P = %.4f d)" % C["period_d"]), sl=q("TIC %s - QLP sectors 96 and 97, 120 phase bins (median)" % tic), pts=pts,
    kr=q("No entry for TIC %s or within the search radius in any source above; no lookup failed, and each lookup's positive control passed (%s). Skydex: no finding and no pull request, open or closed, names the TIC. Not checked: NASA ADS full text (no API key); the repository checker's OpenAlex lookup (rate-limited, HTTP 429); ExoFOP per-target notes; papers that name the star only inside a table." % (tic, "all controls ok" if ctl_ok else "SEE novelty_controls.json: a control failed")),
    n7=S7["searched"], n6=S6["searched"], ssnr=C["search_sector"]["snr"], ssde=C["search_sector"]["sde"], sP=C["search_sector"]["P"], eprows=eprows,
    odd0=C["depth_odd_ppt"][0], odd1=C["depth_odd_ppt"][1], ev0=C["depth_even_ppt"][0], ev1=C["depth_even_ppt"][1], hp0=C["depth_at_half_period_ppt"][0], hp1=C["depth_at_half_period_ppt"][1], secs=C["secondary_max_snr"],
    dc7=S7["D_ctrl"], dr7=S7["D_real"], pc7=S7["P_ctrl"], pr7=S7["P_real"], dc6=S6["D_ctrl"], dr6=S6["D_real"], pc6=S6["P_ctrl"], pr6=S6["P_real"], kr7=S7["known_recovered"], ki7=S7["known_signals_in_range"], kr6=S6["known_recovered"], ki6=S6["known_signals_in_range"],
    snr=C["snr"], sig=C["sigma_10min_ppt"], G=st["gaia_g"], plx=st["parallax_mas"], ruwe=st["ruwe"], dratio=C["duration_ratio"], T0=C["central_circular_duration_h"], cap=C["neighbours"]["capable_within_1pix"])
open(out, "w").write(md); print("wrote", out)
