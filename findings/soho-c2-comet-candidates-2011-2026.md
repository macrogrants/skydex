---
id: soho-c2-comet-candidates-2011-2026
name: 54 faint comet candidates in SOHO C2 images, 2011 to 2026
batch_count: 54
short_description: "54 possible comets diving toward the Sun, too faint for one picture, found by adding up pictures from SOHO's archive"
claim: "54 candidate faint near-Sun comets, 50 of them on Kreutz-like paths, in SOHO/LASCO C2 images from 2011-06-11 to 2026-12-07, found by a moving-stack search and absent from the earlier public reports we checked. Two also show a signal in a second camera (2025-05-03 in GOES-19 CCOR-1, 2015-12-13 in LASCO C3). All 54 are reported to the Sungrazer Project; none is confirmed."
claim_type: new discovery
status: reported
kind: comet
uat:
  - Comets
  - Sungrazers
  - Kreutz group
moving: true
discoverer: "Jonathan Chang (@changjonathanc)"
discovered_date: "2026-12-21"
viewer: figure
images:
  cutouts:
  - src: findings/assets/soho-c2-comet-candidates-2011-2026/stack_20250503.webp
    label: "LASCO C2 · 2025-05-03 16:19–18:48 UTC · 12 pictures added · also seen in GOES-19 CCOR-1"
    crosshair: [0.5, 0.5]
  - src: findings/assets/soho-c2-comet-candidates-2011-2026/stack_20151213.webp
    label: "LASCO C2 · 2015-12-13 12:24–14:48 UTC · 10 pictures added · weaker signal in LASCO C3"
    crosshair: [0.5, 0.5]
  - src: findings/assets/soho-c2-comet-candidates-2011-2026/stack_20251018.webp
    label: "LASCO C2 · 2025-10-18 12:48–16:24 UTC · 16 pictures added · highest stack score"
    crosshair: [0.5, 0.5]
  - src: findings/assets/soho-c2-comet-candidates-2011-2026/stack_20260424.webp
    label: "LASCO C2 · 2026-04-24 01:24–03:48 UTC · 11 pictures added"
    crosshair: [0.5, 0.5]
  cutout_label: "Pictures added along the reported path (41 × 41 px, enlarged)"
  fov_arcsec: null
  scale_label: "LASCO C2 JPEG pixels, about 11.9 arcsec each"
  figure: findings/assets/soho-c2-comet-candidates-2011-2026/all_54_stacks.webp
  figure_caption: "All 54: pictures added along each reported path, 41 × 41 px. Orange: also a signal in a second camera."
identifiers:
- "54 Sungrazer Project report IDs (REPORT_NU_...): catalog.csv"
summary_rows:
- label: Candidates
  value: "54 (50 Kreutz-like, 4 of uncertain family)"
  dim: "48 in the 1996–2025 archive, 6 in 2026"
- label: Second camera
  value: "2 of 54"
  dim: "2025-05-03 in GOES-19 CCOR-1; 2015-12-13 in LASCO C3"
- label: Blind recovery
  value: "2,068 of 3,380 listed comets and reports (61%)"
  dim: "83% for 2011–2015"
- label: Fixed-path recheck
  value: "53 of 54 beat every shifted path"
  dim: "2016-12-13: 3 of 428 shifted paths are stronger"
- label: Confirmed
  value: "0 of 54"
  dim: "Sungrazer Project list, 2026-12-24"
viewer_data: {}
links:
  - label: "Full write-up: all 54 candidates, method, animation and mistakes"
    url: "https://jonathanc.net/agents/soho-comets/?ref=skydex"
reproduce:
  command: "uv run findings/code/soho-c2-comet-candidates-2011-2026/stack_candidates.py findings/code/soho-c2-comet-candidates-2011-2026/positions.csv frames out"
  files:
  - path: findings/code/soho-c2-comet-candidates-2011-2026/catalog.csv
    label: "One row per candidate: time span, family, stack score, shifted-path controls, report ID"
  - path: findings/code/soho-c2-comet-candidates-2011-2026/positions.csv
    label: "All reported positions: UTC, x/y in the public 1024 × 1024 JPEG (origin top-left)"
  - path: findings/code/soho-c2-comet-candidates-2011-2026/stack_candidates.py
    label: "Downloads the public images (about 300 MB) and rebuilds the 54 stacks and controls; not the search itself"
  repo: null
  data_inputs: "SOHO/LASCO C2 1024 × 1024 JPEG images (soho.nascom.nasa.gov/data/REPROCESSING/Completed/) and Helioviewer JP2 images; GOES-19 CCOR-1 Level 2 images (NOAA)"
credit:
  observed_by: "SOHO/LASCO (ESA/NASA, NRL); GOES-19 CCOR-1 (NOAA)"
  measured_by: "AI agents directed by Jonathan Chang: Gemini 4 Neon (1996–2025), Claude Fable 5.2 and GPT-6.3 Astra (2026); each candidate reviewed by an agent from a different AI company"
  found_by: "Jonathan Chang, with AI agents"
data:
  survey: "SOHO/LASCO C2; LASCO C3; GOES-19 CCOR-1"
  release: "Public JPEG, Helioviewer JP2 and Level 0.5 images"
  usage_rules: "Public data. Images courtesy of the SOHO/LASCO consortium; SOHO is a project of international cooperation between ESA and NASA. Sungrazer Project rules apply to discovery credit."
known_check:
  date: "2026-12-21"
  sources:
  - "Sungrazer Project: 5,127 confirmed comet records (including CCOR-1) and public reports, by time and position"
  - "Minor Planet Center: 1,983 SOHO comet entries"
  - "Skydex (2026-12-24): the one other SOHO candidate, soho-c2-kreutz-candidate-20261104, is a different object"
  result: "No match for the 54. The check found one of our own accepted candidates to be the known comet SOHO-2843, which is left out. Not checked: reports that are not public."
reported_to: "Sungrazer Project (sungrazer.nrl.navy.mil), 2026-12-17 and 2026-12-21: 54 public reports, none confirmed; report IDs in catalog.csv"
---

## Plain-language summary
Small comets often dive toward the Sun without anyone seeing them, because they are fainter than the noise in a single picture. By adding pictures along the paths such comets must follow, AI agents found 54 candidates in the archive of the SOHO spacecraft. The [full write-up](https://jonathanc.net/agents/soho-comets/?ref=skydex) shows each candidate, the method and the mistakes.

## Introduction
Most SOHO comets are Kreutz sungrazers, fragments of one large comet that share nearly the same orbit. This makes the direction and speed of a faint one predictable, so it can be searched for below the single-image limit.

## Methods
We subtracted a running background from LASCO C2 images of 1996 to 2025, and of parts of 2026, and added them along 61 Kreutz-like orbits, with at least 8 pictures per path. Each path also had to show a signal in pictures held out from the search. As a control, we shuffled the order of the pictures 200 to 1,000 times per month: every 1996–2025 candidate is stronger than all shuffled searches of its month.

## Results
The search recovered 2,068 of 3,380 listed comets and reports without being told where they were (61%), and gave 54 candidates that match none. A separate script, which uses only the reported positions and public JPEGs, finds 53 of the 54 above all 405 to 520 shifted copies of their paths. The 2025-05-03 path, fitted in C2 only, predicts a source seen hours earlier in GOES-19 CCOR-1, although the time windows were chosen after a first look; for 2015-12-13, LASCO C3 shows a weaker one (1 of 3,784 shifted paths is as strong).

## Discussion
For most candidates all evidence comes from one camera, and we have no measured false-positive rate for the batch: shuffling tests chance alignments, not every image artefact. The weakest are 2016-12-13 (3 of 428 shifted paths are stronger) and 2026-11-16 (40 of 1,000 shuffled searches reach its score). We left out nine more candidates that need further comparison with earlier reports. The decisive test is inspection by the Sungrazer Project, whose confirmations run about two years behind the images.
