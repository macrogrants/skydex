"""COSMOS wide channel (rule 4): motions that break the 1.0" default radius. Roman point-like orphans paired with ACS orphans
at 1.0"-8.0". The chance rate comes from the same orphan lists with the ACS list shifted by 20" in four directions.
Also lists Roman point-like orphans with NO ACS orphan nearby (ACS dropouts) for the record.
Outputs work/pm/cosmos/wide_pairs.csv, wide_control.txt, roman_orphans.parquet"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmcore import *
O = W + "/cosmos"
M = pd.read_parquet(O + "/roman_master.parquet"); F = pd.read_parquet(O + "/first_acs.parquet")
G = pd.read_csv(W + "/ext/gaia_cosmos.csv")
ra0, dec0 = M.ra0[0], M.dec0[0]
T = pd.read_parquet(O + "/pm_all.parquet")
cut = open(O + "/cutflow.txt").readline()
ox, oy = [float(v) / 1e3 for v in cut.split("(mas)")[1].split()]
Mr = M[M.nexp >= 2].reset_index(drop=True)
fx, fy = tan_project(F.ra.values, F.dec.values, ra0, dec0); fx = fx + ox; fy = fy + oy
ft = cKDTree(np.c_[fx, fy]); rt = cKDTree(np.c_[Mr.xi.values, Mr.eta.values])
used = roman_used(Mr)
pl = ((Mr.ext <= 0.5) & (Mr.sharp >= 0.5) & (Mr.sharp <= 1.1)).values
d1, _ = ft.query(np.c_[Mr.xi.values, Mr.eta.values])
ncov = np.array([len(l) for l in ft.query_ball_point(np.c_[Mr.xi.values, Mr.eta.values], 20.0)]) if False else None
# ACS coverage test: at least 10 ACS sources within 20"
cnt = ft.query_ball_point(np.c_[Mr.xi.values, Mr.eta.values][used & pl & (d1 > R_DEF)], 20.0, return_length=True)
ro = np.where(used & pl & (d1 > R_DEF))[0]
print("Roman point-like used objects: %d ; with no ACS source within 1.0\": %d ; of these inside ACS coverage: %d" % ((used & pl).sum(), len(ro), (cnt >= 10).sum()))
ro = ro[cnt >= 10]
# Gaia veto R4 and Roman neighbours R1 for the Roman orphans
dtg = decyear(np.nanmedian(Mr.mjd)) - 2016.0
gra = G.ra + np.nan_to_num(G.pmra) * dtg / 3.6e6 / np.cos(np.radians(G.dec)); gdec = G.dec + np.nan_to_num(G.pmdec) * dtg / 3.6e6
gx, gy = tan_project(gra, gdec, ra0, dec0)
RO = Mr.iloc[ro].copy()
RO["R4"] = gaia_veto(RO.xi.values, RO.eta.values, gx, gy, G.phot_g_mean_mag.values)
dd, _ = rt.query(np.c_[RO.xi.values, RO.eta.values], k=2); RO["r_nn"] = dd[:, 1]
RO["d_acs"] = d1[ro]
dg, ig = cKDTree(np.c_[gx, gy]).query(np.c_[RO.xi.values, RO.eta.values])
RO["gaia_sep"] = dg; RO["gaia_G"] = G.phot_g_mean_mag.values[ig]; RO["gaia_pm"] = np.hypot(G.pmra.values[ig], G.pmdec.values[ig]); RO["gaia_id"] = G.source_id.values[ig]
RO["rmag"] = np.where(np.isfinite(RO.mag_f158), RO.mag_f158, RO.mag_f062)
print("Roman orphans: R4 (bright-star vicinity) %d ; Roman neighbour within 1.5\" %d ; Gaia star itself within 0.5\" %d" % (RO.R4.sum(), (RO.r_nn < R_BLEND).sum(), (RO.gaia_sep < 0.5).sum()))
# ACS orphans
d2, _ = rt.query(np.c_[fx, fy])
frmed = np.nanmedian(T.flux_radius[T.gal & ~T.flagbad & (T.mag >= REF_MAG[0]) & (T.mag <= REF_MAG[1]) & (T.sep <= R_REF)])
ao = np.where((d2 > R_DEF) & F.star.values)[0]            # amendment A7: star-class partners only
# stellar locus F814W - F158 against F062 - F158 from clean default-channel stars (amendment A7)
k = T.star & T.pointlike & T.used & ~T.notie & ~T.E & ~T.R1 & ~T.R2a & ~T.R3 & ~T.R4 & ~T.R6 & ~T.R7 & np.isfinite(T.r_mag_f062) & np.isfinite(T.r_mag_f158) & (T.mag < 23) & (T.mag > 18.5)
c1 = (T.r_mag_f062 - T.r_mag_f158)[k].values; c2 = (T.mag - T.r_mag_f158)[k].values
lb = np.arange(-0.25, 3.76, 0.25); LC = []; LV = []
for lo, hi in zip(lb[:-1], lb[1:]):
    m = (c1 >= lo) & (c1 < hi)
    if m.sum() >= 8: LC.append(0.5 * (lo + hi)); LV.append(np.median(c2[m]))
LC = np.array(LC); LV = np.array(LV)
pd.DataFrame(dict(f062_f158=LC, f814_f158=LV)).to_csv(O + "/stellar_locus.csv", index=False)
RO = RO[~RO.R4 & (RO.r_nn >= R_BLEND)].reset_index(drop=True)
print("Roman orphans after R4 and neighbour exclusion: %d" % len(RO))
print("ACS orphans (star class, or compact and fainter than 24.5; no Roman object within 1.0\"): %d (star class %d)" % (len(ao), F.star.values[ao].sum()))
ax, ay = fx[ao], fy[ao]


def pair(ax, ay):
    at = cKDTree(np.c_[ax, ay]); rot = cKDTree(np.c_[RO.xi.values, RO.eta.values])
    nb = at.query_ball_point(np.c_[RO.xi.values, RO.eta.values], R_WIDE)
    out = []
    for k, l in enumerate(nb):
        if len(l) != 1: continue
        j = l[0]
        if len(rot.query_ball_point([ax[j], ay[j]], R_WIDE)) != 1: continue
        sep = np.hypot(ax[j] - RO.xi.values[k], ay[j] - RO.eta.values[k])
        if sep < R_DEF: continue
        m1 = F.mag.values[ao[j]]; h = RO.mag_f158.values[k]; r = RO.mag_f062.values[k]
        if np.isfinite(h) and np.isfinite(r):
            slope = (LV[-1] - LV[-2]) / (LC[-1] - LC[-2])
            pred = h + np.interp(r - h, LC, LV) + max(r - h - LC[-1], 0) * slope
            okc = abs(m1 - pred) <= 0.5
        elif np.isfinite(h): okc = 0.3 <= m1 - h <= 6
        else: okc = -1 <= r - m1 <= 1.5
        if not okc: continue
        out.append((k, j, sep))
    return out


real = pair(ax, ay)
ctrl = {}
for nm, (sx, sy) in dict(E=(20, 0), W=(-20, 0), N=(0, 20), S=(0, -20), NE=(14, 14), SW=(-14, -14)).items():
    ctrl[nm] = pair(ax + sx, ay + sy)
with open(O + "/wide_control.txt", "w") as f:
    def stats(lst):
        k = np.array([a[0] for a in lst], int)
        if len(k) == 0: return "0"
        sp = np.array([a[2] for a in lst])
        return "%d (separation 1-2\": %d; 2-4\": %d; 4-8\": %d)" % (len(lst), (sp < 2).sum(), ((sp >= 2) & (sp < 4)).sum(), (sp >= 4).sum())
    f.write("REAL wide pairings: %s\n" % stats(real))
    for nm, l in ctrl.items(): f.write("CONTROL shift %s: %s\n" % (nm, stats(l)))
print(open(O + "/wide_control.txt").read())
rows = []
for k, j, sep in real:
    r = RO.iloc[k]; a = F.iloc[ao[j]]
    base = (r.mjd - a.mjd) / 365.25
    rows.append(dict(rid=r.rid, ra=r.ra, dec=r.dec, a_fid=a.fid, a_ra=a.ra, a_dec=a.dec, sep=sep, base_yr=base, pm=1e3 * sep / base,
                     pmx=1e3 * (r.xi - ax[j]) / base, pmy=1e3 * (r.eta - ay[j]) / base, F814W=a.mag, a_star=a.star, a_flags=a["flags"], a_flux_radius=a.flux_radius,
                     mag_f158=r.mag_f158, mag_f062=r.mag_f062, nexp=r.nexp, nep=r.nep, sharp=r.sharp, ext=r.ext, R4=r.R4, r_nn=r.r_nn,
                     gaia_sep=r.gaia_sep, gaia_G=r.gaia_G, gaia_pm=r.gaia_pm, gaia_id=r.gaia_id))
P = pd.DataFrame(rows); P.to_csv(O + "/wide_pairs.csv", index=False)
RO.to_parquet(O + "/roman_orphans.parquet")
pd.DataFrame(dict(fid=F.fid.values[ao], x=ax, y=ay, mag=F.mag.values[ao], star=F.star.values[ao])).to_parquet(O + "/acs_orphans.parquet")
