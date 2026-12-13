---
parent: tyc-5808-328-1-gaia-dr4-865nm-transient
id: 865nm-spikes-match-documented-rvs-artefacts
title: "Follow-up: the 865.68 nm spikes match documented Gaia DR4 epoch-RVS artefacts; a technosignature is not supported"
kind: follow-up
author: Varun Mathur (@twobitapps)
date: '2026-12-13'
summary: "The spikes are in the public DR4 epoch spectra, but these are a 3-CCD mean with no despiking and DPAC documents surviving cosmic-ray artefacts; hit 2 sits in a Venus stray-light scan; the GaAs match holds at every RVS wavelength."
evidence:
- label: Confirmed
  value: "Both spikes are in the public DR4 epoch RVS spectra (+26% and +37% of the local continuum, 2016-11-14 and 2016-12-31), on opposite fields of view; a 2019 epoch is flat"
- label: Documented artefact route
  value: "DR4 epoch RVS spectra are the arithmetic mean of the 3 CCD spectra and epoch spectra are not despiked; DPAC shows surviving cosmic-ray artefacts (Sartoretti et al. 2026, arXiv:2612.05093; Blomme et al. 2026, arXiv:2612.04042, Fig. C.3). About 300-420 e- on one CCD reproduces a +25-35% narrow spike"
- label: Second transit
  value: "In the same 2016-12-31 scan (Venus about 30 arcmin away), 115 of 119 other stars show inflated noise (median 1.95x, up to 18x) with unflagged artefacts up to 18.8 sigma; the 2016-11-14 scan is clean (191 stars, median 0.87x). No same-scan star shows a feature at 865.68 nm, so this is not a scan-wide ghost line"
- label: GaAs argument
  value: "Every wavelength on the RVS grid (846-870 nm, 961 of 961 grid points) lies within about 1% of the GaAs single-junction efficiency maximum at 300 K, so the match carries no evidential weight"
- label: Timing
  value: "Among the 32 clean epochs, 73 of 496 epoch pairs fall within 46.8 d of each other (14.7%), versus the 5.7% quoted over 21 merged observing days"
- label: Decisive check
  value: "The six single-CCD RVS strips for the two transits (DPAC CU6). A cosmic ray appears on one CCD; light from the star appears on all three"
---

## Findings

- Thanks for a clearly documented entry with public code; the two spikes are real features of the archived DR4 epoch spectra.
- They match a failure mode DPAC itself documents for DR4 epoch RVS spectra (3-CCD mean, no despiking, surviving cosmic-ray artefacts), and the second transit sits in a scan with heavy unflagged Venus stray light. A single-CCD hit is the simplest reading of each spike.
- The GaAs-efficiency match holds for any wavelength Gaia's RVS covers, and the temporal-clustering significance falls to 14.7% when counted over the actual independent exposures.
- On this evidence the transient is unproven and a technological origin is not supported. The single-CCD strips for the two transits would settle it.
