"""COSMOS products: proper-motion table of clean significant stars, white-dwarf-class table with rough distances and
tangential velocities, ultracool-class table, wide-channel table, and review figures.
Outputs in work/pm/cosmos/products/."""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmcore import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
O = W + "/cosmos"; PR = O + "/products"; os.makedirs(PR, exist_ok=True)
D = pd.read_parquet(O + "/verify_default.parquet"); P = pd.read_csv(O + "/verify_wide.csv"); N = pd.read_csv(O + "/noise_model.csv")
T = pd.read_parquet(O + "/pm_all.parquet"); S = pd.read_csv(O + "/simbad_field.csv")
M = pd.read_parquet(O + "/roman_master.parquet", columns=["ra0", "dec0"]); ra0, dec0 = M.ra0[0], M.dec0[0]


def jname(ra, dec):
    from astropy.coordinates import SkyCoord; import astropy.units as u
    c = SkyCoord(ra * u.deg, dec * u.deg)
    return ["J" + a.ra.to_string(unit=u.hour, sep="", precision=2, pad=True) + a.dec.to_string(sep="", precision=1, alwayssign=True, pad=True) for a in c]


# white-dwarf absolute magnitude (0.6 Msun hydrogen-atmosphere cooling sequence, approximate) against g-i (AB)
WD_GI = np.array([-0.45, -0.30, 0.0, 0.2, 0.47, 0.65, 0.9, 1.2, 1.5]); WD_MI = np.array([12.35, 12.6, 13.0, 13.3, 13.73, 13.95, 14.2, 14.5, 14.8])
# SIMBAD cross-identification at the predicted position
sx, sy = tan_project(S.ra, S.dec, ra0, dec0)


def simbad_id(rx, ry, pmx, pmy):
    out = []
    for x, y, a, b in zip(rx, ry, pmx, pmy):
        best = ""
        for ep in (2000.0, 2016.0):
            d = np.hypot(sx - (x - a * (2026.9 - ep) / 1e3), sy - (y - b * (2026.9 - ep) / 1e3))
            if d.min() < 1.0: best = "%s [%s]" % (S.main_id[d.argmin()], S.otype[d.argmin()])
        out.append(best)
    return out


D["name"] = jname(D.r_ra.values, D.r_dec.values)
D["gi"] = D.c20_hsc_g_mag_aper2 - D.c20_hsc_i_mag_aper2
D["simbad"] = simbad_id(D.rx.values, D.ry.values, D.pmx.values, D.pmy.values)
D["t_acs"] = decyear(D.mjd); D["t_roman"] = decyear(D.r_mjd)
D["c20_test"] = np.where(~D.c20_informative, "displacement < 0.3 arcsec: not informative", np.where(D.c20_on_track, "on track", np.where(D.c20_at_roman, "AT ROMAN POSITION: chance pairing", "no COSMOS2020 source")))
D["d_ms_pc"] = 10 ** ((D.mag - D.Mms + 5) / 5); D["vtan_ms"] = 4.74 * D.pm / 1e3 * D.d_ms_pc
cols = ["name", "r_ra", "r_dec", "t_roman", "a_ra", "a_dec", "t_acs", "base_yr", "pmx", "pmy", "pm", "pm_err", "S", "mag", "r_mag_f062", "r_mag_f158", "c814_158", "H", "cls_WD", "cls_FAST", "cls_UCD",
        "g_source_id", "g_phot_g_mean_mag", "g_pmra", "g_pmdec", "c20_test", "c20_f", "c20_perp", "c20_id", "c20_lp_type", "c20_hsc_g_mag_aper2", "c20_hsc_r_mag_aper2", "c20_hsc_i_mag_aper2", "c20_hsc_z_mag_aper2",
        "c20_uvista_y_mag_aper2", "c20_uvista_j_mag_aper2", "c20_uvista_h_mag_aper2", "c20_uvista_ks_mag_aper2", "c20_irac_ch1_mag", "c20_irac_ch2_mag", "d_ms_pc", "vtan_ms", "simbad", "r_nexp", "tie_n", "rid", "fid"]
ren = {"r_ra": "ra_roman", "r_dec": "dec_roman", "a_ra": "ra_acs", "a_dec": "dec_acs", "pmx": "pmra_cosdec", "pmy": "pmdec", "mag": "F814W", "r_mag_f062": "F062", "r_mag_f158": "F158", "c814_158": "F814W_F158",
       "H": "H_F814W", "g_source_id": "gaia_dr3", "g_phot_g_mean_mag": "gaia_G", "g_pmra": "gaia_pmra", "g_pmdec": "gaia_pmdec"}
bad = D.c20_at_roman
Dg = D[~bad].copy()
Dg[cols].rename(columns=ren).round(6).to_csv(PR + "/cosmos_pm_stars.csv", index=False)
print("clean significant stars: %d (%d removed as chance pairings by the COSMOS2020 test); without Gaia proper motion: %d" % (len(Dg), bad.sum(), Dg.g_pmra.isna().sum()))
# ---------- white-dwarf class ----------
Wd = Dg[Dg.cls_WD].copy()
Wd["M_wd"] = np.interp(Wd.gi.fillna(0.6), WD_GI, WD_MI)
Wd["d_wd_pc"] = 10 ** ((Wd.mag - Wd.M_wd + 5) / 5); Wd["vtan_wd"] = 4.74 * Wd.pm / 1e3 * Wd.d_wd_pc
# how robust is the class: tangential velocity if the object were instead a main-sequence star 1.5 mag below the solar sequence
Wd["vtan_subdwarf"] = Wd.vtan_ms / 2.0
Wd["tier"] = np.where((Wd.c814_158 < 0.3) | ((Wd.gi < 1.0) & (Wd.vtan_subdwarf > 1200)), "A", "B")
Wd[cols + ["gi", "M_wd", "d_wd_pc", "vtan_wd", "vtan_subdwarf", "tier"]].rename(columns=ren).round(6).sort_values("pm", ascending=False).to_csv(PR + "/cosmos_wd_class.csv", index=False)
txt = ["WHITE-DWARF CLASS (rule 7): %d; in Gaia DR3 with proper motion: %d; SIMBAD white dwarf or candidate: %d" % (len(Wd), Wd.g_pmra.notna().sum(), Wd.simbad.str.contains("WD").sum())]
txt.append("  tier A (F814W-F158 < 0.3, or a subdwarf would need > 1200 km/s): %d ; tier B (redder; a halo subdwarf with a few hundred km/s is not excluded): %d" % ((Wd.tier == "A").sum(), (Wd.tier == "B").sum()))
a = Wd[Wd.tier == "A"]
txt.append("  tier A: F814W %.1f-%.1f (median %.1f); motion %.1f-%.1f mas/yr (median %.1f); rough distance %.0f-%.0f pc (median %.0f); v_tan as a white dwarf: median %.0f km/s, > 200 km/s: %d" % (
    a.mag.min(), a.mag.max(), a.mag.median(), a.pm.min(), a.pm.max(), a.pm.median(), a.d_wd_pc.min(), a.d_wd_pc.max(), a.d_wd_pc.median(), a.vtan_wd.median(), (a.vtan_wd > 200).sum()))
txt.append("  COSMOS2020 track test for the class: on track %d, not informative %d, no COSMOS2020 source %d" % (Wd.c20_on_track.sum(), (~Wd.c20_informative).sum(), (Wd.c20_informative & ~Wd.c20_on_track).sum()))
# ---------- ultracool class ----------
U = Dg[Dg.cls_UCD].copy()
U["zJ"] = U.c20_hsc_z_mag_aper2 - U.c20_uvista_j_mag_aper2; U["JK"] = U.c20_uvista_j_mag_aper2 - U.c20_uvista_ks_mag_aper2
U[cols + ["zJ", "JK"]].rename(columns=ren).round(6).to_csv(PR + "/cosmos_ucd_class.csv", index=False)
txt.append("ULTRACOOL CLASS (F814W-F158 >= 2.8): %d; all on track in COSMOS2020: %s" % (len(U), bool(U.c20_on_track[U.c20_informative].all())))
F = Dg[Dg.cls_FAST]
txt.append("FAST CLASS: %d (listed in cosmos_pm_stars.csv, not vetted individually); with solar-sequence v_tan > 500 km/s by construction; median F814W %.1f" % (len(F), F.mag.median()))
# ---------- wide channel ----------
P["name"] = jname(P.ra.values, P.dec.values)
P["simbad"] = simbad_id(*tan_project(P.ra, P.dec, ra0, dec0), P.pmx.values, P.pmy.values)
P["gi"] = P.c20_hsc_g_mag_aper2 - P.c20_hsc_i_mag_aper2
P.round(6).to_csv(PR + "/cosmos_wide_pairs.csv", index=False)
txt.append("WIDE CHANNEL: %d pairings, %d on track in COSMOS2020, of which %d have a Gaia DR3 proper motion (gaia_sep < 0.02\"), %d do not" % (len(P), P.on_track.sum(), (P.on_track & (P.gaia_sep < 0.02)).sum(), (P.on_track & ~(P.gaia_sep < 0.02)).sum()))
g = P[(P.gaia_sep < 0.02) & np.isfinite(P.gaia_pm)]
txt.append("  Gaia stars in the wide channel: %d; |motion here - Gaia| median %.1f mas/yr, max %.1f (first-epoch positions here are NOT tied to galaxies locally; field-median offset only)" % (len(g), np.median(np.abs(g.pm - g.gaia_pm)), np.max(np.abs(g.pm - g.gaia_pm))))
open(PR + "/summary.txt", "w").write("\n".join(txt) + "\n"); print("\n".join(txt))
# ---------- figures ----------
fig, ax = plt.subplots(1, 2, figsize=(13, 5.2))
ax[0].plot(N.mag, 1e3 * N.s1d, "o-", color="#1f77b4", label="compact galaxies, per axis (rule 3)")
ax[0].set_xlabel("F814W (AB)"); ax[0].set_ylabel("displacement scatter, per axis (mas)"); ax[0].legend(loc="upper left")
a2 = ax[0].twinx(); a2.set_ylim(np.array(ax[0].get_ylim()) / 22.6); a2.set_ylabel("mas/yr over 22.6 yr")
ax[0].set_title("Noise floor from galaxies (stars are better: 0.3-0.6 mas/yr from Gaia)")
k = T.star & T.pointlike & T.used & ~T.notie & ~T.E & ~T.R1 & ~T.R2a & ~T.R3 & ~T.R4 & ~T.R6 & ~T.R7
ax[1].plot(T.mag[k], T.pm[k], ".", ms=2, color="0.6", label="clean stars (%d)" % k.sum())
ax[1].plot(Dg.mag, Dg.pm, ".", ms=2.5, color="#1f77b4", label="S >= 5 (%d)" % len(Dg))
mm = np.linspace(16.5, 26.3, 50); ax[1].plot(mm, 5e3 * np.interp(mm, N.mag, N.s1d) / 22.6, "-", color="#d95f02", label="5 x galaxy scatter")
ax[1].set_yscale("log"); ax[1].set_ylim(0.2, 400); ax[1].set_xlabel("F814W (AB)"); ax[1].set_ylabel("proper motion (mas/yr)"); ax[1].legend(loc="lower left", fontsize=8)
w = P[P.on_track]; ax[1].plot(w.F814W, w.pm, "s", ms=4, mfc="none", color="#2ca02c", label="wide channel, on track")
ax[1].legend(loc="lower left", fontsize=8); ax[1].set_title("COSMOS: HST ACS (2003-05) to Roman (2026)")
fig.tight_layout(); fig.savefig(PR + "/noise_floor_and_pm.png", dpi=110); plt.close(fig)
fig, ax = plt.subplots(figsize=(7.5, 6.5))
ax.plot(Dg.c814_158, Dg.H, ".", ms=2.5, color="0.55", label="significant stars")
ax.plot(Wd.c814_158[Wd.tier == "A"], Wd.H[Wd.tier == "A"], "o", ms=4, color="#1f77b4", label="white-dwarf class, tier A")
ax.plot(Wd.c814_158[Wd.tier == "B"], Wd.H[Wd.tier == "B"], "o", ms=3, mfc="none", color="#1f77b4", label="white-dwarf class, tier B")
ax.plot(U.c814_158, U.H, "D", ms=5, color="#d62728", label="ultracool class")
ww = P[P.on_track & ~(P.gaia_sep < 0.02)]; Hw = ww.F814W + 5 * np.log10(ww.pm / 1e3) + 5
ax.plot(ww.F814W - ww.mag_f158, Hw, "s", ms=6, mfc="none", color="#2ca02c", label="wide channel, no Gaia motion")
cc = np.linspace(-1.2, 2.0, 50); ax.plot(cc, ms_absmag(cc) + 12.0, "-", color="k", lw=0.8); ax.plot(cc, ms_absmag(cc) + 10.1, "--", color="k", lw=0.8)
ax.invert_yaxis(); ax.set_xlabel("F814W - F158 (AB)"); ax.set_ylabel("reduced proper motion H = F814W + 5 log(mu) + 5"); ax.legend(fontsize=8, loc="lower left")
ax.set_title("COSMOS reduced-proper-motion diagram (lines: rule 7 boundaries)")
fig.tight_layout(); fig.savefig(PR + "/rpm_diagram.png", dpi=110); plt.close(fig)
