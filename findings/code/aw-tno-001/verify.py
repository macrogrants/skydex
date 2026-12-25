"""Rebuild the fixed-path DECam contrasts from nightly apertures. Python 3.10+ stdlib."""
import csv, math, statistics as st
from pathlib import Path
base=Path(__file__).resolve().parent
def table(name):
    with (base/name).open(newline="",encoding="utf-8") as f:
        return list(csv.DictReader(f))
def pool(pairs):
    total=sum(w*w for v,w in pairs)
    usable=[(v,w) for v,w in pairs if math.isfinite(v)]
    den=sum(w*w for v,w in usable)
    if den<0.65*total or den==0:
        return math.nan
    return sum(max(-6,min(6,v))*w for v,w in usable)/math.sqrt(den)
def score(rows):
    totals=[pool(list(zip(vals,[r[1] for r in rows]))) for vals in zip(*(r[0] for r in rows))]
    controls=[v for v in totals[1:] if math.isfinite(v)]
    mu,sd=st.mean(controls),st.pstdev(controls)
    return ((totals[0]-mu)/sd,(max(controls)-mu)/sd,len(controls),sum(x>=totals[0] for x in controls))
def check(group):
    dates=[r for r in table("nights.csv") if r['group']==group]
    data={}
    for p in sorted(base.glob(group+"-*.csv")):
        cells=table(p.name)
        offsets=[(int(c['east_arcsec']),int(c['north_arcsec'])) for c in cells]
        expected=[(0,0)]+[(x,y) for y in range(-19,20) for x in range(-19,20) if 49<=x*x+y*y<=361]
        assert offsets==expected
        for date in list(cells[0])[2:]:
            data[date]=[float(c[date] or "nan") for c in cells]
    assert set(data)=={r["date"] for r in dates}
    rows=[(data[r["date"]],float(r["weight"])) for r in dates]
    z,top,m,above=score(rows)
    target=next(x for x in table('scores.csv') if x['group']==group)
    assert abs(z-float(target['score']))<1e-6 and abs(top-float(target['maximum']))<1e-6
    assert m==int(target['valid']) and above==int(target['larger'])
    n=sum(1 for r in table("decam.csv") if r["group"]==group and r["aperture"])
    usable=sum(math.isfinite(r[0][0]) for r in rows)
    assert n==int(target['count']) and usable==int(target['usable_dates'])
    print(f"{group}  images {n}  nights {usable}  score {z:.3f}  best control {top:.3f}  controls at least as high {above}/{m}")
    if group=='s16':
        half=len(rows)//2
        print("First and last halves",*[round(score(r)[0],3) for r in [rows[:half],rows[half:]]])
        print("Minimum after omitting one date",round(min(score(rows[:i]+rows[i+1:])[0] for i in range(len(rows))),3))
        print("Positive dates",sum(r[0][0]>0 for r in rows))
if __name__=='__main__':
    for name in ('s16','s17','j18','s18'):
        check(name)

