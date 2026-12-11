"""Write the draft Skydex entry (front matter in the layout of findings/_template.md, body written by hand below).
usage: python -I code/exomoon/32_make_entry.py   (from the project root, after 31_skydex_draft.py)
Output: skydex/exomoon/tess-exomoon-trojan-limits/tess-exomoon-trojan-limits.md"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"   # shared machine: one thread per process
import json
import pandas as pd, yaml

ID = "tess-exomoon-trojan-limits"
O = "skydex/exomoon/" + ID
C = "findings/code/%s/" % ID
plot = json.load(open(O + "/plot_series.json"))
plot["legend_pos"] = "top-right"
M = pd.read_csv(O + "/moon_planets.csv")
above = ["HR 858 b", "HR 858 c", "TOI-1136 d", "TOI-1669 c", "TOI-2267 c", "TOI-2322 c", "TOI-712 c", "WASP-18 b", "pi Men c"]

fm = dict(
    id=ID,
    name="TESS exomoon and Trojan limits for 281 planets",
    batch_count=281,
    short_description="No Trojan companions at L4/L5 of 281 TESS planets and no moons of 42; radius limits from injections",
    claim=("A search of TESS 2-minute light curves finds no transiting Trojan companion at the L4 or L5 point of 281 planets "
           "(median limit 1.0 Earth radius for a body fixed at the point, 1.75 for 10 degrees of libration; stacked limit about "
           "0.6 Earth radius per planet) and no moon of 42 planets with periods of 10 to 232 days (orbital-sampling test; "
           "moons of 2 to 4 Earth radii excluded for 10 of them). Ten Trojan windows and one moon statistic exceed the "
           "fixed thresholds; each is traced to the planet's own displaced transit, a single event, a phase curve, stellar "
           "variability or the planet's controls."),
    claim_type="null-result",
    status="candidate",
    kind="exomoon-and-trojan-null-result",
    moving=False,
    discoverer="@pmcao, Anna Cao, Alex Cao",
    discovered_date="2026-12-11",
    viewer="data-plot",
    images=dict(cutout=None, cutout_label=None, fov_arcsec=36, survey="auto", blink_surveys=[], scale_label=None, figure=None, figure_caption=None),
    coords=dict(ra_deg=None, dec_deg=None, epoch_mjd=None),
    identifiers=sorted(set(above) | set(M.pl_name)),
    summary_rows=[
        dict(label="Trojan search", value="291 planets, 243 stars", dim="3267 sector light curves, about 32,800 planet orbits; own transit recovered for 281"),
        dict(label="L4/L5 windows above 5 sigma", value="10 of 562; no candidate", dim="controls: 3 of 562 offset windows, 4 of 562 inverted, 32 of 5620 wrong-period"),
        dict(label="Trojan radius limit, per planet", value="median 1.0 R_earth", dim="fixed at L4/L5, 270 planets; 1.75 R_earth with 10 deg libration (264); best 0.3"),
        dict(label="Trojan stack", value="no dip: +0.16, +0.25 ppm", dim="control scatter 0.44 ppm; a 0.6 R_earth body at every planet would have been claimed"),
        dict(label="Moon search", value="42 planets, 457 transits", dim="P = 10 to 232 d; 1 of 42 at D >= 25, below its own controls; controls 18 of 967"),
        dict(label="Moon radius limit", value="2.0 to 4.0 R_earth", dim="10 planets (registered rule); no tested radius recovered for 32"),
        dict(label="Timing", value="18 of 37 planets with significant TTV", dim="none attributed to a moon; one formal pass of the phase test needs a moon heavier than the planet"),
    ],
    viewer_data=dict(export_pill="No Trojans at 281 TESS planets, no moons at 42", plot=plot),
    reproduce=dict(
        command="sh %srun_all.sh" % C,
        files=[dict(path=C + p, label=l) for p, l in (
            ("PREREG_2026-12-11.md", "Target cuts, statistics, thresholds and controls, with seven dated amendments"),
            ("LITERATURE.md", "What had been done before, with a note on which statements were read where"),
            ("xlib.py", "Shared helpers: light curves, ephemeris refinement, masks, flattening"),
            ("01_targets.py", "Sector index and catalogue-only predictions"),
            ("02_select.py", "Target selection"),
            ("03_download.py", "Light-curve download from the public STScI bucket"),
            ("04_expected.py", "Hill radius, stable range and expected moon signals"),
            ("10_trojan.py", "Trojan windows, matched filter, controls, injections"),
            ("11_trojan_summary.py", "Trojan tables, stack and limits"),
            ("12_trojan_vet.py", "Follow-up of windows above threshold"),
            ("20_moon.py", "Moon test: detrending, orbital-sampling fit, controls, timing, injections"),
            ("21_moon_summary.py", "Moon tables and limits"),
            ("30_figures.py", "Figures"),
            ("31_skydex_draft.py", "Tables and plot series for this entry"),
            ("32_make_entry.py", "This entry"),
            ("run_all.sh", "Commands in order"),
            ("trojan_planets.csv", "Per planet: data, own-transit recovery, L4/L5 and control statistics, noise, limits"),
            ("trojan_summary.json", "Counts, distributions, stack values and stack limits"),
            ("trojan_vet.json", "Follow-up numbers for the ten windows above threshold"),
            ("trojan_injection_recovery_by_radius.csv", "Fraction of planets recovering an injected Trojan, by radius"),
            ("moon_planets.csv", "Per planet: fit, statistic, controls, subsets, timing, limits"),
            ("moon_controls.csv", "Every shifted-phase control"),
            ("moon_injections.csv", "Moon injection and recovery by radius and orbit"),
            ("moon_timing.csv", "Mid-time and duration of every fitted transit"),
            ("moon_expected_signals.csv", "Hill radius, stable range and predicted signals for the 42 moon targets"),
            ("moon_summary.json", "Counts and pooled recovery fractions"),
        )],
        repo=None,
        data_inputs=("TESS SPOC 2-minute PDCSAP light curves, sectors 1 to 109, from the public STScI bucket (stpubdata: tess/public/tid), "
                     "listed through the MAST bulk-download scripts; NASA Exoplanet Archive pscomppars via TAP and the ExoFOP-TESS TOI "
                     "table, both retrieved 2026-12-11")),
    credit=dict(
        observed_by=("NASA TESS mission (PI G. Ricker, MIT); 2-minute light curves from the Science Processing Operations Center "
                     "(SPOC, NASA Ames); archived at the Mikulski Archive for Space Telescopes (MAST) at STScI; planet parameters "
                     "from the NASA Exoplanet Archive (Caltech/IPAC) and ephemerides from ExoFOP-TESS (Caltech/IPAC)"),
        measured_by="@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products",
        found_by="@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)"),
    data=dict(survey="TESS, 2-minute cadence, sectors 1 to 109",
              release="SPOC light curves as served by MAST on 2026-12-11",
              usage_rules="Public NASA mission data, no proprietary period; cite TESS, SPOC, MAST, the NASA Exoplanet Archive and ExoFOP"),
    known_check=dict(
        date="2026-12-11",
        sources=["arXiv listing API: exomoon and TESS; exotrojan, co-orbital or trojan and TESS; orbital sampling effect; newest 60 exomoon titles",
                 "Abstract pages of the Kepler moon and Trojan searches named in LITERATURE.md, and of Zhang et al. 2026 (A&A 709, A35) and the TROY papers",
                 "arXiv listings for TOI-396 (HR 858), TOI-1232 and TOI-1669",
                 "Skydex index (commit 5617940, 431 findings): keyword search for moons, Trojans, co-orbitals and each system named here"],
        result=("No photometric search of TESS light curves for transits at L4/L5 over a sample, and no orbital-sampling moon search of "
                "TESS planets, was found; TESS Trojan work so far uses transit timing (Zhang et al. 2026, 260 hot Jupiters) and radial "
                "velocities (TROY). Skydex has no exomoon or exoplanet co-orbital entry. Not checked: the target lists of the "
                "published Trojan searches (whether any of the nine systems above threshold is in them); ADS full text (needs a "
                "token); the A&A full text (HTTP 403).")),
    reported_to="not yet",
)

body = open("code/exomoon/entry_body.md").read()
open("%s/%s.md" % (O, ID), "w").write("---\n" + yaml.safe_dump(fm, sort_keys=False, allow_unicode=True, width=120) + "---\n\n" + body)
import shutil
shutil.copy("code/exomoon/32_make_entry.py", O + "/code/32_make_entry.py"); shutil.copy("code/exomoon/entry_body.md", O + "/code/entry_body.md")
print("written", "%s/%s.md" % (O, ID), os.path.getsize("%s/%s.md" % (O, ID)))
