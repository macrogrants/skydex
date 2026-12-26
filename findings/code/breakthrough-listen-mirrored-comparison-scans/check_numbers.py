# Recomputes the numbers quoted in the entry from the csv files beside this script. Standard library only.
import bisect, csv, itertools, statistics as st
from math import comb

def load(name):
    with open(name) as f:
        return list(csv.DictReader(f))

sets = load("sets.csv")
for s in sets:
    s["n"], s["flag"] = int(s["events_only_on_star"]), int(s["flagged_for_follow_up"])
    s["mjd"], s["dec"] = float(s["start_mjd"]), float(s["star_dec_deg"])
    s["sep"] = [float(s[f"comparison{i}_deg"]) for i in (1, 2, 3)]
by = {}
for s in sets:
    by.setdefault(s["class"], []).append(s)

print("complete L-band sets:", len(sets), " events in them:", sum(s["n"] for s in sets))
for k, v in by.items():
    n = [s["n"] for s in v]
    print(f"{k:32s} {len(v):4d} sets  events per set: median {st.median(n):g}  mean {st.mean(n):.1f}  max {max(n)}  total {sum(n)}")

seven = by["all_comparisons_mirrored"]
ordinary = by["ordinary"]
print("\nthe seven sets")
for s in seven:
    print(f"  {s['star']:10s} {s['mjd']:.4f}  comparison scans {s['sep']} deg away  {s['n']} events, {s['flag']} flagged")
seps = [x for s in seven for x in s["sep"]]
print("  distance range:", min(seps), "to", max(seps), "deg")
near = [s for s in ordinary if 57507.5 < s["mjd"] < 57531 and -20 < s["dec"] < -5]
print("ordinary sets of the same weeks, star at Dec -20 to -5:", len(near), "median", st.median(s["n"] for s in near), "max", max(s["n"] for s in near))
for t in (9, 19):
    print(f"ordinary sets with {t} or more events: {100 * sum(s['n'] >= t for s in ordinary) / len(ordinary):.1f} %")
a = [s["n"] for s in seven]
pool = a + [s["n"] for s in near]
hits = sum(sum(c) >= sum(a) for c in itertools.combinations(pool, 7))
print(f"ways to pick 7 of these {len(pool)} southern sets that hold as many events: {hits} of {comb(len(pool), 7)} ({hits / comb(len(pool), 7):.5f})")

flags = load("flagged_events.csv")
print("\nL-band events the survey marked 'Requires follow up':", len(flags), "in", sum(s["flag"] > 0 for s in sets), "sets")
print("  in the seven sets:", sum(s["flag"] for s in seven), "events, in", sum(s["flag"] > 0 for s in seven), "of 7 sets; other sets with one:", sum(s["flag"] > 0 for s in sets) - sum(s["flag"] > 0 for s in seven), "of", len(sets) - 7)
print("  of those in the seven sets, not closed as local by Cold Case SETI:", [(f["star"], f["freq_mhz"]) for f in flags if f["class_of_set"] == "all_comparisons_mirrored" and f["cold_case_seti_result"] == "not explained"])

ev = load("events.csv")
f7 = [float(e["freq_mhz"]) for e in ev if e["in_the_seven_sets"] == "yes"]
fo = [float(e["freq_mhz"]) for e in ev if e["in_the_seven_sets"] == "no"]
lab = lambda k: sum(e["survey_label"] == "Requires follow up" for e in ev if k in ("all", e["in_the_seven_sets"]))
print("  counted again from the label column of the survey's own release (events.csv):", lab("yes"), "of", lab("all"))
print("\nevents in the seven sets:", len(f7), " all other events:", len(fo))
for lo, hi in ((1400, 1427), (1427, 1525), (1525, 1610), (1610, 1660), (1670, 1710)):
    a, b = (sum(lo <= x < hi for x in f) for f in (f7, fo))
    print(f"  {lo}-{hi} MHz: seven sets {a} ({100 * a / len(f7):.0f} %), other sets {b} ({100 * b / len(fo):.0f} %)")
names = {s["star"].upper() for s in seven}
outside = sorted((float(e["freq_mhz"]), e["star"]) for e in ev if e["star"] not in names)
freqs = [x[0] for x in outside]
def recurs(x, star):  # same frequency within 2 kHz toward another star outside the seven
    return any(outside[i][1] != star for i in range(bisect.bisect(freqs, x - .002), bisect.bisect_left(freqs, x + .002)))
for k, lab in (("yes", "seven sets"), ("no", "other sets")):
    r = [recurs(float(e["freq_mhz"]), e["star"]) for e in ev if e["in_the_seven_sets"] == k]
    print(f"  same frequency within 2 kHz toward another star outside the seven, {lab}: {100 * sum(r) / len(r):.0f} %")
print("  the four events of Figure 7 of Price et al. 2020:")
for star, x in (("HIP54677", 1435.942708), ("HIP54677", 1439.067720), ("HIP100064", 1595.877668), ("HIP1444", 1449.984751)):
    hit = [e for e in ev if e["star"] == star and abs(float(e["freq_mhz"]) - x) < 1e-5]
    lab = any(q["star"] == star and abs(float(q["freq_mhz"]) - x) < 1e-5 for q in flags)
    print(f"    {star} {x} MHz: in the seven sets: {[e['in_the_seven_sets'] for e in hit]}, among the 32 flagged: {'yes' if lab else 'no'}")

scans = load("scans_7_sets.csv")
print("\nhydrogen line")
for role in ("star", "comparison"):
    v = [s for s in scans if s["role"] == role]
    use = [s for s in v if float(s["difference_between_the_two_places"]) > .1]
    ok = sum((float(s["misfit_at_mirror_place_K"]) < float(s["misfit_at_star_K"])) == (role == "comparison") for s in use)
    print(f"  {role} scans: {len(v)}, usable (the two places differ by more than 10 %): {len(use)}, of which {ok} fit {'the star' if role == 'star' else 'the mirror place'} better; not usable: {sorted({s['scan_label'] for s in v if s not in use})}")
step = lambda s: float(s["mean_step_between_scan_starts_s"])
days = {int(s["mjd"]) for s in seven}
same = [step(s) for s in ordinary if int(s["mjd"]) in days]
print(f"mean step between scan starts, by set: seven sets {min(map(step, seven)):.0f} to {max(map(step, seven)):.0f} s; {len(same)} ordinary sets of the same days {min(same):.0f} to {max(same):.0f} s")
single = [float(s["seconds_since_previous_scan_start"]) for s in scans if s["seconds_since_previous_scan_start"]]
print(f"  single steps in the seven sets: {min(single):.0f} to {max(single):.0f} s")
high = [s for s in ordinary if s["n"] >= 19]
print("ordinary sets with 19 or more events:", len(high), "maximum", max(s["n"] for s in high), "; with all three comparison scans 5 to 13 degrees away:", [(s["star"], int(s["mjd"]), s["sep"], s["n"]) for s in high if min(s["sep"]) > 5])
print("stars in the 994 sets:", len({s["star"].upper() for s in sets}))
