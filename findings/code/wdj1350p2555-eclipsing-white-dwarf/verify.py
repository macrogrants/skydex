"""Recomputes the counts quoted for WDJ135057.39+255554.50. Standard library only.
ztf_points.csv: ZTF DR23, flux relative to the band median. atlas_points.csv: the star's brightness as we measured it on public ATLAS images, in microjansky.
atlas_official_points.csv: ATLAS's own forced photometry of the star on difference images (a deviation from a reference image), every filter, all orbital phases; usable exposures only.
ztf_image_points.csv: the star's brightness as we measured it on ZTF's own images, near predicted eclipses, at a control time a quarter of an orbit away, and elsewhere (normal level).
All use the period and mid-eclipse time found in the ZTF data alone; ATLAS played no part in them. Times are BJD_TDB at mid-exposure."""
import csv, math, random
from pathlib import Path
from statistics import median, pstdev
P, T0, HALF = 0.07326549138358252, 2459329.844352774, 1.0      # days, BJD_TDB; half the search window in minutes
END = 2460533.7                                               # last ZTF exposure that was searched
H = Path(__file__).parent; read = lambda n: list(csv.DictReader((H/n).open()))


def load(name, flux, key=lambda r: ""):
    rows = read(name)
    for r in rows:
        x = (float(r["bjd_tdb_mid"])-T0)/P; r["cycle"] = round(x); r["min"] = (x-r["cycle"])*P*1440; r["f"] = float(r[flux]); r["star"] = key(r); r["night"] = math.floor(float(r["bjd_tdb_mid"])-.2)
    for k in {(r["star"], r["band"]) for r in rows}:
        q = [r for r in rows if (r["star"], r["band"]) == k]; far = [r["f"] for r in q if abs(r["min"]) > 4]; m = median(far); s = 1.4826*median(abs(v-m) for v in far)/m
        for r in q: r["y"] = r["f"]/m-1; r["s"] = s; r["normal"] = m; r["level"] = 1.2533*s/math.sqrt(len(far))      # error of the normal level, a median
    return rows


def true_error(rows, half=1.0, n=2000, chosen=None):
    """Error of the weighted mean: spread of the same mean over 2,000 random sets of exposures away from eclipse, same number per filter."""
    rng = random.Random(1); I = chosen or [r for r in rows if abs(r["min"]) < half]; far = {b: [r for r in rows if r["band"] == b and abs(r["min"]) > 4] for b in {r["band"] for r in I}}; out = []
    for _ in range(n):
        q = [r for b in sorted(far) for r in rng.sample(far[b], sum(x["band"] == b for x in I))]; out.append(sum(r["y"]/r["s"]**2 for r in q)/sum(1/r["s"]**2 for r in q))
    return pstdev(out)


def report(rows, name, half=HALF):
    I, A = [r for r in rows if abs(r["min"]) < half], [r for r in rows if abs(r["min"]) > 4]
    w = sum(1/r["s"]**2 for r in I); d = -sum(r["y"]/r["s"]**2 for r in I)/w; faint = lambda q: sum(r["y"] < -2*r["s"] for r in q)
    print(f"{name}: {len(I)} exposures within {half} min of mid-eclipse, {len({r['cycle'] for r in I})} eclipses, {len({r['night'] for r in I})} nights; "
          f"{sum(r['y'] < 0 for r in I)} below normal, {faint(I)} faint by more than twice the scatter (away from eclipse {faint(A)} of {len(A)}, {100*faint(A)/len(A):.1f}%); mean dip {100*d:.1f} +- {100*true_error(rows, half):.1f}%")
    return I


def time_bins(rows, edges=(-6, -4.5, -3, -1.5, -.8, -.6, -.4, -.2, 0, .2, .4, .6, .8, 1.5, 3, 4.5, 6)):
    """Average light per time bin, all filters together: [minutes, light, error, exposures]. Bins with fewer than 3 exposures are left out."""
    out = []
    for lo, hi in zip(edges, edges[1:]):
        q = [r for r in rows if lo <= r["min"] < hi]; w = sum(1/r["s"]**2 for r in q)
        if len(q) >= 3: out.append((sum(r["min"] for r in q)/len(q), 1+sum(r["y"]/r["s"]**2 for r in q)/w, true_error(rows, chosen=q), len(q)))
    return out


def official(own):
    """ATLAS's own forced photometry: drop against its own level away from eclipse, as a share of the normal level we measured in the same filter."""
    R = read("atlas_official_points.csv"); normal = {r["band"]: r["normal"] for r in own}; mine = {r["exposure_id"] for r in own}
    for r in R: x = (float(r["bjd_tdb_mid"])-T0)/P; r["cycle"] = round(x); r["min"] = (x-r["cycle"])*P*1440; r["f"], r["e"] = float(r["flux_difference_ujy"]), float(r["err_ujy"]); r["night"] = math.floor(float(r["bjd_tdb_mid"])-.2)
    for b in normal:
        q = [r for r in R if r["band"] == b]; far = [r["f"] for r in q if abs(r["min"]) > 4]; m = median(far); s = 1.4826*median(abs(x-m) for x in far)/normal[b]
        for r in q: r["y"], r["s"] = (r["f"]-m)/normal[b], s
    I = report(R, "ATLAS's own forced photometry"); print(f"   {sum(r['exposure_id'] in mine for r in I)} of these {len(I)} exposures are also in our own ATLAS photometry; scatter " + ", ".join(f"{b} {100*next(r['s'] for r in R if r['band'] == b):.1f}%" for b in "co"))
    half = [r for r in R if abs(abs(r["min"])-P*720) < HALF]; w = sum(1/r["s"]**2 for r in half); print(f"   half an orbit away: {len(half)} exposures, mean dip {-100*sum(r['y']/r['s']**2 for r in half)/w:.1f} +- {100*true_error(R, chosen=half):.1f}%"); return R


def per_visit(rows, name, box=1.9906):
    """Median drop per ATLAS visit in units of the noise. One exposure per visit, within 0.4 of the search window (box, minutes) of mid-eclipse, against exposures of the same filter
    and the same two-year stretch at least one window from the eclipse and from the point half an orbit later. Noise = their scatter, or the exposure's own error if larger."""
    inside = lambda r: abs(r["min"]) <= .4*box; away = lambda r: abs(r["min"]) >= box and abs(abs(r["min"])-P*720) >= box; visits, last = [], -1e9
    for r in sorted(rows, key=lambda r: float(r["bjd_tdb_mid"])):
        t = float(r["bjd_tdb_mid"])
        if t-last > 1/24: visits.append([])
        last = t; visits[-1].append(r)
    kept = [min(q, key=lambda r: (abs(r["min"]) if inside(r) else box, float(r["bjd_tdb_mid"]))) for q in ([r for r in x if inside(r) or away(r)] for x in visits) if q]; z = []; group = lambda r: (r["band"], math.floor((float(r["bjd_tdb_mid"])-2457000)/730))
    for g in {group(r) for r in kept}:
        ref = [r for r in kept if group(r) == g and away(r)]
        if len(ref) < 4: continue
        m = median(r["f"] for r in ref); s = max(1.4826*median(abs(r["f"]-m) for r in ref), median(float(r["err_ujy"]) for r in ref)); z += [(m-r["f"])/max(s, float(r["err_ujy"])) for r in kept if group(r) == g and inside(r)]
    print(f"   {name}: median drop per visit {median(z):.2f} times the noise ({len(z)} visits, {sum(x >= 2 for x in z)} of them at least 2)")


def ztf_images():
    """Faint = below the normal level of its filter by at least twice the noise (scatter of the normal level, or the exposure's own error if that is larger)."""
    R = read("ztf_image_points.csv"); U = [r for r in R if r["used"] == "1"]; base = {}
    for r in U: r["f"], r["e"] = float(r["flux_ujy"]), float(r["error_ujy"])
    for b in {r["filter"] for r in U}: q = [r for r in U if r["filter"] == b and "normal" in r["group"]]; m = median(r["f"] for r in q); base[b] = m, max(1.4826*median(abs(r["f"]-m) for r in q), median(r["e"] for r in q))
    print("our photometry on ZTF images, normal level: "+", ".join(f"{b} {base[b][0]:.0f} uJy, noise {base[b][1]:.1f}" for b in sorted(base)))
    for g, t in (("eclipse", "during predicted eclipses"), ("control", "at the control time")):
        q = [r for r in U if g in r["group"].split("+")]; x = [r["f"]/base[r["filter"]][0] for r in q]; low = sum(base[r["filter"]][0]-r["f"] >= 2*max(base[r["filter"]][1], r["e"]) for r in q); m = sum(x)/len(x)
        print(f"  {t}: faint in {low} of {len(q)} usable exposures ({sum(g in r['group'].split('+') for r in R)} looked at), mean light {100*m:.1f} +- {100*math.sqrt(sum((v-m)**2 for v in x)/(len(x)-1)/len(x)):.1f}%")


if __name__ == "__main__":
    Z, A = load("ztf_points.csv", "relative_flux"), load("atlas_points.csv", "flux_ujy")
    print(f"period {P*24:.6f} h = {P*1440:.3f} min; ZTF {len(Z)} exposures, ATLAS {len(A)}")
    for rows, name, bands in ((Z, "ZTF", "gri"), (A, "ATLAS", "co")):
        print(f"{name} own normal level, its error, and scatter: " + ", ".join(f"{b} {r['normal']:.4g} +- {r['normal']*r['level']:.2g} ({100*r['s']:.1f}%)" for b in bands for r in [next(q for q in rows if q['band'] == b)]))
        report(rows, name); report(rows, name, .5)
        for b in bands: report([r for r in rows if r["band"] == b], f"  {name} {b}")
        for o, n in ((0, "even"), (1, "odd")): report([r for r in rows if r["cycle"] % 2 == o], f"  {name} {n} cycles", .5)
    report([r for r in A if float(r["bjd_tdb_mid"]) > END], "ATLAS after the searched ZTF data end")
    report([r for r in A if float(r["bjd_tdb_mid"]) < min(float(q["bjd_tdb_mid"]) for q in Z)], "ATLAS before the ZTF data begin")
    print("ATLAS sites:", {s: sum(r["site"] == s for r in A) for s in sorted({r["site"] for r in A})}, "in eclipse:", {s: sum(r["site"] == s and abs(r["min"]) < HALF for r in A) for s in sorted({r["site"] for r in A})})
    half = [r for r in Z if abs(abs(r["min"])-P*720) < .7]; w = sum(1/r["s"]**2 for r in half); print(f"half an orbit away from the eclipse, ZTF: {len(half)} exposures within 0.7 min, mean dip {-100*sum(r['y']/r['s']**2 for r in half)/w:.1f} +- {100*true_error(Z, chosen=half):.1f}%")
    for f in (.25, .5, .75): q = [r for r in Z if abs(r["min"] % (P*1440)-f*P*1440) < HALF]; w = sum(1/r["s"]**2 for r in q); print(f"ZTF at phase {f}: {len(q)} exposures within {HALF} min, mean dip {-100*sum(r['y']/r['s']**2 for r in q)/w:.1f} +- {100*true_error(Z, chosen=q):.1f}%")
    for b in "gr":                                              # smooth brightening opposite the eclipse, detections more than 2 min from it
        q = [r for r in Z if r["band"] == b and abs(r["min"]) > 2 and abs(r["y"]) < 4*r["s"]]; c = [math.cos(2*math.pi*r["min"]/(P*1440)) for r in q]; m, y = sum(c)/len(c), sum(r["y"] for r in q)/len(q); v = sum((x-m)**2 for x in c)
        a = sum((x-m)*(r["y"]-y) for x, r in zip(c, q))/v; e = math.sqrt(sum((r["y"]-y-a*(x-m))**2 for x, r in zip(c, q))/(len(q)-2)/v); print(f"brighter opposite the eclipse than near it, ZTF {b}: {-200*a:.2f} +- {200*e:.2f}% of the light")
    print("ATLAS in time bins, as plotted: "+", ".join(f"{m:+.2f} min {y:.3f} +- {e:.3f} ({n})" for m, y, e, n in time_bins(A)))
    R = official(A); per_visit(R, "ATLAS's own forced photometry"); per_visit(A, "our ATLAS photometry")
    ztf_images()
    C = load("atlas_comparison_points.csv", "flux_ujy", lambda r: r["gaia_dr3"])
    for g in sorted({r["star"] for r in C}): report([r for r in C if r["star"] == g], f"comparison star {g}")
    print("light above a lone white dwarf fitted to Pan-STARRS g and r (13,450 K), and what an M9 dwarf would add:")
    for r in read("colour_check.csv"): print(f"  {r['band']:6s}{100*float(r['excess_fraction']):+.0f} +- {100*float(r['excess_error']):.0f}%" + (f"   M9 {100*float(r['excess_from_an_M9_dwarf']):.0f}%" if r["excess_from_an_M9_dwarf"] else ""))
