# Pre-registration: stage 11, blind DR24 test of ZTF 744211100011896 (written before DR24 was fetched)

Star: ZTF DR23 744211100011896 (r), RA 81.555725 Dec +49.091686; g counterpart 744111100008344.
Ephemeris from DR23 only (12 primary-eclipse core points, r - median > 0.28 mag, cycles 0..376):
  P = 5.882991 +- 0.000071 d, T0 (primary minimum) = MJD 58335.45449 +- 0.01346.
  Secondary eclipse seen in DR23 at phase 0.444-0.458 (eccentric orbit).
Baseline from DR23: median r m0 and scatter s = 1.4826 MAD, used unchanged.

Test data: ZTF DR24 zr epochs of the same objectid with catflags == 0 and HMJD > 60611.4 (IRSA light-curve
service). Phase = ((t - T0) / P) mod 1.

Windows: primary |phase| < 0.035 (phase measured -0.5..0.5); secondary 0.435 <= phase <= 0.467.
Dip point: z = (r - m0) / sqrt(s^2 + err^2) > 5 and r - m0 > 0.08 (stage-9 rule 3).

PASS if all of:
  1. outside both windows, at most 1 DR24 dip point;
  2. at least one DR24 epoch falls inside a window, and either (a) some epoch has |phase| < 0.008 and the
     median r - m0 of those epochs is > 0.2, or (b) at least one in-window epoch is a dip point.
FAIL if 1 fails, or if in-window epochs exist but neither 2a nor 2b holds.
INCONCLUSIVE if no DR24 epoch falls inside a window.
Chance check: the same test run with 1000 random ephemerides (P uniform in 0.9P..1.1P, T0 uniform over one
cycle, seed 11); the fraction that PASS is reported next to the result.
