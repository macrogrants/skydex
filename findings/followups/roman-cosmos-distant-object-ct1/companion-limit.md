---
parent: roman-cosmos-distant-object-ct1
id: companion-limit
title: "CT1 is a single point source in both Roman visits: no co-moving companion between 0.15 and 3 arcsec"
kind: follow-up
author: "@pmcao, Anna Cao, Alex Cao"
date: 2026-12-11
summary: "The 12 Roman exposures, stacked in the object's frame, show no second source moving with CT1 on either night. Injected companions set the limit: 1.0 mag fainter would be seen from 0.33 to 2 arcsec, equal brightness down to 0.11 to 0.17 arcsec."
images:
  figure: findings/followups/roman-cosmos-distant-object-ct1/assets/companion-limit/ct1_companion_stacks.webp
  figure_caption: "Top row 2026-11-12, bottom row 2026-12-08. Left: stack in the object's frame. Right: after subtracting the star PSF. Each panel is 6.7 arcsec across, north up, east left."
evidence:
  - label: Data
    value: "the 12 exposures of the entry: 4 on 2026-11-12 (2 F062, 2 F158) and 8 on 2026-12-08 (4 F062, 4 F158), 63 s each; stack S/N 27 and 31"
  - label: Resolved companion, 0.15 to 3 arcsec
    value: "highest peak after subtracting the star PSF: S/N 4.6 (11-12) and 2.8 (12-08); threshold 7.3 set from 240 control stacks of single stars; the two peaks are at different offsets"
  - label: Blended companion, below 0.2 arcsec
    value: "single-PSF fit quality 1.5 and 1.9 control standard deviations above the controls on the two nights; threshold 8.8; a two-source fit beats the controls in 0 of 12 exposures"
  - label: Limit from injected companions, 2026-12-08
    value: "recovered in 4 of 4 trials: 1.0 mag fainter at 0.33 to 2 arcsec, 0.5 mag fainter at 0.22 arcsec and (blended) at 0.165 arcsec; equal brightness in 3 of 4 at 0.11 arcsec; nothing at 0.055 arcsec"
  - label: Limit from injected companions, 2026-11-12
    value: "recovered in 4 of 4 trials: 1.0 mag fainter at 1 to 2 arcsec, 0.5 mag fainter at 0.5 arcsec, equal brightness at 0.33 arcsec and (blended) at 0.11 arcsec"
  - label: Physical scale
    value: "1 arcsec is about 26,000 km at 36 au (22,000 to 32,000 km over the entry's 31 to 44 au); a 100 km body there has a Hill radius near 9 arcsec, so only the inner third of the stable region was searched"
reproduce:
  command: null
  files:
    - path: findings/followups/roman-cosmos-distant-object-ct1/code/companion-limit/ct1_summary.csv
      label: Both nights, all statistics and thresholds
    - path: findings/followups/roman-cosmos-distant-object-ct1/code/companion-limit/ct1_injection_recovery.csv
      label: Injected-companion recovery by separation and magnitude difference (4 position angles per cell)
    - path: findings/followups/roman-cosmos-distant-object-ct1/code/companion-limit/ct1_two_source_fit.txt
      label: Two-point-source fit of every exposure against control stars
    - path: findings/followups/roman-cosmos-distant-object-ct1/code/companion-limit/rules_companions.txt
      label: Rules declared before the search, with dated amendments
    - path: findings/followups/roman-cosmos-distant-object-ct1/code/companion-limit/code/A3_companions.py
      label: Stacks, controls, injections
    - path: findings/followups/roman-cosmos-distant-object-ct1/code/companion-limit/code/A6_summarise.py
      label: Thresholds and limits
    - path: findings/followups/roman-cosmos-distant-object-ct1/code/companion-limit/code/A7_vet.py
      label: CT1 tables and cut-outs
    - path: findings/followups/roman-cosmos-distant-object-ct1/code/companion-limit/code/A9_two_psf.py
      label: Two-point-source fit
  data_inputs: "Roman WFI program 1049 level-2 images (public bucket), cut-outs of 6.7 arcsec around the object, PSF stars and control positions; static sky removed with templates from the other visits of the field"
---

The figure attached to this follow-up shows the stacks: top row 2026-11-12, bottom row 2026-12-08; left, the stack in the object's frame; right, after subtracting the star PSF. Each panel is 6.7 arcsec across, north up, east left.

## Findings
- **No companion.** On neither night does any peak between 0.15 and 3 arcsec from CT1 reach the threshold. The threshold (S/N 7.3) is the highest value in 240 control stacks built for the 15 moving objects of program 1049: a real field star, with photon noise added, placed on blank sky a few arcsec along each track. CT1's own 16 controls reach S/N 4.7 (12-08) and 6.2 (11-12).
- **The two nights do not repeat each other.** The highest residual is 1.9 arcsec north-west of the object on 11-12 and 2.3 arcsec south-east on 12-08. A companion on an orbit of months to years would not move that far in 26 days.
- **Not blended.** The single-PSF fit of CT1 is slightly worse than that of its control stars on both nights (ratio of fit quality 1.15 to 1.25), but by less than is usual for the other moving objects of the program. A two-point-source fit of every exposure gives a different position for the second source each time and never improves the fit more than it does for the controls.
- **What that excludes.** An equal-brightness pair wider than 0.165 arcsec (4,400 km at 36 au) on both nights, and in 7 of 8 trials one of 0.11 arcsec (2,900 km); and a companion with 40% of CT1's flux between 0.33 and 2 arcsec (8,700 to 53,000 km) on 2026-12-08.

## Limits
- One companion per trial was injected at four position angles, so each recovery fraction rests on four trials. Limits are quoted where all four were recovered.
- Fainter than 1.5 mag below CT1 nothing is recovered at any separation: the stacks are 252 s and 504 s deep and CT1 itself is only S/N 27 to 31.
- The search stops at 3 arcsec. Wider companions would appear as separate objects in a moving-object search and were not looked for here.
- The control stars could not be validated against real faint single stars (too few in the cut-outs): bright real stars fit the PSF model worse than the controls do. This is why the blended test is judged against the other moving objects as well as against the controls.
- The thresholds for program 1049 were merged into one group (15 objects) after the first results were seen, because single objects had only 16 controls each. Recorded in the rules file as amendment 8.
- The steps were run one by one; the sequence was not re-executed end to end.
