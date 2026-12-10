"""D9 step 23: dropped-signal mining of the sector-96 run of the K/M-dwarf search (its flagged.csv, copied read-only from the batch
machine): detections that fail only rule P6 (out-of-transit shape) and are not on a common ephemeris. The sign-flipped control
count for this subset is NOT available (flagged.csv lists real-flux detections only), so no excess over control is claimed."""
import csv
F = list(csv.DictReader(open("grey_s96/flagged.csv"))); p6 = [r for r in F if r["pfail"] == "P6_shape" and int(r["n_common_ephemeris"]) < 2]
print(len(F), "detections;", len(p6), "fail only P6")
w = csv.DictWriter(open("d2_s96_p6only.csv", "w"), fieldnames=list(F[0])); w.writeheader(); w.writerows(p6)
for r in sorted(p6, key=lambda r: -float(r["snr"])): print(r["tic"], r["Tmag"][:5], "P=%.4f depth=%.2f ppt snr=%.1f sde=%.1f nep=%s shape=%.1f" % (float(r["P"]), 1e3 * float(r["depth"]), float(r["snr"]), float(r["sde"]), r["nep3"], float(r["shape"])))
