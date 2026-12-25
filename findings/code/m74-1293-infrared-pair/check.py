"""Run python3 check.py with the CSVs alongside it.

M74 source 1293. Check the Webb measurements, refit the unresolved Spitzer
series, and check sensitivity to withheld data. No image reductions or
downloads. Flux densities in microjanskys. The fitted period is provisional.
"""
from math import cos, sin, pi
import csv
from math import hypot
from pathlib import Path
from statistics import median


def read(name):
    with Path(__file__).with_name(name + ".csv").open() as f:
        return list(csv.DictReader(f))


def values(rows, column):
    return [float(r[column]) for r in rows]


# Coordinates relative to peak A. F405N-F444W denotes a filter combination.
webb = read("webb")
short = ("F150W","F187N","F200W")
long = ("F335M","F405N-F444W","F444W")
positions = {}
for band in short+long:
    rows = [r for r in webb if r["filter"]==band]
    offsets = []
    for r in rows:
        e, n = float(r["east_arcsec"]), float(r["north_arcsec"])
        if r["registration"]=="base" and r["subtraction"]=="kernel":
            positions[band] = (e,n)
        offsets.append(hypot(e-.064,n+.113) if band in short else hypot(e,n))
    print(band, "peak", positions[band], "largest offset from expected peak in arcsec", round(max(offsets),4))
a,b = positions["F444W"],positions["F200W"]
distance = hypot(a[0]-b[0],a[1]-b[1])
print(f"Separation of the two losses {distance:.4f} arcsec")
assert 0.12 < distance < 0.14

for band in ("5.6","12.8","15.0"):
    rows = [r for r in read("return") if r["band_um"]==band and r["flux_uJy"]]
    j,d = [values([r for r in rows if r["date"].startswith(month)],"flux_uJy")
           for month in ("2023-07","2025-12")]
    print(f"{band} um median {median(j):.2f} to {median(d):.2f}, {len(j)} and {len(d)} exposures")
    assert min(d)>max(j)

# Weighted least squares. Subtract a separate mean in each instrument
# era from the data and from both waves before solving the 2x2 system.
s = read("spitzer")
t = values(s,"MJD")
y = values(s,"relative_uJy")
w = [1/x**2 for x in values(s,"scatter_uJy")]
all_rows = list(range(len(t)))


def fit(held):
    train = [i for i in all_rows if i not in held]
    eras = [[i for i in train if (t[i]<55000)==cold] for cold in (False, True)]

    def center(v):
        means = [sum(v[i]*w[i] for i in rows)/sum(w[i] for i in rows) for rows in eras]
        return [x-means[t[i]<55000] for i,x in enumerate(v)]

    def dot(u,v):
        return sum(w[i]*u[i]*v[i] for i in train)

    z = center(y)
    best = -1
    for p in range(260,2851,2):
        phase = [2*pi*(x-58000)/p for x in t]
        c = center(list(map(cos,phase)))
        h = center(list(map(sin,phase)))
        cc,hh,ch = dot(c,c),dot(h,h),dot(c,h)
        cz,hz = dot(c,z),dot(h,z)
        det = cc*hh-ch**2
        u,v = (hh*cz-ch*hz)/det,(cc*hz-ch*cz)/det
        power = (u*cz+v*hz)/dot(z,z)
        if power>best:
            best = power
            wave = sum(w[i]*(z[i]-u*c[i]-v*h[i])**2 for i in held)
            constant = sum(w[i]*z[i]**2 for i in held)
            result = (p,power,wave,constant)
    return result


p,power,_,_ = fit([])
print(f"Best period {p} days, weighted R squared {power:.6f}")
assert p==1454 and .837 < power < .839
print("Shorter alternative from extended scan", read("periods")[0]["peak_days"], "days")
groups = [[]]
for i in all_rows:
    if i and t[i]-t[i-1]>75:
        groups.append([])
    groups[-1].append(i)
wins = 0
for group,r in zip(groups,read("holdouts")):
    p,_,wave,constant = fit(group)
    assert p==float(r["fitted_period_days"])
    assert abs(wave-float(r["wave_error"]))<.001 and abs(constant-float(r["constant_error"]))<.001
    wins += wave<constant
print("Wave beats constant on withheld intervals",wins,"of",len(groups))
assert wins==14 and len(groups)==16
for r in read("forecasts"):
    year = r["train_through"]
    p,_,wave,constant = fit([i for i in all_rows if s[i]["date"][:4]>year])
    print(f"Through {year}, {p} days, later weighted errors {wave:.2f} vs constant {constant:.2f}")

# WISE tests the fixed phase, using both bands. Ranks use absolute
# fitted scales at comparison locations. Visits overlap between tests.
print("WISE exposures",sum(int(r["frames"]) for r in read("wise")))
for r in read("omissions"):
    if r["omitted_date"] in ("none","2021-12-28"):
        print(r["visits"], "omit", r["omitted_date"], "as large",
              r["absolute_scale_at_least_as_large"], "of",r["controls"])

# Each column A through F is a trial position. Rows reuse the same data.
trials = read("locations")
assert len(trials)==128 and all(float(r["A"])>float(r["B"]) for r in trials)
print("Free daily fits favor A over B in",len(trials),"tests. A leads all six in",
      sum(max("ABCDEF",key=lambda k:float(r[k]))=="A" for r in trials))
for sample in ("full","old","late"):
    group = [r for r in read("alignments") if r["fit"]=="cross" and r["sample"]==sample]
    assert len(group)==16
    winners = [min("ABCDEF",key=lambda k:float(r[k])) for r in group]
    print("Alignment test",sample,{k:winners.count(k) for k in "ABCDEF" if k in winners})

# Revised F position and empirical stellar profiles.
prof = read("profiles")
for code,site in (("200","B"),("335","A"),("405","A"),("444","A")):
    rows = sorted([r for r in prof if r["band"]==code and r["donor"]=="-1"], key=lambda r:r["epoch"])
    first,last = rows
    drop = {s:float(first[s])-float(last[s]) for s in "ABCDEF"}
    assert max(drop,key=drop.get)==site
    print(code, "largest loss",site,round(drop[site],3))
for r in read("spitzer_models"):
    assert abs(float(r["score"])/float(r["free"])-float(r["fraction"])) < 1e-6
    if r["mode"]=="best":
        print(r["case"],"period in days",r["P"],"extrapolated loss",round(float(r["predict"]),2))

from collections import defaultdict
from math import sqrt
groups = defaultdict(list)
for r in read("third"):
    key = tuple(r[s] for s in "tie kind width rad degree mask drift".split())
    groups[key].append((float(r["mjd"]),float(r["A"])))
assert len(groups)==216
def tolerance(visits,period):
    (t0,t1,t2),(y0,y1,y2) = zip(*sorted(visits))
    L = [sqrt(y)*abs(sin(pi*dt/period)) for y,dt in [(y0,t2-t1),(y1,t2-t0),(y2,t1-t0)]]
    a,b=max(L),sum(L)-max(L)
    return max(0,(a*a-b*b)/(a*a+b*b))
for period in (165.379175,214.598334,1429.6):
    trial = [tolerance(s,period) for s in groups.values()]
    if period==165.379175:
        assert min(trial)>.154 and max(trial)<.203
    print("Trial period",period,"fractional adjustments",round(min(trial),4),round(max(trial),4))
from statistics import mean
miri=read("early_miri")
def average(wave,first):
    return mean(float(r["flux_uJy"]) for r in miri if float(r["wave_um"])==wave and (float(r["MJD"])<59800)==first)
d7 = average(7.7,True)-average(7.7,False)
d11 = average(11.3,True)-average(11.3,False)
s = next(r for r in read("spectrum") if r["which"]=="both" and r["lo"]=="150")
limit = float(s["a"])*d7+float(s["b"])*d11
assert abs(limit-float(s["mixture"]))<1e-5
assert abs(average(10,True)-float(s["bright10"]))<1e-5
print("11.3 microns",round(average(11.3,True),2),"to",round(average(11.3,False),2))
print("10 micron observed",round(average(10,True),2),"grey mixture minimum",round(limit,2))
