# Plans, as fixed before the measurements
Condensed from the working notes.

## First reduction (written 2026-12-23, before any photometry on the new stack; an earlier, rougher stack of the same images had already shown no light)
- Leave out visits 03, 08, 09, 15, 30 and Z2 (failed guiding). Check version with every visit whose alignment scatter allows it.
- Main circle 0.3 arcsec, second 0.15; also 0.2 and 0.5. Mean of all galaxies with at least half of the maximum exposure weight. No weights, no other rejection.
- Positions: JWST (JADES) for the eight galaxies with an identifier in the preprint, the centres recovered from the published picture for G6 and G8. Repeat at common shifts of 0.1 and 0.2 arcsec.
- Noise: 50,000 stacks of the same number of blank circles. Blank = more than 0.8 arcsec from every catalogued source and from every source of 5 sigma or more in the new mosaic itself.
- Charge-transfer loss: galaxies chosen only by F435W magnitude, 2026 against 2012 light.
- SUPPORTED: a stack at 3 sigma or more with a flux within 2 sigma of the published one. NOT CONFIRMED: stack below 3 sigma and fewer than 0.13% of (blank stacks + published light) below ours. NOT DECISIVE: anything else.
- Kill: blank stacks beat the published light in more than 1% of cases, or planted sources come back more than 10% off.
- "The recipe makes the signal" is claimed only if blank stacks average 2 sigma or more at a masking of 8 to 15%, and masking the centre too brings galaxies and blank mean below 2 sigma.

Outcome: NOT CONFIRMED. The condition for the recipe was met, but the statement is NOT made on the page, because a later check showed that these settings do not fit the preprint's own blank-sky test.

## Blind reduction (written 2026-12-24, before any galaxy flux was seen by the agent that did it)
- Own reduction from the 64 files. Exposures kept only if guiding was good and compact sources are not trailed.
- Circles with exact pixel overlap; sky from a ring of 0.6 to 1.5 arcsec with sources masked. A galaxy counts if its circle has at least half of the median exposure time. Plain unweighted mean.
- Error: scatter of 20,000 stacks of the same number of random empty places (no catalogued source within 0.6 arcsec, no detection in the circle).
- Planted 28.52 mag sources in the single exposures before sky subtraction, cosmic-ray rejection and drizzling.
- Kills: planted sources not back within 15%; frames misaligned by more than 0.05 arcsec; zero point off by more than 0.1 mag.

Outcome: planted sources and alignment passed. The zero-point kill was changed: the new circle magnitudes are 0.36 mag fainter (median) than the UVUDF catalogue, which would have been a kill as written. The 2012 mosaic measured the same way is 0.33 mag fainter than its own catalogue, so the difference is galaxy light outside the circle. The agent compared new and old images in equal circles of 0.6 arcsec instead: 0.04 mag (122 objects). Other changes made on the way: library star profiles for the 2012 mosaics (almost no star is in the field), and a source mask made from the image itself, the same for galaxies and random places.

## Second reduction
Made by an agent whose task was to break the first result. It knew that result. It had no written plan beyond the rule for keeping exposures (own alignment scatter below 60 mas), fixed before the galaxies were measured.

## Fourth reduction (2026-12-26, before posting)
Made by an agent that knew all earlier results. The rule for keeping exposures (guiding flag normal, own shift within 0.15 arcsec of the median, objects agreeing to 0.1 arcsec) was fixed before any flux was looked at. A first detector-loss test also asked for a 2012 F336W magnitude and gave larger losses (about 30 to 35%); that choice favours objects whose 2012 light is too high by chance, so it was replaced by a choice from F435W alone.
