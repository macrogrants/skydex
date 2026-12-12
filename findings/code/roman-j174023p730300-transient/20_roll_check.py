"""Is a multi-epoch flux change tied to the telescope roll angle (diffraction spikes / scattered light of a nearby bright star
rotating over the position) rather than to time?  For each position and filter: epochs grouped into blocks of constant roll
(within 3 deg); chi2 of the epoch fluxes about their block means (within-block evolution, cannot be caused by roll) and of the
block means about the overall mean; nearest Gaia star brighter than G = 16 and its distance.
usage: 20_roll_check.py <multiepoch.csv> <field> <out.csv> <tag> [<tag> ...]"""
import sys, os, numpy as np, pandas as pd
m = pd.read_csv(sys.argv[1]); field = sys.argv[2]; out = sys.argv[3]; tags = sys.argv[4:]
G = pd.read_csv("work/transients2/%s/gaia.csv" % field); gm = G["gmag"]; G = G[gm < 16]; gm = gm[gm < 16]
F = pd.concat([pd.read_csv("work/transients2/cls/%s/forced.csv" % t, low_memory=False) for t in tags]); rows = []
for r in m.itertuples():
    d = dict(id=r.id); cd = np.cos(np.radians(r.dec)); s = np.hypot((G.ra - r.ra) * cd, G.dec - r.dec) * 3600; j = s.values.argmin()
    d["gaia_sep"] = round(float(s.values[j]), 1); d["gaia_G"] = round(float(gm.values[j]), 1); d["n_gaia60"] = int((s < 60).sum())
    f = F[F.id == r.id]
    for t in tags:
        p = "work/transients2/cls/%s/lc_%s.csv" % (t, r.id)
        if os.path.exists(p): l = pd.read_csv(p)
    for filt, g in l.groupby("filt"):
        g = g.sort_values("mjd"); g = g[np.isfinite(g.flux_nJy) & (g.err_nJy > 0)]
        if len(g) < 3: continue
        roll = f[f.filt == filt].groupby("epoch").roll.median().reindex(g.epoch).values; e = np.hypot(g.err_nJy.values, 0.02 * np.abs(g.flux_nJy.values)); fl = g.flux_nJy.values
        blk = np.zeros(len(g), int); k = 0
        for i in range(1, len(g)):
            if not abs(((roll[i] - roll[i - 1] + 180) % 360) - 180) < 3: k += 1
            blk[i] = k
        w = 1 / e ** 2; cw = 0.0; nw = 0; bm = []; be = []
        for b in np.unique(blk):
            q = blk == b; mu = (fl[q] * w[q]).sum() / w[q].sum(); cw += (((fl[q] - mu) / e[q]) ** 2).sum(); nw += q.sum() - 1; bm.append(mu); be.append(w[q].sum() ** -0.5)
        bm = np.array(bm); be = np.array(be); mu = (bm / be ** 2).sum() / (1 / be ** 2).sum()
        d["chi2_within_" + filt] = round(float(cw), 1); d["dof_within_" + filt] = int(nw); d["chi2_between_" + filt] = round(float((((bm - mu) / be) ** 2).sum()), 1); d["nblock_" + filt] = len(bm)
        d["blocks_" + filt] = " ".join("%.0f:%.0f" % (roll[blk == b][0], x) for b, x in zip(np.unique(blk), bm))
    rows.append(d)
o = pd.DataFrame(rows); o.to_csv(out, index=False); pd.set_option("display.width", 300); pd.set_option("display.max_colwidth", 70)
print(o[["id", "gaia_sep", "gaia_G", "n_gaia60", "chi2_within_f158", "dof_within_f158", "chi2_between_f158", "blocks_f158", "chi2_within_f184", "dof_within_f184", "blocks_f184"]].to_string(index=False))
