"""Known-check against the WDS summary (CDS is down, so the GSU copy): for every system, list WDS
entries whose precise coordinate lies within 10" of a member, and the distinct components they name."""
import os, re, pathlib
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

D = pathlib.Path(os.path.expanduser("~/data/star-multiples"))
PAT = re.compile(r"(\d{2})(\d{2})(\d{2}\.\d+)([+-])(\d{2})(\d{2})(\d{2}\.?\d*)\s*$")


def load():
    rows = []
    for ln in open(D / "cats/wds/wds.txt", errors="ignore"):
        m = PAT.search(ln)
        if not m or not re.match(r"\d{5}[+-]\d{4}", ln[:10]):
            continue
        h, mi, s, sg, d, dm, ds = m.groups()
        ra = 15 * (int(h) + int(mi) / 60 + float(s) / 3600)
        dec = (1 if sg == "+" else -1) * (int(d) + int(dm) / 60 + float(ds) / 3600)
        rows.append((ln[:10], ln[10:17].strip(), ln[17:22].strip(), ra, dec))
    return pd.DataFrame(rows, columns=["wds", "disc", "comp", "ra", "dec"])


def xyz(ra, dec):
    ra, dec = np.radians(ra), np.radians(dec)
    return np.c_[np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)]


def main():
    W = load(); print(len(W), "WDS rows")
    M = pd.read_parquet(D / "derived/members.parquet")
    tree = cKDTree(xyz(W.ra.values, W.dec.values))
    r = 2 * np.sin(np.radians(10 / 3600) / 2)
    out = {}
    for g, mm in M.groupby("grp"):
        hits = set()
        for i in tree.query_ball_point(xyz(mm.ra.values, mm.dec.values), r):
            hits.update(i)
        if hits:
            w = W.iloc[sorted(hits)]
            comps = set()
            for c in w.comp:
                comps.update(re.findall(r"[A-Z][a-z]?", c or "A"))
            out[g] = (";".join(sorted(set(w.wds))), len(w), len(comps), ",".join(sorted(set(w.disc))))
    S = pd.read_parquet(D / "derived/systems.parquet")
    S["wds"] = [out.get(g, ("", 0, 0, ""))[0] for g in S.index]
    S["wds_pairs"] = [out.get(g, ("", 0, 0, ""))[1] for g in S.index]
    S["wds_comps"] = [out.get(g, ("", 0, 0, ""))[2] for g in S.index]
    S.to_parquet(D / "derived/systems.parquet")
    t = S[(S.G_min < 13) & (S.robust_n >= 5)]
    print(t[["robust_n", "upper_n", "msc", "known", "wds", "wds_pairs", "wds_comps"]].to_string())


if __name__ == "__main__":
    main()
