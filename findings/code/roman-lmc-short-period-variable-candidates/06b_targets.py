#!/usr/bin/env python
"""Step 6b: label the stars of the downloaded strips for 07_pixverify.py.
kind = cat:<class> (periodic catalogue star), copy (removed as the weaker of a same-frequency pair), dip (dip list,
tested as a dip elsewhere; here listed for stamps only), quiet (control: catalogue Z < 12; tested at the frequency of
a random catalogue star), skydex (the three catalogued stars around the published 15.17-min variable, tested at its
frequency).  Output: work/lmcvar/pix/targets.csv"""
import os, sys, glob
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
import vlib as V
PIX = os.path.join(V.W, "pix"); SEL = os.path.join(V.W, "sel"); S1 = os.path.join(V.W, "s1")
cat = pd.read_parquet(os.path.join(SEL, "catalogue_periodic.parquet")); C = pd.read_parquet(os.path.join(SEL, "cand_periodic.parquet"))
rng = np.random.default_rng(99); rows = []
for fn in sorted(glob.glob(os.path.join(PIX, "wfi??_c*.npz"))):
    det = os.path.basename(fn)[:5]; tag = os.path.basename(fn)[:-4]; z = np.load(fn); ts = set(z["tsid"].tolist()); n0 = len(rows)
    st = pd.read_parquet(os.path.join(S1, f"{det}_d1_stars.parquet"), columns=["sid", "Z", "f", "amp", "dipS", "mag", "sig"])
    c = cat[(cat.det == det) & cat.sid.isin(ts)]
    for _, r in c.iterrows(): rows.append(dict(det=det, sid=int(r.sid), kind="cat:" + r.cls, f=r.f_ref, amp=r.A1))
    cp = C[(C.det == det) & C.sid.isin(ts) & (C["copy"] | C.blend_flag) & ~C.sid.isin(c.sid)]
    for _, r in cp.iterrows(): rows.append(dict(det=det, sid=int(r.sid), kind="copy" if r["copy"] else "blend", f=r.f, amp=r.amp))
    done = set(c.sid) | set(cp.sid)
    q = st[st.sid.isin(ts) & ~st.sid.isin(done) & (st.Z < 12) & (st.dipS < 6)]
    fr = cat.f_ref.values[rng.integers(len(cat), size=len(q))]
    for (_, r), f in zip(q.iterrows(), fr): rows.append(dict(det=det, sid=int(r.sid), kind="quiet", f=f, amp=max(r.sig * 0.5, 1e-4)))
    if det == "wfi09":
        for s in (83696, 44978, 10917):
            if s in ts:
                rows = [x for x in rows if not (x["det"] == det and x["sid"] == s)]
                rows.append(dict(det=det, sid=s, kind="skydex", f=1440 / 15.17356, amp=float(st[st.sid == s].amp.iloc[0])))
    for x in rows[n0:]: x["strip"] = tag
T = pd.DataFrame(rows); T.to_csv(os.path.join(PIX, "targets.csv"), index=False)
print(T.groupby(["strip", "kind"]).size().unstack(fill_value=0).to_string())
