"""Field B enlarged zero-motion control for the third-epoch tests. The galaxy control of the search has only 28 objects at
S >= 5. Here every galaxy-class object (Euclid point_like_prob <= 0.1), compact or not, that passes the same cleaning
rules as the stars (two Roman epochs, tie, R1, R3, R4, R6) and reaches S >= 5 at m1 20-23.5 is a false mover by
construction; a random 150 of them (fixed seed), excluding the 28 already tested, are written to sel_null.csv and then
run through 22_euclid_third_epoch.py and 32_decam_pixel_epoch.py with the tag _null.
usage: 34_euclid_null_control.py <name>   Output: work/pm/<name>/sel_null.csv"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmcore import *
name = sys.argv[1]; O = W + "/" + name
T = pd.read_parquet(O + "/pm_all.parquet").drop_duplicates("fid"); done = set(pd.read_csv(O + "/third_epoch.csv").fid)
c = T.gal & T.used & np.isfinite(T.ddx) & ~T.R1 & ~T.R3 & ~(T.R4 == True) & ~(T.R6 == True) & (T.mag >= 20) & (T.mag < 23.5) & ~T.fid.isin(done)
print("galaxy-class objects passing the cleaning rules at m1 20-23.5: %d; at S >= 5: %d (%.2f%%)" % (c.sum(), (c & (T.S >= 5)).sum(), 100 * (c & (T.S >= 5)).sum() / c.sum()))
s = T[c & (T.S >= 5)]; s = s.sample(min(150, len(s)), random_state=20261211)
print("sampled %d; m1 median %.2f; motion median %.0f mas/yr (range %.0f-%.0f)" % (len(s), s.mag.median(), s.pm.median(), s.pm.min(), s.pm.max()))
pd.DataFrame(dict(fid=s.fid.values, grp="galaxy, enlarged control")).to_csv(O + "/sel_null.csv", index=False)
