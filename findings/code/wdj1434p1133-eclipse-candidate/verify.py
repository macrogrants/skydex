"""Recomputes the counts quoted for WDJ143449.08+113322.38. Standard library only.
ztf_points.csv: ZTF DR23 detections (magnitude minus the band median) and usable exposures with no detection, whose 50% detection limit is at
least 0.5 mag below the star. atlas_points.csv: the star's brightness as we measured it on public ATLAS images, in microjansky.
ztf_image_points.csv: the star's brightness as we measured it on ZTF's own images, near predicted eclipses, at a control time, and elsewhere (normal level).
gaia_panstarrs_points.csv: every Gaia DR4 and Pan-STARRS epoch. Times are BJD_TDB at mid-exposure."""
import csv, math, random
from pathlib import Path
from statistics import median, pstdev
P, T0 = 0.057559084769070686, 2459374.7304376257          # found in the ZTF data alone; ATLAS played no part
P2, T2 = 0.0575590966, 2459374.730378                     # ZTF and ATLAS fitted together (fit_eclipse.py); used only for Gaia and Pan-STARRS; every other time, the alerts included, uses the ZTF-only values
CENTRE, WIDTH, END = -0.09, 2.27, 2460556.7               # ZTF-only fit: centre and width at half depth, minutes; last searched ZTF exposure
H = Path(__file__).parent; read = lambda n: list(csv.DictReader((H/n).open()))


def phase(rows, P=P, T=T0):
    for r in rows: x = (float(r["bjd_tdb_mid"])-T)/P; r["cycle"] = round(x); r["min"] = (x-r["cycle"])*P*1440; r["night"] = math.floor(float(r["bjd_tdb_mid"])-.2)
    return rows


def atlas(rows, key=lambda r: ""):
    for r in rows: r["f"], r["star"] = float(r["flux_ujy"]), key(r)
    for k in {(r["star"], r["band"]) for r in rows}:
        q = [r for r in rows if (r["star"], r["band"]) == k]; far = [r["f"] for r in q if abs(r["min"]) > 4]; m = median(far); s = 1.4826*median(abs(v-m) for v in far)/m
        for r in q: r["y"], r["s"], r["normal"], r["level"] = r["f"]/m-1, s, m, 1.2533*s/math.sqrt(len(far))
    return rows


def true_error(rows, half=1.0, n=2000, chosen=None):
    """Error of the weighted mean: spread of the same mean over 2,000 random sets of exposures away from eclipse, same number per filter."""
    rng = random.Random(1); I = chosen or [r for r in rows if abs(r["min"]) < half]; far = {b: [r for r in rows if r["band"] == b and abs(r["min"]) > 4] for b in {r["band"] for r in I}}; out = []
    for _ in range(n):
        q = [r for b in sorted(far) for r in rng.sample(far[b], sum(x["band"] == b for x in I))]; out.append(sum(r["y"]/r["s"]**2 for r in q)/sum(1/r["s"]**2 for r in q))
    return pstdev(out)


def level_error(I):
    """What the error of the normal level adds to the mean loss: per filter, with the weights of the mean."""
    w = sum(1/r["s"]**2 for r in I); return math.sqrt(sum((sum(1/r["s"]**2 for r in I if r["band"] == b)/w*next(r["level"] for r in I if r["band"] == b))**2 for b in {r["band"] for r in I}))


def report(rows, name, half=1.0):
    I, A = [r for r in rows if abs(r["min"]) < half], [r for r in rows if abs(r["min"]) > 4]; w = sum(1/r["s"]**2 for r in I); d = -sum(r["y"]/r["s"]**2 for r in I)/w
    half_ = lambda q: sum(r["y"] < -.5 for r in q)
    print(f"{name}: {len(I)} exposures within {half} min of mid-eclipse on {len({r['night'] for r in I})} nights ({len({r['cycle'] for r in I})} eclipses); below half the normal level {half_(I)} (away from eclipse {half_(A)} of {len(A)}, {100*half_(A)/len(A):.1f}%); mean light lost {100*d:.0f} +- {100*math.hypot(true_error(rows, half), level_error(I)):.0f}%")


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
    Z, A = phase(read("ztf_points.csv")), atlas(phase(read("atlas_points.csv"))); lost = lambda q: sum(r["kind"] == "missing" for r in q)
    I, F = [r for r in Z if abs(r["min"]-CENTRE) < WIDTH/2], [r for r in Z if abs(r["min"]) > 5]; gone = [r for r in I if r["kind"] == "missing"]; nights = {r["night"] for r in gone}
    print(f"period {P*24:.6f} h from ZTF, {P2*24:.8f} h with ATLAS")
    print(f"ZTF inside the eclipse: {lost(I)} of {len(I)} usable exposures missing; more than 5 min from it {lost(F)} of {len(F)} ({100*lost(F)/len(F):.1f}%); by filter " + ", ".join(f"{b} {lost([r for r in I if r['band'] == b])}/{sum(r['band'] == b for r in I)}" for b in "gri"))
    print(f"   {len({r['cycle'] for r in gone})} eclipses on {len(nights)} nights, even {sum(r['cycle'] % 2 == 0 for r in gone)}, odd {sum(r['cycle'] % 2 for r in gone)}; same nights, more than 3 min away: {lost([r for r in Z if r['night'] in nights and abs(r['min']) > 3])} of {sum(r['night'] in nights and abs(r['min']) > 3 for r in Z)} missing")
    h = [r for r in Z if abs(abs(r["min"])-P*720) < 1]; print(f"   half an orbit later: {lost(h)} of {len(h)} missing")
    for f in (.25, .5, .75): q = [r for r in Z if abs((r["min"]-CENTRE) % (P*1440)-f*P*1440) < WIDTH/2]; print(f"   ZTF at phase {f}: {lost(q)} of {len(q)} missing")
    print("ATLAS own normal level, its error, and scatter: " + ", ".join(f"{b} {r['normal']:.3g} +- {r['normal']*r['level']:.1g} microjansky ({100*r['s']:.0f}%)" for b in "co" for r in [next(q for q in A if q["band"] == b)]) + f"; {len(A)} exposures")
    report(A, "ATLAS"); report(A, "ATLAS", .65)
    for b in "co": report([r for r in A if r["band"] == b], f"  ATLAS {b}")
    for o, n in ((0, "even"), (1, "odd")): report([r for r in A if r["cycle"] % 2 == o], f"  ATLAS {n} cycles")
    late = [r for r in A if float(r["bjd_tdb_mid"]) > END]; report(late, "  ATLAS after the searched ZTF data end"); q = [r for r in late if abs(r["min"]) < 1]
    print(f"     its error is {100*math.hypot(true_error(late), level_error(q)):.0f}% with random sets from the later exposures and {100*math.hypot(true_error(A, chosen=q), level_error(q)):.0f}% with random sets from all exposures; the text gives 10%")
    inside = sorted(r["mjd_utc_start"] for r in A if abs(r["min"]) < 1); print("   first and last ATLAS exposure in eclipse, MJD:", inside[0], inside[-1], "; by site", {s: sum(r["site"] == s and abs(r["min"]) < 1 for r in A) for s in sorted({r["site"] for r in A})})
    if (H/"ztf_image_points.csv").exists(): ztf_images()
    C = atlas(phase(read("atlas_comparison_points.csv")), lambda r: r["gaia_dr3"])
    for g in sorted({r["star"] for r in C}): report([r for r in C if r["star"] == g], f"comparison star {g}")
    G = phase(read("gaia_panstarrs_points.csv"), P2, T2); print(f"Gaia DR4 and Pan-STARRS, {len(G)} epochs, those between first and last contact (1.68 min from mid-eclipse):")
    for r in G:
        if abs(r["min"]) < 1.68: print(f"   {r['survey']} {r['band']} at {r['min']:+.2f} min: {100*float(r['relative_flux']):.0f} +- {100*float(r['err']):.0f}% of normal, JD {r['bjd_tdb_mid']}")
    print("light above a lone white dwarf fitted to Pan-STARRS g and r (7,450 K):")
    for r in read("colour_check.csv"): print(f"   {r['band']:6s}{r['survey']:16s}{100*float(r['excess_fraction']):+.0f} +- {100*float(r['excess_error']):.0f}%" + (f", an M9 dwarf would add {100*float(r['excess_from_an_M9_dwarf']):.0f}%" if r["excess_from_an_M9_dwarf"] else ""))
    late = [r for r in read("ztf_alerts.csv") if r["after_searched_data"] == "1"]; x = [float(r["minutes_from_predicted_mid_eclipse"]) for r in late]; n = len({round((float(r["mjd_utc_start"])+2400000.5-T0)/P) for r in late}); print(f"ZTF alerts after the searched data: {len(late)} in {n} eclipses, all fadings: {all(r['sign'] == '-1' for r in late)}, largest offset from the ZTF-only prediction {max(map(abs, x)):.2f} min")
