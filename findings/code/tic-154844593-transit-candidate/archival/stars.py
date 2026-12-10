"""Per-star configuration shared by the D11 scripts. Ephemerides are the staged pages' values (starting points only);
stellar values are filled in by 05_stellar.py (Gaia DR4 parallax + 2MASS Ks, Mann et al. relations)."""
STARS = {
 "201816114": dict(ra=36.783221, dec=-54.415871, P=10.84902, t0=3919.3931, dur=1.08 / 24, lcs=[("CUT", 2), ("CUT", 29), ("CUT", 30), ("CUT", 69), ("CUT", 96), ("CUT", 97)],
                   qlp=[69, 96, 97], gaia_t="4743048525186099712", gaia_n="4743048525185311360", gaia3_t="4743048520888926336"),
 "24978854": dict(ra=29.496100, dec=-7.428113, P=4.316973, t0=4314.4068, dur=1.85 / 24, lcs=[("CUT", 30), ("CUT", 97), ("CUT", 108)],
                  qlp=[97], gaia_t="2466416825501114112", gaia_n=None, gaia3_t="2466416825501114112"),
 "154844593": dict(ra=345.948043, dec=-30.136657, P=5.031201, t0=4260.5301, dur=2.25 / 24, lcs=[("CUT", 2), ("CUT", 29), ("CUT", 69), ("CUT", 96), ("CUT", 106)],
                   qlp=[69, 96], gaia_t="6605089814922920192", gaia_n="6605089814922594944", gaia3_t="6605089814922920192"),
}
