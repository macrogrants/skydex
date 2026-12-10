"""Search Mason & Hartkopf 2026 (AJ 171, 149) machine-readable Tables 2, 3, 8 for WD 1917+386.
Usage: python3 -I check_tables.py <dir with ajae3748t{2,3,8}_mrt.txt>"""
import sys, re, math, os
d = sys.argv[1]
# Gaia DR4 position/PM from the parent finding (epoch MJD 57936.375 = J2017.5)
ra, dec, pmra, pmdec = 289.744452, 38.721410, 25.113, -251.677
def at(year):
    dt = year - 2017.5
    return (ra + pmra*dt/3.6e6/math.cos(math.radians(dec)), dec + pmdec*dt/3.6e6)
def sexa(r, dd):
    h = r/15; hh = int(h); m = (h-hh)*60; mm = int(m); s = (m-mm)*60
    sg = '+' if dd >= 0 else '-'; a = abs(dd); D = int(a); M = int((a-D)*60); S = ((a-D)*60-M)*60
    return f"J{hh:02d}{mm:02d}{s:05.2f}{sg}{D:02d}{M:02d}{S:04.1f}", f"{hh:02d}{int(m*10):03d}{sg}{D:02d}{M:02d}"
for y in (2000.0, 2008.4587):
    print("predicted position at", y, sexa(*at(y)))
jpos, wds = sexa(*at(2000.0))
def data(fn):
    L = open(os.path.join(d, fn)).read().split('\n')
    idx = [i for i, l in enumerate(L) if l.startswith('-----')]
    return [l for l in L[idx[-1]+1:] if l.strip()]
def parse_j(s):
    m = re.match(r'J(\d\d)(\d\d)(\d\d\.\d+)([+-])(\d\d)(\d\d)(\d\d\.\d)', s)
    if not m: return None
    r = 15*(int(m[1]) + int(m[2])/60 + float(m[3])/3600)
    dd = (int(m[5]) + int(m[6])/60 + float(m[7])/3600) * (1 if m[4] == '+' else -1)
    return r, dd
def sep(a, b):
    return 3600*math.hypot((a[0]-b[0])*math.cos(math.radians(b[1])), a[1]-b[1])
# Table 8: coordinate search, 60" radius around the J2000 position
t8 = data('ajae3748t8_mrt.txt'); print("Table 8 data rows:", len(t8))
tel = {}
for i, l in enumerate(t8, 1):
    tel[l[25:32].strip()] = tel.get(l[25:32].strip(), 0) + 1
    p = parse_j(l[44:63])
    if p and sep(p, at(2000.0)) < 60:
        print(f"  T8 data row {i}: sep {sep(p, at(2000.0)):.2f} arcsec | {l.rstrip()!r} | note field: {l[64:72].strip()!r}")
print("Table 8 rows per telescope:", tel)
# Tables 2, 3: WDS designations are hhmm.m+ddmm; list anything within ~1.5 deg
def wds_deg(s):
    m = re.match(r'(\d\d)(\d\d)(\d)([+-])(\d\d)(\d\d)', s)
    if not m: return None
    return 15*(int(m[1]) + (int(m[2]) + int(m[3])/10)/60), (int(m[5]) + int(m[6])/60)*(1 if m[4] == '+' else -1)
for fn in ('ajae3748t2_mrt.txt', 'ajae3748t3_mrt.txt'):
    rows = data(fn); n = 0; near = []
    for l in rows:
        p = wds_deg(l[:10])
        if p:
            n += 1
            if sep(p, at(2000.0)) < 1.5*3600: near.append((sep(p, at(2000.0))/60, l.rstrip()))
    print(fn, "rows:", len(rows), "with WDS desig:", n, "| within 1.5 deg:", len(near))
    for s, l in sorted(near): print(f"   {s:.1f} arcmin: {l}")
    # control: a white dwarf the paper does resolve (LAWD 79 = WSI 118, WDS 19565-0103) must be found by the same parser
    c = [l for l in rows if wds_deg(l[:10]) and sep(wds_deg(l[:10]), (299.1217, -1.0425)) < 120]
    print("   control WSI 118 (19565-0103) rows found:", len(c), [x.rstrip() for x in c][:2])
    print("   literal-string hits for EGGR 375 / expected WDS", wds, ":", sum(('EGGR 375' in l) or (wds in l) for l in rows))
