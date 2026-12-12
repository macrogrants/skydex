"""Published infrared-excess assessments (WISE-based) of sample white dwarfs: Madurga Favieres et al. 2024 table 3 (FinalExcess) and Xu et al. 2020
tables 3 and 4 (Exs), matched by position (1 arcsec, Gaia-epoch coordinates). -> work/wd/known_excess_in_sample.csv"""
import sys; sys.path.insert(0, "code/wd")
from wdlib import *
import pandas as pd
def read_viz(f):
    out = []; L = open(f).read().split("\n"); i = 0; tab = ""
    while i < len(L):
        l = L[i]
        if l.startswith("#Name:"): tab = l.split(":", 1)[1].strip()
        if l and not l.startswith("#") and i + 2 < len(L) and L[i + 2].startswith("---"):
            hdr = l.split("\t"); k = i + 3; rows = []
            while k < len(L) and L[k].strip() and not L[k].startswith("#"): rows.append(L[k].split("\t")); k += 1
            if rows: out.append((tab, pd.DataFrame([r[:len(hdr)] + [""] * (len(hdr) - len(r)) for r in rows], columns=[h.strip() for h in hdr])))
            i = k
        else: i += 1
    return out
S = pd.read_csv(W + "/sample_parent.csv", low_memory=False); rows = []
pl = pd.read_parquet(W + "/plan.parquet"); pg = pl.groupby("iwd").prog.unique().map(lambda x: " ".join(map(str, sorted(x)))); fl = pl.groupby("iwd").filt.unique().map(lambda x: " ".join(sorted(x)))
for name, col in (("madurga2024", "FinalExcess"), ("xu2020", "Exs")):
    for tab, d in read_viz(W + "/ext/viz_%s.tsv" % name):
        if col not in d.columns: continue
        ra = pd.to_numeric(d.RA_ICRS, errors="coerce").values; dec = pd.to_numeric(d.DE_ICRS, errors="coerce").values
        for s in S.itertuples():
            m = np.abs(dec - s.DE_ICRS) < 0.001
            if not m.any(): continue
            sp = sep_arcsec(ra[m], dec[m], s.RA_ICRS, s.DE_ICRS); j = np.argmin(sp)
            if sp[j] < 1.0:
                r = d[m].iloc[j]; rows.append(dict(iwd=s.iwd, wd=s.WDJname, G=s.Gmag, list=tab, flag=r[col].strip(), chiW1=r["chiW1"].strip(), chiW2=r["chiW2"].strip(), sigmaW12=r["sigmaW12"].strip(), W1=r["W1mag"].strip(), W2=r["W2mag"].strip(), sep=float(sp[j]), progs=pg.get(s.iwd, ""), filts=fl.get(s.iwd, "")))
K = pd.DataFrame(rows); K.to_csv(W + "/known_excess_in_sample.csv", index=False); pd.set_option("display.width", 250); pd.set_option("display.max_rows", 300)
print(K.groupby(["list", "flag"]).size().to_string()); print(K[(K.flag != "No Excess") & (K.flag != "")].to_string())
