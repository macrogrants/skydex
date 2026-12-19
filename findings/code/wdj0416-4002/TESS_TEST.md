# TESS period search for Gaia DR4 227766037015779200: rules written before looking (2026-12-19, 05:58 PST)

Data: TESSCut 15x15 px cut-outs, sectors 19 (30 min), 59 and 86 (200 s). Seen so far: mean images only.
The star adds about 40 e/s on top of 900 to 3,100 e/s from the wing of the 7th-magnitude neighbour 2.8 px away.

Method (`tess_pix.py`): per pixel, per orbit, remove by least squares the neighbour's centroid motion (x, y, squares, product),
the neighbour's total flux and the background; subtract a 0.5-day running median; combine pixels with weights for a point source at
the star's position. Lomb-Scargle from 3 to 216 cycles a day (sector 19: 3 to 24).

A period counts only if all of these hold:
1. In sector 59 and in sector 86 separately, a peak at the same frequency (within 0.03 cycles a day) is higher than the highest peak
   at any of the control positions (same distance from the neighbour, other directions; and blank sky) in that sector.
2. The amplitude image at that frequency is centred on the star, not on the neighbour or another star.
3. The amplitudes in the two sectors agree within a factor of two.
A harmonic pair (f and 2f) counts as one period. Gaia's 51.9988 and ZTF's 204.64 cycles a day are tested as fixed frequencies with the
same control positions. If nothing passes, the result is "no period found" with the amplitude limit from the controls.
