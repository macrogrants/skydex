import os, shutil
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import pandas as pd
ID="roman-kepler-field-gaia-dr4-new-match-search-limits"
S=f"skydex/muse_kepgaia4new/{ID}"; os.makedirs(S,exist_ok=True)
new=pd.read_csv("work/muse_kepgaia4new/new_candidates_adjudicated.csv")
pix=pd.read_csv("work/muse_kepgaia4new/pixel_adjudication.csv")
def row(rid):
    r=new[new.rid==rid]
    return r.iloc[0] if len(r) else None
r22741=row(22741); r24598=row(24598); r2606=row(2606)
for src,dst in [("rid22741_f146.png","clean-parallax-rid22741.png"),
                ("rid24598_f146.png","blended-parallax-rid24598.png"),
                ("rid2606_f146.png","clean-top-pm-rid2606.png")]:
    shutil.copy(f"work/muse_kepgaia4new/pixel/{src}", f"{S}/{dst}")
shutil.copy("work/muse_kepgaia4new/tables.txt", f"{S}/tables.txt")
npass=int((pix.final_verdict=="PASS").sum()); nfail=len(pix)-npass
entry=f"""---
id: {ID}
name: 'Kepler-field Roman sources newly matched in Gaia DR4: 91 proper-motion matches, one clean parallax-tier case'
batch_count: 91
short_description: '91 Kepler-tile Roman sources gain Gaia DR4 astrometry with no DR3 match; two parallax cases are blends, one survives'
claim: 'Of 30,750 bright point-like Roman sources (F146 <= 20) in the program 1087 Kepler mega-tile (145.5 square degrees, 988 F146 exposures), 91 have a Gaia DR4 counterpart within 1 arcsec at its proper-motion-propagated position with parallax or proper-motion S/N >= 3 and no Gaia DR3 counterpart within the same radius (3 at F146 <= 19, 88 at 19-20; +-60 arcsec shifted controls give 3-5 per shift). All 91 are faint in Gaia (G 20.9-21.7) with total proper motions 3-29 mas/yr. Three pass the parallax tier (S/N >= 3): two are close-pair blends in the Roman pixel stamps and are not claimed as isolated nearby stars; one (rid 22741, parallax 4.83 +- 1.47 mas, formal distance about 207 pc, PM S/N 6.7) is a clean centred point source. One further object gains a DR4 match on the published pm Kepler confirmed list. No nearby-star or white-dwarf candidate beyond the single marginal parallax-tier object is claimed.'
claim_type: null-result
status: candidate
kind: gaia-dr4-new-match-search
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning program 1087 (Kepler-field mega-tile), public products via STScI (L4 catalogues via the pm-search Kepler cache, L2 F146 stamps); Gaia DR4 read-only via ESA TAP (gaiadr4.gaia_source, reference epoch 2017.5); Gaia DR3 read-only via the pm-search cached DR3 cones; pm Kepler mover lists (Skydex PR 875) used for dedupe'
reproduce:
  command: "sh findings/code/{ID}/run_all.sh"
  files:
    - path: findings/code/{ID}/run_all.sh
      label: "Gated pipeline: Roman bright sample from cached 1087 L4 catalogues (01), DR4 cone queries with must-return canary (02), DR4-vs-DR3 propagated matching with +-60 arcsec controls and pm-list dedupe (03), candidate tables and Skydex cones (04), L2 pixel stamps for the ranked subset (05), summary/tables bundle (06), this draft builder (07)"
    - path: findings/assets/{ID}/tables.txt
      label: "Summary, match statistics real vs shifted, the 91 DR4-new candidates with DR4 astrometry and pixel adjudication, the PM-gain object, pixel log, Skydex cone result, DR4 query key lines"
  data_inputs: "Program 1087 L4 F146 catalogues (988 exposures, pm cache read-only); Gaia DR4 gaiadr4.gaia_source via ESA TAP sequential cone queries (generic client name); cached Gaia DR3 cones (pm cache). Frozen rules dated 2026-12-13 with amendments A0 (epoch conversion) and A1 (failed-cone retry) in RULES.md."
discovered_date: '2026-12-13'
viewer: figure
images:
  cutouts:
    - src: findings/assets/{ID}/clean-parallax-rid22741.png
      caption: 'L2 F146 stamp for rid 22741 (RA 294.290700, Dec +45.974129; F146 19.24, DR4 G 20.97, parallax 4.83 +- 1.47 mas (S/N 3.3, formal distance about 207 pc), total proper motion 6.5 mas/yr, PM S/N 6.7; no DR3 match within 1 arcsec; 3 detections on 3 dates). Clean centred stellar PSF: the sole parallax-tier object that survives pixel verification as an isolated point source. Cross = catalogue position.'
    - src: findings/assets/{ID}/blended-parallax-rid24598.png
      caption: 'L2 F146 stamp for rid 24598 (RA 294.255569, Dec +45.008019), formally the strongest parallax case (23.83 +- 0.22 mas, S/N 110, formal distance 42 pc) but the cross sits on a faint source 1.4 arcsec from a bright star: a blended close pair, not an isolated nearby star. Pixel FAIL; distance not claimed.'
    - src: findings/assets/{ID}/clean-top-pm-rid2606.png
      caption: 'L2 F146 stamp for rid 2606 (RA 286.503657, Dec +40.448360; F146 18.82, DR4 G 21.01, total proper motion 29.4 mas/yr, PM S/N 32.8, parallax insignificant), the highest proper-motion S/N clean case in the pixel subset. Typical of the 88 proper-motion-supported DR4-new matches: a real faint red star newly astrometrically measured in DR4.'
  figure: findings/assets/{ID}/clean-parallax-rid22741.png
  figure_caption: 'The sole clean parallax-tier survivor (rid 22741): a centred point source with a marginal parallax (S/N 3.3) and no DR3 counterpart.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman program 1087 (Kepler-field mega-tile)
- Gaia DR4 gaiadr4.gaia_source and Gaia DR3 (pm cached cones) via ESA TAP / cache
- Skydex PR 875 (pm Kepler-field proper-motion candidates, dedupe), gaia-dr4-2080412755816404224 (single-object DR4 entry in this tile, dedupe)
summary_rows:
- label: headline result
  value: '91 DR4-new PM/parallax-supported matches; 1 clean parallax-tier object survives pixel checks'
  dim: '2 of 3 parallax-tier cases are blended close pairs (pixel FAIL); the survivor has parallax S/N 3.3 at about 207 pc.'
- label: samples
  value: '30,750 bright point-like sources (F146<=20, >=3 detections): T1<=19: 19,599; T2 19-20: 11,151'
  dim: 'DR4 matched within 1 arcsec propagated: 28,698. DR3 at same radii: 28,305. Both: 28,239.'
- label: controls
  value: 'Shifted +-60 arcsec new-match counts 3 / 5 / 5 / 4 vs 91 real'
  dim: 'The DR4-new population is a real excess, not chance alignment (controls counted before pm-list dedupe).'
---
# Kepler-field Roman sources newly matched in Gaia DR4: 91 proper-motion matches, one clean parallax-tier case

## Evidence

Frozen rules were written on 2026-12-13 before any matching (RULES.md in the
staged code), after a novelty gate against the Skydex index and all earlier
Gaia DR4 Roman searches: the deep-field search (PR 1210) covers only
programs 1049/1062/1084, and no earlier agent covers program 1087. The Roman
sample was built from the 988 cached program 1087 L4 F146 catalogues
(F146 <= 20, S/N >= 10, point-like, at least 3 detections): 30,750 sources
over the 145.5 square degree mega-tile (314 pm cones of radius 0.5 degree).
Gaia DR4 was queried as 0.5-degree CIRCLE cones at those 314 centres after a
must-return Sirius-field control (5 rows) and a 2-arcsec round-trip both
passed on gaiadr4.gaia_source; supplementary retry (amendment A1) brought
the total to 314/314 cones and 9,427,974 unique DR4 rows (reference epoch
2017.5 throughout). Gaia DR3 came from the pm cached cones, read-only.
Both catalogues were propagated with their proper motions to the Roman
median epoch (2026.83; amendment A0 corrects the MJD-to-year conversion
used by the deep-field search). The primary tier is 1.0 arcsec on
propagated positions (catalogue positions for two-parameter sources), with
a 1-5 arcsec extended tier reported separately. A "new" candidate requires
a DR4 primary-tier match with parallax S/N >= 3 or proper-motion S/N >= 3,
no DR3 primary-tier match, and no match within 2 arcsec to the pm Kepler
lists, the in-tile single-object DR4 Skydex entry, or the PR 1210 list.

## Measured

DR4 matched 28,698 of 30,750 sample sources within 1 arcsec propagated;
DR3 at the same radii matched 28,305 (both: 28,239). The frozen new-match
definition gives 91 objects (T1: 3, T2: 88), against 3-5 per +-60 arcsec
shifted control: a genuine excess of faint Gaia sources newly given DR4
astrometry. All 91 have DR4 G between 20.9 and 21.7 and total proper
motions of 3-29 mas/yr; 88 are proper-motion supported only. A further 366
DR4 matches have no DR3 counterpart but S/N < 3 in both parallax and proper
motion. Materially improved astrometry (matched in both releases, S/N
crossing 3 only in DR4) applies to 1,746 sources. One object that is DR4-new
under the same definition falls on the pm Kepler confirmed list (rid 28735,
PM S/N 24.3): a DR4-no-DR3 source gaining a Roman proper-motion match,
reported in the tables and not claimed as new. Skydex cones (10 arcsec) on
all 91 new candidates return no matches.

Three of the 91 pass the parallax tier (parallax S/N >= 3). rid 24598
(formal parallax 23.83 +- 0.22 mas, S/N 110) and rid 12543 (6.00 +- 0.37 mas,
S/N 16) have a sample neighbour within 1.4 arcsec, and their L2 F146 stamps
show the cross on a faint component of a close pair next to a bright star:
blended, pixel FAIL, no distance claimed. rid 22741 (parallax
4.83 +- 1.47 mas, S/N 3.3; formal distance about 207 pc, Lutz-Kelker caveat;
PM S/N 6.7) is a clean centred point source in its stamp and is the sole
parallax-tier survivor; at S/N 3.3 and 207 pc it is a marginal
distance-supported candidate, not a nearby-star claim.

Pixel verification covered a frozen ranked subset of 24 of the 91 (all
parallax-tier objects plus the highest proper-motion S/N objects), using
L2 F146 stamps of each object's best detection exposure (stamps rendered
from in-memory images; no cal files retained). Automated centroiding
passes 23 of 24 (one offset double, rid 11074, fails at 10 pixels);
visual inspection additionally fails the two blended parallax cases above
and rid 21751 (ambiguous blob next to a bright companion), leaving 20
final PASS objects claimed individually in the tables; the other 71 new
matches are population counts without individual pixel checks. No new
candidate is detected on a single date (all have detections on at least
2 dates, most on 3), so the latent-image predecessor test is inapplicable
to this pooled multi-date catalogue population; it was not run per object.

## Limits and not checked

- The sample is F146-bright only (<= 20); fainter Roman sources are outside
  this search, as in the deep-field predecessor.
- DR4 cones 61, 297 and 311 failed with HTTP 503 on the first pass and
  succeeded on the dated retry (amendment A1); no cone is missing from the
  final cache (9,427,974 unique rows).
- Pixel stamps cover 24 of 91 new candidates; 67 are not pixel-checked.
- SIMBAD was not queried; per-object latent predecessor tests were not run
  (multi-date population, see above); parallax zero-point and Lutz-Kelker
  corrections were not applied (formal distances flagged as arithmetic).
- The epoch conversion differs from the deep-field search (amendment A0):
  that search propagated to Gregorian year about 2042.7 for MJD 61358
  through a 2016.0 base in place of 2000.0; counts here use 2026.83. The
  discrepancy is disclosed in the staged RULES.md; any comparison with
  PR 1210 counts should allow for it at high proper motions.
"""
open(f"{S}/{ID}.md","w").write(entry)
sd='91 Kepler-tile Roman sources gain Gaia DR4 astrometry with no DR3 match; two parallax cases are blends, one survives'
print("entry written; short_description chars", len(sd))
print("images:", [(f, os.path.getsize(f"{S}/{f}")) for f in os.listdir(S)])

