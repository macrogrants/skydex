"""Repeat the two local checks of 32_novelty.py (Skydex position index, proper-motion search lists) for the merged table,
after the index was refreshed (code/skydex/build_index.py --no-pull), so that every object is compared with the same,
latest index. usage: 32c_skydex_recheck.py <prefix> <positions.csv> [<positions.csv> ...]
Rewrites the columns skydex_index_10as and pm_search_lists_2as of <prefix>.csv and appends to <prefix>_controls.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from ucdlib import *
pref = sys.argv[1]; R = pd.read_csv(pref + ".csv"); C = pd.concat([pd.read_csv(f) for f in sys.argv[2:]], ignore_index=True).drop_duplicates("name").set_index("name")
P = pd.read_csv(ROOT + "/work/skydex_index/positions.csv"); ver = open(ROOT + "/work/skydex_index/VERSION.txt").read().split("\n")[0]; T7 = (58.1325, -49.183167)
pmf = [f for f in [ROOT + "/work/pm/edfs1062/candidates.csv", ROOT + "/skydex/pm/edfs-pm-batch/edfs_candidates.csv", ROOT + "/work/pm/edfs1062/final_for_known.csv"] if os.path.exists(f)]
PM = pd.concat([pd.read_csv(f).assign(src=os.path.basename(f)) for f in pmf], ignore_index=True) if pmf else pd.DataFrame(dict(ra=[], dec=[], src=[]))
for i, n in enumerate(R.name):
    c = C.loc[n]; s = sep_arcsec(P.ra_deg.values, P.dec_deg.values, c.ra, c.dec); k = np.where(s < 10)[0]
    R.loc[i, "skydex_index_10as"] = "; ".join("%s (%.1f\")" % (P.iloc[j].get("finding_id", P.iloc[j].iloc[0]), s[j]) for j in k[:5]) if len(k) else "none"
    if len(PM):
        s = sep_arcsec(PM.ra.values, PM.dec.values, c.ra, c.dec); k = np.where(s < 2)[0]
        R.loc[i, "pm_search_lists_2as"] = "; ".join("%s in %s (%.2f\")" % (PM.name.values[j] if "name" in PM else j, PM.src.values[j], s[j]) for j in k) if len(k) else "none"
R.to_csv(pref + ".csv", index=False)
line = "LOCAL CHECKS REPEATED %s UTC for all %d objects: Skydex index: %s; %d positions; nearest indexed position to the T7 dwarf: %.1f arcsec; objects with an indexed position within 10 arcsec: %d, within 2 arcsec: %d; proper-motion search lists: %s (%d rows), matches within 2 arcsec: %d" % (
    time.strftime("%Y-%m-%d %H:%M", time.gmtime()), len(R), ver, len(P), np.nanmin(sep_arcsec(P.ra_deg.values, P.dec_deg.values, T7[0], T7[1])), int((R.skydex_index_10as != "none").sum()),
    int(sum(any(float(x.split("(")[-1].split('"')[0]) <= 2.0 for x in v.split("; ")) for v in R.skydex_index_10as if v != "none")), ", ".join(os.path.basename(f) for f in pmf), len(PM), int((R.pm_search_lists_2as != "none").sum()))
open(pref + "_controls.txt", "a").write(line + "\n"); print(line)
