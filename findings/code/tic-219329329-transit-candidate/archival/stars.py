"""Per-star configuration shared by the D11 scripts. Ephemerides are the staged pages' values (starting points only);
stellar values are filled in by 05_stellar.py (Gaia DR4 parallax + 2MASS Ks, Mann et al. relations)."""
STARS = {
 "201816114": dict(ra=36.783221, dec=-54.415871, P=10.84902, t0=3919.3931, dur=1.08 / 24, lcs=[("CUT", 2), ("CUT", 29), ("CUT", 30), ("CUT", 69), ("CUT", 96), ("CUT", 97)],
                   qlp=[69, 96, 97], gaia_t="4743048525186099712", gaia_n="4743048525185311360", gaia3_t="4743048520888926336"),
 "24978854": dict(ra=29.496100, dec=-7.428113, P=4.316973, t0=4314.4068, dur=1.85 / 24, lcs=[("CUT", 30), ("CUT", 97), ("CUT", 108)],
                  qlp=[97], gaia_t="2466416825501114112", gaia_n=None, gaia3_t="2466416825501114112"),
 "154844593": dict(ra=345.948043, dec=-30.136657, P=5.031201, t0=4260.5301, dur=2.25 / 24, lcs=[("CUT", 2), ("CUT", 29), ("CUT", 69), ("CUT", 96), ("CUT", 106)],
                   qlp=[69, 96], gaia_t="6605089814922920192", gaia_n="6605089814922594944", gaia3_t="6605089814922920192"),
 # hot-Jupiter-like candidates of the batch tess-recent-sector-transits (F/G hosts: limb darkening and Teff set here; stellar values from 05c_stellar_fgk.py)
 "219329329": dict(ra=335.349506, dec=-55.837411, P=3.481568, t0=3157.5346, dur=1.92 / 24, lcs=[("CUT", 68), ("CUT", 95), ("CUT", 102), ("CUT", 103), ("CUT", 104), ("CUT", 105)],
                   qlp=[68, 95, 102, 103, 104], gaia_t="6507925182103208960", gaia_n=None, gaia3_t="6507925182103208960", ld=(0.32, 0.25), teff=6093, tic_R=1.21, tic_M=1.14),
 "355579149": dict(ra=320.999473, dec=-54.901286, P=2.411016, t0=3128.6101, dur=1.68 / 24, lcs=[("CUT", 1), ("CUT", 27), ("CUT", 67), ("CUT", 94), ("CUT", 95), ("CUT", 102), ("CUT", 104), ("CUT", 105)],
                   qlp=[1, 27, 67, 94, 95, 102, 104], gaia_t="6463295902052743296", gaia_n=None, gaia3_t="6463295902052743296", ld=(0.39, 0.24), teff=5457, tic_R=1.16, tic_M=0.95),
}
