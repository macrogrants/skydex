"""Approximate conversion between the number of red giants in the channel-B selection box and V-band luminosity, from the
fuel-consumption theorem (Renzini & Buzzoni 1986): N_phase = B(t) * L_bol * t_phase. This is an order-of-magnitude scale
for stating the search depth, NOT a measurement: no isochrone service was reachable on 2026-12-12 (MIST and PARSEC both
failed to connect). Assumptions are printed with the result. Output: work/dwarfgal/n300/lum_scale.txt"""
import numpy as np
B = 2.2e-11          # specific evolutionary flux of an old population, stars per year per bolometric solar luminosity
LBOL_LV = 1.6        # bolometric to V-band luminosity ratio of an old metal-poor population (solar units)
T_BOX = 1.65e7       # years spent on the red giant branch within the box (0.3 mag above to 3.0 mag below the F158 tip)
MV_SUN = 4.83
per_LV = B * LBOL_LV * T_BOX
L = ["red giants in the box per solar V luminosity: %.2e (B = %.1e /yr/Lsun,bol; Lbol/LV = %.1f; time in box = %.2e yr)" % (per_LV, B, LBOL_LV, T_BOX),
     "plausible range of the time in the box 1.2e7 to 2.2e7 yr and of Lbol/LV 1.3 to 1.9 gives a factor 1.6 either way (about 0.5 mag)"]
for n in (8, 12, 16, 24, 36, 54, 80): L.append("N = %3d red giants in the box  ->  L_V = %.1e Lsun  ->  M_V = %.1f" % (n, n / per_LV, MV_SUN - 2.5 * np.log10(n / per_LV)))
open("work/dwarfgal/n300/lum_scale.txt", "w").write("\n".join(L) + "\n"); print("\n".join(L))
