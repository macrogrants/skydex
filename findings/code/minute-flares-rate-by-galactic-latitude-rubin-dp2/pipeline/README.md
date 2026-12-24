# Search and simulation scripts

Run in numerical order from a folder that holds the Rubin DP2 DiaSource nightly files. They need Rubin data rights, so the data are not included. `filtered/` holds the output of step 00 and `work/` the intermediate tables.

- 00: reduces each nightly file to good detections, visit times and depths, and nearby context.
- 01 to 04: single-night repeats, motion, neighbours, light curves with 5-sigma limits.
- 05 to 07: star matches in Gaia DR3 and NSC DR2 through NOIRLab Data Lab.
- 08 to 10: flare cuts, the fading test, the final 296. The list `eye` in step 09 is the by-eye rejects, used only as a cross-check.
- 11: artificial flares in the real visits. Run it with arguments 0, 1, 2 and 3.
- 12: counts and effective exposure in `binned.json`. Give it the output folder.
