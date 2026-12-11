"""Chance-alignment probability for a candidate pair: count Gaia DR4 sources within R deg of the primary
(excluding the inner 6 arcmin) whose motion lies within the pair's observed |dmu| (at least 5 mas/yr) of the primary's
and whose parallax is within 3 sigma of the primary's (sigma = the source's own error; parallax/error >= 3) -- i.e. the
same tests the companion passed. P = N / area * pi * sep^2.
usage: python3 05_chance.py <ra_p> <dec_p> <pmra_p> <pmdec_p> <plx_p> <dmu> <sep_arcsec> [R_deg]"""
import sys, io, math, urllib.request, urllib.parse
ra, dec, pmra, pmdec, plx, dmu, sep = map(float, sys.argv[1:8]); R = float(sys.argv[8]) if len(sys.argv) > 8 else 1.0
tol = max(dmu, 5.0)
q = (f"SELECT COUNT(*) AS n FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{R})) "
     f"AND 0=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},0.1)) "
     f"AND parallax_over_error>=3 AND ABS(parallax-{plx})<=3*parallax_error "
     f"AND SQRT(POWER(pmra-({pmra}),2)+POWER(pmdec-({pmdec}),2))<={tol}")
d = urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}).encode()
t = urllib.request.urlopen(urllib.request.Request("https://gea.esac.esa.int/tap-server/tap/sync", data=d,
                           headers={"User-Agent": "Mozilla/5.0 (generic research client)"}), timeout=300).read().decode()
n = int(t.splitlines()[1])
area = 2 * math.pi * (1 - math.cos(math.radians(R))) * (180 / math.pi) ** 2 * 3600 ** 2 - math.pi * 360 ** 2  # arcsec^2
p = max(n, 1) / area * math.pi * sep ** 2
print(f"N_match={n} within {R} deg (|dmu|<={tol:.1f}); P_chance{'<' if n == 0 else '='}{p:.2e}")
