# What has already been done (compiled 2026-12-11 from arXiv / journal abstract pages and the arXiv listing API)

Queries used: arXiv API (`export.arxiv.org/api/query`) for abs:exomoon AND abs:TESS; (exotrojan | co-orbital | trojan) AND TESS;
"orbital sampling effect"; title exomoon(s), newest 60; plus the abstracts of the papers named below. Listings saved in `lit/*.xml`.
Not consulted: full texts behind publisher pages (A&A PDF returned HTTP 403), ADS full-text search (needs an account token).

## Exomoons
- Hunt for Exomoons with Kepler (HEK I-V; Kipping+ 2012-2015): Bayesian photodynamical fits planet by planet; HEK V
  (arXiv:1503.05555) surveyed 41 KOIs (57 in total by then), no compelling moon, 13 spurious detections from artefacts,
  activity or perturbing planets; sensitive to Earth-mass moons in about 1 in 3 cases.
- Teachey, Kipping & Schmitt 2018 (HEK VI, arXiv:1707.08563): stacked the folded transits of 284 Kepler candidates at
  0.1-1 au (grand light curve rms 5.1 ppm): Galilean-analogue occurrence < 0.38 (95%); singled out Kepler-1625 b.
- Kepler-1625 b-i: Teachey & Kipping 2018 (arXiv:1810.02362), one HST transit, Neptune-size moon proposed. Doubts:
  Kreidberg+ 2019 (independent HST reduction, no moon dip), Heller+ 2019 (other solutions), Teachey+ 2020
  (arXiv:1904.11896, reply), Heller & Hippke 2024 (arXiv:2312.03786; signal attributed to limb-darkening treatment of the
  one HST transit; false-positive rate 10.9% by injection), Kipping+ reply (arXiv:2401.10333; both candidates "remain viable").
- Kepler-1708 b-i: Kipping+ 2022 (arXiv:2201.04643), survey of 70 cool giant Kepler candidates, one 4.8-sigma candidate,
  2.6 R_earth at ~12 planetary radii. Contested by Heller & Hippke 2024 (false-positive rate 1.6%, stellar activity).
- Orbital sampling effect: Heller 2014 (arXiv:1403.5839) and Heller, Hippke & Jackson 2016 (arXiv:1603.07112) for the
  method; Hippke 2015 (arXiv:1502.05033) applied it to all Kepler planets: four per-planet candidates passing some tests
  and a super-stack dip of 6+-2 ppm for 35 d < P < 80 d (moon radius ~2100 km), not confirmed since.
- Timing: Heller+ 2016 (arXiv:1604.05094, TTV-TDV patterns), Kipping & Yahalomi 2023 (arXiv:2211.06210, "exomoon
  corridor" search of Kepler TTVs; Kepler-1513 b), Yahalomi+ 2024 (arXiv:2310.03802: that signal is a perturbing planet).
- JWST: Kepler-167 e single transit (arXiv:2511.15317), TOI-700 d/e (arXiv:2604.05235), LP 890-9 c, twelve transits,
  moons > 0.1 R_earth excluded (arXiv:2609.05301). A JWST candidate set around a young free-floating-mass object in Orion
  appeared 2026-12-08 (arXiv:2612.13875); not a transiting-planet host in the present sense.
- TESS specifically: I found no systematic photometric (stacking / orbital-sampling) moon search of TESS planets.
  Single systems: nu2 Lupi d with CHEOPS (arXiv:2302.01853), HD 95338 b with CHEOPS+TESS (arXiv:2507.15318; a 0.6 R_earth
  moon transit excluded at 1 sigma). TTV catalogues of TESS planets exist (single-planet systems, A&A 2025; multi-TOI
  systems, arXiv:2606.17218) but are aimed at planets, not moons. A convolutional-network study (arXiv:2109.10503) and
  the survival review of Perez-Rodrigo & Rebollido 2026 (arXiv:2609.07320) list targets, not limits.
- Tidal survival: Barnes & O'Brien 2002; Sucerquia+ 2019 (arXiv:1912.08049); "The fate of exomoons around hot Jupiters"
  (arXiv:2509.13263): moons of close-in planets are short-lived, the reason for the P >= 10 d cut here.

## Trojans / co-orbitals
- Timing versus radial velocity ("alpha test"): Ford & Gaudi 2006; Madhusudhan & Winn 2009 (arXiv:0811.1996, 25 planets,
  median 2-sigma limit 56 M_earth); TROY I (Lillo-Box+ 2018a, arXiv:1710.01138, 46 planets with P < 5 d), TROY II (2018b,
  arXiv:1807.00773, nine systems, radial velocity + photometry + timing, super-Earth mass limits in six), TROY III
  (Balsalobre-Ruza+ 2024, arXiv:2407.04677, 95 planets of low-mass stars, one 3-sigma candidate, two weak candidates with
  light-curve dimmings near a Lagrangian point).
- Photometric: Moldovan+ 2010 (arXiv:1005.3323, HD 209458 with MOST, swarm depth limit 1e-4); Janson 2013
  (arXiv:1307.7161, 2244 KOIs, no candidate, typical sensitivity Earth size); Hippke & Angerhausen 2015
  (arXiv:1508.00427, super-stack of ~4000 Kepler candidates: average Trojan area per planet below that of one 460 km
  body at 2 sigma, and a tentative dip for P > 60 d); Kepler-91 b (Placek+ 2015, arXiv:1511.01068).
- Transit timing: Haghighipour+ 2013; Zhang+ 2026 (arXiv:2603.27215, A&A 709, A35): TESS timing of 260 hot Jupiters,
  Trojans above ~1 M_earth (3 M_earth with errors included) excluded in half of them for 15 deg libration.
- Other: TOI-178 co-orbital hypothesis (Leleu+ 2019) later resolved as a resonant chain; PDS 70 b L5 dust (arXiv:2307.12811).
- TESS specifically: timing (Zhang+ 2026) and the two TROY III dimmings; I found no photometric search of TESS light
  curves for transits at L4/L5 over a sample, and no stack.

## Skydex (index refreshed 2026-12-11, 390 findings; keyword search repeated the same day on 431 findings, commit 5617940: no change)
No entry on exomoons or exoplanet co-orbitals. Related entries read: `lp-890-9-c-jwst-prism` (JWST spectrum, mentions the
moon limit paper), `kepler-603-hidden-giant` and `koi-6017-third-body` (timing variations attributed to a planet / third
body), `gaia-dr4-transit-audit` (TESS folds of Gaia candidates), `mpc-itf-trojans-centaur` (Solar System Trojans).

## What this work adds
1. A photometric L4/L5 transit search, per planet and stacked, of 291 TESS planets with predicted sensitivity to bodies
   of <= 1 R_earth: complements the timing limits (mass) of Zhang+ 2026 with radius/area limits, and extends the Kepler
   photometric searches to nearby bright and small stars.
2. An orbital-sampling moon test with physical-moon injections for 42 TESS planets with P >= 10 d, none of which were
   in the Kepler searches.

## Provenance of the statements above
Read on the pages this session (abstracts): HEK V, HEK VI, Teachey & Kipping 2018, Teachey+ 2020, Kipping+ 2022,
Heller & Hippke 2024 and the reply, Heller 2014, Hippke 2015, Kipping & Yahalomi 2023, LP 890-9 c limit, HD 95338 b,
Janson 2013, Hippke & Angerhausen 2015, Madhusudhan & Winn 2009, Moldovan+ 2010, TROY I-III, Zhang+ 2026.
Titles only (from the listings): nu2 Lupi d, Kepler-167 e, TOI-700 d/e, Yahalomi+ 2024, the TESS TTV catalogues,
arXiv:2509.13263, arXiv:2612.13875, PDS 70 b, Placek+ 2015, Leleu+ 2019.
From memory, not re-read today: Kreidberg+ 2019 and Heller+ 2019 (their conclusions as cited in the abstracts above),
Barnes & O'Brien 2002, Ford & Gaudi 2006, Haghighipour+ 2013 beyond its title, Domingos+ 2006, Kipping 2009,
and the statement that TOI-178 was later resolved as a resonant chain.
