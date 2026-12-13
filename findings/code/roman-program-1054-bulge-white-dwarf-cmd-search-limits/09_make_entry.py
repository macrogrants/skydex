import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import numpy as np, pandas as pd
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT=f"{ROOT}/work/muse_wdbulge/results"; SD=f"{ROOT}/skydex/muse_wdbulge"
ID="roman-program-1054-bulge-white-dwarf-cmd-search-limits"
D=f"{SD}/{ID}"; os.makedirs(D,exist_ok=True)
cnt=pd.read_csv(f"{OUT}/counts.csv").set_index(["subfield","tier"])
def g(sub,tier,col):
    v=cnt.loc[(sub,tier),col]
    return int(v) if col!="ratio" and col!="sig" else float(v)
p1a={c:g("P1","A",c) for c in ["clean","real","p07","m07","ratio","sig"]}
p2a={c:g("P2","A",c) for c in ["clean","real","p07","m07","ratio","sig"]}
p2all={c:g("P2ALL","A",c) for c in ["clean","real","p07","m07","ratio","sig"]}
px=pd.read_csv(f"{OUT}/pixel_vetting.csv")
npass=int((px.verdict=="PASS").sum())
short="Frozen CMD boxes in Roman 1054 bulge fields: no white-dwarf excess; reddening and crowding block CMD-only selection"
assert len(short)<=120, len(short)
head=[]
head.append("---")
head.append("id: "+ID)
head.append("name: "+chr(39)+"Roman program 1054 bulge white-dwarf CMD search and its limits"+chr(39))
head.append("short_description: "+chr(39)+short+chr(39))
head.append("claim: "+chr(39)+"A frozen colour-magnitude box search for white dwarfs was applied to the ON-DISK co-pointed multi-filter catalogues of Roman program 1054 (Galactic bulge time-series fields), in two subfields: P1, the 2026-10-12 F106/F129/F158 detector pointings present on disk (7 detector pointings per filter), using the wdseq (PR856) frozen F106-F158 box [-1.5,+0.10] with F129-F158<=+0.30 as second colour; and P2, the co-pointed F062/F184 detector pairs of 2026-10-07 and 2026-10-19/20 (954 pointings on disk; primary sample restricted to the 112 low-reddening pointings with bright-locus median F062-F184<3.60, frozen by dated Amendment A2 after calibration aggregates only), using the theory-colour box F062-F184 in [-2.6,+0.20]. Step-zero audit (dated RULES, 2026-12-13, before any count): 1054 is NOT F146-only (942 exposures in 8 filters), but bulge extinction makes CMD white-dwarf selection degenerate - measured bright loci sit at F106-F158 median +3.19 and F062-F184 median +4.60 (per-pointing 3.14 to 5.42), i.e. 3-5 mag redward of the unreddened white-dwarf locus, and catalogue-level injections show box recovery falling to zero by A_V=4-8 for every temperature. Single-exposure depth also ends near mag 23 (Tier B/C unreachable). NO tier passes the frozen excess rule: P1 Tier A real 105 vs blue/red shifted controls 34/14619 (ratio 0.014); P2 restricted Tier A real 720 vs 829/1088 (ratio 0.75), all-pointings gauge 7036 vs 6358/12904 (ratio 0.73). One Gaia-known foreground white dwarf (266.05515,-29.30801; G=18.67, parallax 5.24 mas, M_G=12.27) is recovered in the P2 box and is reported as known-consistent recovery, not a discovery; zero strict Gaia white-dwarf controls fall in either box. Pixel vetting of 13 brightest/Gaia-supported passers: 3 pass the point-source growth test, 10 fail as blends in this extreme crowding (the Gaia-known source included); latent fractions are negligible throughout. Zero new candidates are claimed: CMD position alone cannot select white dwarfs in the 1054 bulge fields, and no distance or bulge-membership claim is made for any passer."+chr(39))
head.append("claim_type: null-result")
head.append("status: candidate")
head.append("kind: bulge-wd-cmd-search-limits")
head.append("moving: false")
head.append("discoverer: "+chr(39)+"@pmcao, Anna Cao, Alex Cao"+chr(39))
head.append("discovered_date: "+chr(39)+"2026-12-13"+chr(39))
head.append("viewer: data-plot")
head.append("images:")
head.append("  cutout: null")
head.append("  cutout_label: null")
head.append("  cutouts:")
head.append("  - src: findings/assets/"+ID+"/cmd_p1.png")
head.append("    label: "+chr(39)+"Program 1054 P1 CMD (clean point sources, 60k subsample): F106-F158 versus F158 (single exposure). Red outline is the frozen wdseq box in Tier A (F158 18-23); dashed outlines are the -0.7 (blue) and +0.7 (red) shifted controls. The field locus (median +3.19) sits far redward of the box; the red-shifted control contains 139x the real count."+chr(39))
head.append("  - src: findings/assets/"+ID+"/cmd_p2.png")
head.append("    label: "+chr(39)+"Program 1054 P2 CMD (clean point sources on low-reddening pointings, 60k subsample): F062-F184 versus F184. Red outline is the frozen theory box in Tier A; dashed are shifted controls. One Gaia-known foreground white dwarf (266.05515,-29.30801) lies in the box at F062-F184=+0.08 (reddened); it is a known recovery, not a new candidate."+chr(39))
head.append("  crosshair: false")
head.append("  fov_arcsec: null")
head.append("  survey: auto")
head.append("  blink_surveys: []")
head.append("  scale_label: null")
head.append("  figure: null")
head.append("  figure_caption: null")
head.append("coords:")
head.append("  ra_deg: null")
head.append("  dec_deg: null")
head.append("  epoch_mjd: null")
head.append("identifiers:")
head.append("- Roman WFI program 1054")
head.append("summary_rows:")
rows=[
 ("Parent and clean samples searched","P1: 262,209 matched rows (7 detector pointings x 3 filters on disk), 195,461 clean; P2: 954/954 co-pointed F062/F184 detector pairs on disk, 8,318,850 clean pointing-rows all pointings (229,679 unique 0.3-arcsec grid positions in the restricted subset), 384,677 clean rows on 112 low-reddening pointings","On-disk per-exposure catalogues from work/bulge/cat (read-only); clean = S/N>=10 in reference+blue filters (>=8 secondary), is_extended False in reference; NO image-flag cut (flag==0 fraction 0.79 P1 / 0.69 P2, measured)"),
 ("Tier A real vs shifted controls (frozen rule: ratio>=1.5 and >=3 sigma)","P1: real 105, blue07 34, red07 14619 (ratio 0.014, -83.8 sigma); P2 restricted: real 720, blue07 829, red07 1088 (ratio 0.75, -5.8 sigma); P2 all-pointings gauge: real 7036, blue07 6358, red07 12904 (ratio 0.73)","FAIL in every subfield. Shifted boxes are +/-0.7 mag in the primary colour with identical width/tiers/cuts; blue07 is the box moved 0.7 mag blueward, red07 0.7 mag redward. Tiers B/C unreachable (clean 20/4 rows, 0 in Tier C)"),
 ("Bright locus vs white-dwarf locus (extinction degeneracy, measured)","P1 bright (F158 18-22) F106-F158 median +3.187 (q05 +0.615); P2 bright F062-F184 median +4.596, per-pointing medians 3.135-5.422. Theory WD loci: F106-F158 -0.34..-0.69 (6000-15000K); F062-F184 -0.44..-1.71","Field stars are reddened ~3 mag (P1 colour) to ~5 mag (P2 colour); differential reddening alone spans 2.3 mag across P2 pointings. Bulge-distance (8 kpc) white dwarfs would be shifted a further 3-6 mag (P1) / 10-20 mag (P2) and are invisible in F062"),
 ("Gaia DR3 subset (truncated TAP box, canary passed)","P1 passers: 2 matched <2as, 0 support, 0 refute. P2 passers: 31 matched, 1 unique supported (266.05515,-29.30801, known foreground WD, 191 pc), 2 refute rows. Strict WD control (n=52 in truncated box): 0/52 in P1 box, 0/52 in P2 box (9/52 matched into P2 clean catalogue at all)","ONE sequential ESA TAP box in 4 RA slices preceded by a Sirius must-return canary (parallax 374 mas returned). TAP sync capped each slice at 50,000 rows (200,000 total): match counts are lower bounds. PM-propagated 2016.0->2026.8, <2 arcsec"),
 ("Pixel and latent checks (vetting sample: 6 brightest Tier-A per subfield + 1 Gaia-supported)","3/13 PASS point-source growth vs same-exposure stars; 10 FAIL (growth 1.45-4.17 vs star medians 1.14-1.50). Centroid offsets <=2.59 px (0.28 arcsec) all pass; latent fractions <=1.3e-3 all PASS (<0.2% threshold)","Gaia-supported known WD FAILS growth in F184 (1.949 vs 1.265) - blended aperture in this crowding (median nn 0.42 arcsec among P2 passers; only 16% have nn>=1 arcsec). No claim rests on pixels"),
 ("Catalogue-level injection recovery vs reddening","Photometric scatter 0.15 mag: recovery >=0.94 at A_V<=1 (P1, 6000K+) falling to 0.00 by A_V=8; P2 recovery 0 by A_V=4 at all temperatures. With observed IQR scatter (1.6-2.1 mag, locus-dominated): <=0.63 at A_V=0, 0 by A_V>=16 (P2)","Theory Planck colours reddened by 0.21 (P1) / 0.69 (P2) mag per A_V, 20,000 draws per cell. Colour-selection recovery only; pixel completeness not claimed"),
]
for lab,val,dim in rows:
    head.append("- label: "+chr(39)+lab+chr(39))
    head.append("  value: "+chr(39)+val+chr(39))
    head.append("  dim: "+chr(39)+dim+chr(39))
head.append("credit:")
head.append("  observed_by: "+chr(39)+"Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1054; data processed and served by the Roman Science Operations Center at STScI (MAST). Per-exposure catalogues are read-only project products (work/bulge/cat); Gaia DR3 queried read-only with a must-return canary."+chr(39))
head.append("  measured_by: "+chr(39)+"@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"+chr(39))
head.append("  found_by: "+chr(39)+"@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"+chr(39))
head.append("data:")
head.append("  survey: Roman Space Telescope WFI commissioning data, program 1054")
head.append("  release: First public commissioning release (bucket listing of 2026-12-09)")
head.append("viewer_data:")
head.append("  export_pill: No new white-dwarf candidate; CMD-only selection in 1054 is blocked by reddening and crowding (measured controls)")
head.append("  plot:")
head.append("    mode: line")
head.append("    x_label: Subfield Tier A (lower edge of reference-mag tier)")
head.append("    y_label: Real box count / mean colour-shifted control count")
head.append("    y_ref: 1.5")
head.append("    series:")
head.append("    - label: "+chr(34)+"P1 Oct12 F106-F158 ratio"+chr(34)); head.append("      color: "+chr(34)+"#257de0"+chr(34)); head.append("      points:"); head.append("      - [18, 0.014, 0.0]")
head.append("    - label: "+chr(34)+"P2 restricted F062-F184 ratio"+chr(34)); head.append("      color: "+chr(34)+"#e07b39"+chr(34)); head.append("      points:"); head.append("      - [18, 0.751, 0.0]")
head.append("    - label: "+chr(34)+"P2 all-pointings gauge ratio"+chr(34)); head.append("      color: "+chr(34)+"#3aa655"+chr(34)); head.append("      points:"); head.append("      - [18, 0.731, 0.0]")
head.append("reproduce:")
head.append("  command: "+chr(39)+"See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the matched catalogues, calibration, frozen counts, Gaia check, pixel vetting, injections and figures from the read-only on-disk per-exposure catalogues and the public bucket."+chr(39))
head.append("  data_inputs: "+chr(39)+"Read-only compact per-exposure catalogues in work/bulge/cat (F062/F184 complete pairs; F106/F129/F158 seven detector pointings each); exposures_1054.csv; ONE sequential ESA Gaia DR3 TAP box (canary first, TAP truncation at 50,000 rows/slice recorded); Level-2 ranged pixel reads and predecessor Level-4 catalogues from the public bucket (nothing retained except small tables)."+chr(39))
head.append("---")
body=[]
body.append("")
body.append("## Evidence")
body.append("Rules were frozen in a dated file (2026-12-13T02:41Z) BEFORE any CMD-box count, with a step-zero audit as the first content: the 1054 filter/night inventory (942 exposures; F146 270 on the September strip, F062/F184 112 each, F106/F129/F158 84 each on 2026-10-12, F087 42, F213 154), the on-disk catalogue audit (F062/F184 954 complete co-pointed detector pairs; F106/F129/F158 only 7 detector pointings per filter on disk; F146 112 scattered files), and the extinction-degeneracy statement. Novelty was checked first: no 1054 bulge white-dwarf CMD search exists (wdseq PR856 searched 1049/1062/1084 only and is reused here for its frozen F106-F158 box as an a priori value; wdcool/wdvar/wdpuls are deep-field or variability searches; the 1054 searches on record are time-series, RR Lyrae, Cepheid-feasibility, transit and recovery-census work). Amendment A2 (2026-12-13, after calibration aggregates and theory colours only, before any box count) froze the P2 theory box F062-F184 in [-2.6,+0.20] and the low-reddening pointing restriction (bright-locus median <3.60, calibration q10). Calibration measured before counting: P1 bright locus F106-F158 median +3.187 (q05 +0.615, n=124,658 clean Tier-A-range sources); P2 bright locus F062-F184 median +4.596 with per-pointing medians spanning 3.135-5.422 across 954 pointings (differential reddening 2.3 mag in this colour); single-exposure clean depth collapses by mag 23 (P1: 456 sources at 22-23, 20 at 23-24; P2 similar), so Tiers B and C are unreachable/underpowered by the frozen <100-clean rule and are NEVER reported as nulls - Tier C has zero clean sources in both subfields. Clean cuts: matched <0.3 arcsec across filters (median match separation 0.006 arcsec in P1), S/N>=10 in reference+blue (>=8 secondary), is_extended False in the reference filter, no image-flags cut (measured flag==0 fractions 0.79 in P1 Tier A clean, 0.69 in P2). P2 counts are per-pointing matched rows: the restricted primary sample has 384,677 rows collapsing to 229,679 unique 0.3-arcsec grid positions (duplication factor 1.67 from overlapping/repeated pointings); shifted controls share the same duplication, so verdicts are unaffected. P1 covers only the 7 on-disk Oct-12 detector pointings (3 exposures x wfi01/04/05-class detectors per filter): the other 77 Oct-12 exposures per filter were not downloaded (1-worker budget; stated limit). The September F087/F213 strip (P3 in the frozen rules) was not searched: its F146 catalogues are sparse on disk and its extinction-per-baseline is second-worst; recorded as not searched, not as a null.")
body.append("")
body.append("## Measured")
body.append("- **Box counts vs frozen controls (pass requires real/mean(+/-0.7 mag shifted) >=1.5 AND >=3 sigma Poisson excess).** P1 Tier A (F158 18-23, clean 125,114): real 105, blue-shifted control 34, red-shifted control 14,619, ratio 0.014, excess -83.8 sigma - FAIL decisively. The red-shifted box [-0.8,+0.8] sits on the blue tail of the reddened locus (q05=+0.62) and contains 139x the real count. P1 Tier A passers satisfying the F129-F158 second colour: 51 of 105. P2 restricted Tier A (F184 18-23, clean 168,013 rows on 112 pointings): real 720, blue-shifted 829, red-shifted 1,088, ratio 0.75, -5.8 sigma - FAIL. P2 all-pointings gauge Tier A (clean 2,662,696 rows): real 7,036 vs 6,358/12,904, ratio 0.73 - FAIL. Tier B: P1 clean 20 (real 9, ratio 0.78, unreachable by the frozen rule), P2 restricted clean 2 - neither is a usable tier. Tier C: 0 clean in both subfields (unreachable, not a null). Extended-source gauge (same box among is_extended sources): P1 Tier A 78 in-box of 31,174 extended-clean (comparable to the 105 point-source passers); P2 1,219 of 533,140. The in-tier C1 scramble (20 permutations) is reported as invariant by construction (permuting the single primary colour within a tier cannot change its in-box marginal count; scr_mean equals real exactly, sd 0), as in the single-colour 1049 case of wdseq - it is not evidence either way. Crowding among passers: P1 passer nn_distance median 0.68 arcsec (30% have nn>=1 arcsec); P2 median 0.42 arcsec (16% nn>=1).")
body.append("- **Gaia DR3 subset.** One sequential ESA TAP box in four RA slices (264.8-269.1, dec -31.0..-27.3, G<21, parallax>1 mas), preceded by a must-return Sirius canary (Sirius returned at parallax 374 mas). TAP sync truncated each slice at 50,000 rows (200,000 total returned), so all Gaia match counts are LOWER BOUNDS on the full-box counts and the strict control subset is itself drawn from the truncated return. PM-propagated to 2026.8, matched <2 arcsec. P1 Tier-A/B passers (114): 2 Gaia matches, 0 support, 0 refute. P2 restricted passers (722 rows): 31 matches, 2 support rows collapsing to ONE unique Gaia source - RA 266.05515, Dec -29.30801, G=18.67, BP-RP=0.02, M_G=12.27, parallax 5.24+-mas (S/N>3 support definition), i.e. a known foreground white dwarf at ~190 pc, appearing twice because two pointings cover it - and 2 refutation rows (main-sequence-locus parallaxes). Strict white-dwarf control (parallax>3 mas, S/N>5, G<21, BP-RP<1.0, M_G>9.5; n=52 found in the truncated box footprint): 0/52 fall in the P1 box (and 0/52 even match into the small P1 clean catalogue, which covers only 7 detector pointings), 0/52 fall in the P2 box, although 9/52 match into the P2 clean catalogue on the main locus. The one P2-supported source does not meet the stricter S/N>5 strict definition, hence strict recovery 0/52 alongside support 1 unique at S/N>3. SIMBAD was not queried for this sample (recorded as not checked). Skydex 2-arcsec cones on the 13-source pixel sample (index commit c6143cc7cb52e2427473d1e06c3a824a33f33a80, 2026-12-13): exactly 1 match, the Gaia-supported source (266.05515,-29.30801) at 0.15 arcsec in the white-dwarf infrared-excess search table (objects_not_searched.csv), i.e. an already-catalogued object in this field, consistent with known recovery; the other 12 demo passers have no Skydex match within 2 arcsec. No claim rests on this check.")
body.append("- **Pixels and latents (vetting sample only: 6 brightest Tier-A passers per subfield + the 1 unique Gaia-supported source; 13 total).** Level-2 ranged reads in the reference filter; aperture growth aper(r6)/aper(r2) vs >=5 bright isolated stars (nn>=2 arcsec, mag 19-22.5) in the same exposure. 3/13 PASS (growth ratio to stars 0.85-1.20, centroid <0.3 arcsec, latent <20%): P1 266.91008,-28.98963 (growth 1.302 vs stars 1.279) and P2 266.78459,-28.53619 (1.453 vs 1.223) and 266.86294,-27.69512 (1.242 vs 1.293). 10/13 FAIL growth (target growth 1.45-4.17 vs star medians 1.14-1.50): blends in this crowding, including the Gaia-known foreground white dwarf at 266.05515,-29.30801 (growth 1.949 vs stars 1.265 in F184 - a crowded aperture, not evidence against its Gaia classification). Centroid offsets <=2.59 px (0.28 arcsec) pass for all 13. Latent-predecessor test (same detector/pixel, 2 preceding exposures any filter, 1.2e-4 scaling): estimated latent fractions <=1.3e-3 for all 13 - PASS/negligible everywhere; no passer is a latent image. Pixels confirm the vetting sample is mostly blends; they do not make any passer a white dwarf.")
body.append("- **Injections (catalogue-colour level).** Synthetic sources at Planck white-dwarf colours (5000-15000K) reddened by 0.21 (P1) / 0.69 (P2) mag per A_V, 20,000 draws per cell. At photometric scatter 0.15 mag, P1 box recovery is >=0.94 for A_V<=1 at 6000K+ but 0.24-0.56 at A_V=2, <=0.35 at A_V=4, and 0.00 at A_V>=8 for every temperature; P2 recovery is 1.00 at A_V=0 (6000K+, 0.86 at 5000K), 0.37-1.00 at A_V=1, and 0.00 by A_V=4 at every temperature. At the observed locus-dominated IQR scatter (sigma 2.13 P1 / 1.57 P2 mag) recovery is <=0.63 even at A_V=0. Bulge lines of sight (A_V roughly 15-30, differential spread 2.3 mag in F062-F184 across pointings) sit in the zero-recovery regime for both subfields. This measures colour-selection recovery only; pixel-level completeness in this crowding is worse and is not claimed.")
body.append("")
body.append("## Inferred")
body.append("The measured counts, Gaia adjudication, extended gauge and injections agree: in the 1054 bulge fields the CMD white-dwarf locus is displaced by reddening (3-5 mag in these colours, varying 2.3 mag tile-to-tile in P2) far from where any frozen box can sit, the remaining blue tail is dominated by the reddened stellar locus and blends (red-shifted control 139x real in P1; extended sources comparable to point-source passers), and single-exposure depth ends at mag ~23 so no faint tier exists to rescue the search. Quantitatively: (i) CMD position in F106-F158 or F062-F184 alone yields NO claimable white-dwarf candidate in 1054 at any searched magnitude - every tier fails the frozen excess rule by large margins (ratios 0.014 / 0.75 / 0.73 against a required >=1.5); (ii) bulge-distance white dwarfs are not merely contaminated but ABSENT from these colours (injection recovery exactly zero at bulge reddenings; F062 fluxes extinguished by >10 mag), so this null must not be quoted as a bulge white-dwarf census limit - it is a feasibility no-go for CMD-only selection in 1054; (iii) foreground white dwarfs are in principle recoverable at A_V<=1 in P1 colours (recovery >=0.94 at photometric scatter), and the one Gaia-known case (190 pc) is indeed recovered in P2 - but at 0.14% of P2 Tier-A passers (1 unique source of 722 rows) with a blended Roman pixel aperture, that is recovery of a known object, not a discovery channel. A future 1054 white-dwarf search would need per-source reddening correction (e.g. from the measured per-pointing locus map frozen here) plus an independent discriminator (proper motion/parallax) for every passer; uncorrected CMD boxes, as used successfully as a RECOVERY device for Gaia-identified white dwarfs in the low-extinction deep fields of PR856, are unusable toward the bulge.")
body.append("")
body.append("## Confidence")
body.append("High confidence in the no-go for CMD-only selection: it rests on the measured bright loci (three independent colour baselines would all be displaced; two measured here), the frozen shifted controls in both subfields, the extended gauge, the Gaia adjudication (such as the truncated box allows), the pixel blend failure rate (10/13), and the analytic injection grid - six agreeing indicators. Confidence in the Gaia match/support counts is moderate-to-low as ABSOLUTE counts because of the TAP 50,000-row slice truncation (lower bounds only) and Gaia incompleteness in crowded bulge fields; the qualitative conclusion (known white dwarfs are ~0.1-0.3% of box passers, strict controls 0 in-box) does not depend on the truncation. Confidence in P1 coverage is limited to the 7 on-disk detector pointings; the remaining Oct-12 pointings share the same footprint reddening regime (per-pointing locus map measured on P2 pointings over the same mosaic) but were not counted.")
body.append("")
body.append("## Left out")
body.append("- Bulge-distance white dwarfs: not searched and not constrainable by these colours (recovery zero at bulge A_V); F062 fluxes of an 8-kpc white dwarf would be extinguished beyond detection. Foreground white dwarfs behind A_V>~2 (P2) or >~4 (P1) are likewise outside the boxes by reddening, not by cooling-track position.")
body.append("- Cool/red white dwarfs (Teff<~5000K) even in the foreground: P2 box admits 5000K at A_V=0 (theory colour +0.04) but A_V=0.5 already moves recovery to 0.10; cooler objects sit on the main-sequence locus and are not separable. P1 box similarly loses 5000K sources by A_V~2.")
body.append("- The other 77 Oct-12 exposures per filter (F106/F129/F158 catalogues not on disk) and the September F087/F213 strip subfield (P3, not searched - sparse F146 catalogues, second-worst extinction per baseline): coverage limits of the on-disk audit, recorded here rather than silently skipped. Downloading them would multiply the same pointing-rows, not change the locus displacement.")
body.append("- Tier B (23-25) and Tier C (25-26.5): unreachable in single-exposure catalogues (Tier B clean 20/2 rows, Tier C 0) - counts reported, no null claimed for them.")
body.append("- SIMBAD classification of passers: not checked. Skydex cones: checked for the 13-source pixel sample only (results in tables.txt); full-passer Skydex/Gaia-complete adjudication would require an untruncated Gaia query.")
body.append("- Proper-motion/parallax-selected foreground white dwarfs in these fields (a different selection, cf. PR856 open question): out of scope and not claimed.")
body.append("")
body.append("## Open questions")
body.append("- With per-pointing reddening correction from the measured P2 locus map (medians 3.14-5.42 in F062-F184) applied source-by-source, does a de-reddened F062-F184 box show a foreground white-dwarf excess above its shifted controls in Tier A? The corrected-locus scatter (IQR sigma 1.57 mag uncorrected) suggests the correction must also model within-pointing differential reddening, which these data alone may not support.")
body.append("- Medial: how many of the 105 P1 Tier-A passers (51 with second colour) have Gaia-independent proper motions consistent with foreground? That discriminator, not colour, is what a follow-up would need; it is not frozen or claimed here.")
body.append("- Does the full Oct-12 F106/F129/F158 set (84 exposures/filter), if downloaded, change anything? Only counts scale; the locus displacement and depth limits are footprint properties already measured.")
body.append("")
body.append("## Reproduce")
body.append("The attached code bundle contains the frozen dated rules with Amendment A2, the step-zero audit, theory-colour computation, matched-catalogue builders, calibration, the frozen box counts with shifted/extended controls, the canary-controlled Gaia TAP check (with truncation recorded), pixel vetting with latent predecessors, catalogue-colour injections, and the summary/figure scripts. run_all.sh lists the commands in order. Every number in this entry is in the attached tables bundle.")
txt="\n".join(head+body)+"\n"
open(f"{D}/{ID}.md","w").write(txt)
# tables bundle
parts=[]
for name in ["audit.txt","calib.txt","counts.txt","gaia_summary.txt","injections.txt","summary_extra.txt"]:
    p=f"{OUT}/{name}"
    if os.path.exists(p): parts.append(f"### {name}\n"+open(p).read())
for name in ["theory_colours.csv","pixel_vetting.csv","skydex_pixel.csv"]:
    p=f"{OUT}/{name}"
    if os.path.exists(p): parts.append(f"### {name}\n"+open(p).read())
parts.append("### counts.csv\n"+open(f"{OUT}/counts.csv").read())
parts.append("### injections.csv (head)\n"+"\n".join(open(f"{OUT}/injections.csv").read().splitlines()[:60]))
open(f"{D}/tables.txt","w").write("\n".join(parts))
print("entry written", ID, len(txt), "bytes; short_description", len(short), "chars")
