"""Final COSMOS candidate list: white-dwarf candidates (tier A of the default channel plus blue wide-channel objects),
ultracool candidates, and faint high-motion red stars of the wide channel; with epoch positions, Roman-only motion over
45 days, rough distances. Output work/pm/cosmos/products/cosmos_candidates.csv and candidates.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmcore import *
O = W + "/cosmos"; PR = O + "/products"
S = pd.read_csv(PR + "/cosmos_pm_stars.csv"); Wd = pd.read_csv(PR + "/cosmos_wd_class.csv"); U = pd.read_csv(PR + "/cosmos_ucd_class.csv"); P = pd.read_csv(PR + "/cosmos_wide_pairs.csv")
det = pd.read_parquet(O + "/roman_det.parquet"); E = pd.read_csv(O + "/exposures.csv"); det["mjd"] = E.mjd.values[det.ie.values]
C = pd.read_parquet(W + "/ext/cosmos2020c.parquet", columns=["id", "ra", "dec"]).set_index("id")
WD_GI = np.array([-0.45, -0.30, 0.0, 0.2, 0.47, 0.65, 0.9, 1.2, 1.5]); WD_MI = np.array([12.35, 12.6, 13.0, 13.3, 13.73, 13.95, 14.2, 14.5, 14.8])


def roman_pm(rid):
    d = det[det.lab == rid]
    if d.epoch.nunique() < 2: return [np.nan] * 4
    t = ((d.mjd - d.mjd.mean()) / 365.25).values; w = np.clip(d.sn.values, 0, 100) ** 2; A = np.c_[np.ones(len(d)), t]; out = []
    for v in (d.xi.values, d.eta.values):
        cov = np.linalg.inv((A * w[:, None]).T @ A); p = cov @ (A * w[:, None]).T @ v; r = v - A @ p
        s = np.sqrt(np.sum(w * r ** 2) / np.sum(w) * len(d) / max(len(d) - 2, 1))
        out += [1e3 * p[1], 1e3 * s / np.sqrt(np.sum(w * t ** 2) / np.sum(w) * len(d))]
    return out


rows = []
for _, r in Wd[(Wd.tier == "A")].iterrows():
    rows.append(dict(cls="WD", channel="default", name=r["name"], ra=r.ra_roman, dec=r.dec_roman, t_roman=r.t_roman, ra_acs=r.ra_acs, dec_acs=r.dec_acs, t_acs=r.t_acs, pmra=r.pmra_cosdec, pmdec=r.pmdec, pm=r.pm, pm_err=r.pm_err, S=r.S,
                     F814W=r.F814W, F062=r.F062, F158=r.F158, g_i=r.gi, c20_id=r.c20_id, c20_test=r.c20_test, c20_f=r.c20_f, J=r.c20_uvista_j_mag_aper2, Ks=r.c20_uvista_ks_mag_aper2, z=r.c20_hsc_z_mag_aper2,
                     gaia_dr3=r.gaia_dr3, simbad=r.simbad, rid=r.rid, d_pc=r.d_wd_pc, vtan=r.vtan_wd, dist_note="0.6 Msun H-atmosphere white dwarf, M_F814W from g-i"))
for _, r in U.iterrows():
    # rough type from J-Ks (AB): M9-L1 < 0.45 <= L1-L3 < 0.75 <= L4-L6; absolute J (Vega, MKO) 11.8 / 12.6 / 13.6
    jk = r.JK; MJ = 11.8 if jk < 0.45 else 12.6 if jk < 0.75 else 13.6
    d = 10 ** ((r.c20_uvista_j_mag_aper2 - 0.91 - MJ + 5) / 5)
    rows.append(dict(cls="UCD", channel="default", name=r["name"], ra=r.ra_roman, dec=r.dec_roman, t_roman=r.t_roman, ra_acs=r.ra_acs, dec_acs=r.dec_acs, t_acs=r.t_acs, pmra=r.pmra_cosdec, pmdec=r.pmdec, pm=r.pm, pm_err=r.pm_err, S=r.S,
                     F814W=r.F814W, F062=r.F062, F158=r.F158, g_i=np.nan, c20_id=r.c20_id, c20_test=r.c20_test, c20_f=r.c20_f, J=r.c20_uvista_j_mag_aper2, Ks=r.c20_uvista_ks_mag_aper2, z=r.c20_hsc_z_mag_aper2,
                     gaia_dr3=r.gaia_dr3, simbad=r.simbad, rid=r.rid, d_pc=d, vtan=4.74 * r.pm / 1e3 * d, dist_note="M_J(Vega) %.1f assumed from J-Ks (%s)" % (MJ, "M9-L1" if MJ == 11.8 else "L1-L3" if MJ == 12.6 else "L4-L6")))
w = P[P.on_track & ~(P.gaia_sep < 0.02)]
for _, r in w.iterrows():
    blue = (r.F814W - r.mag_f158) < 0.3
    known_t = isinstance(r.simbad, str) and "CFBDS" in r.simbad
    if blue:
        Mw = np.interp(r.gi, WD_GI, WD_MI); d = 10 ** ((r.F814W - Mw + 5) / 5); cls = "WD"; note = "0.6 Msun H-atmosphere white dwarf, M_F814W from g-i"
    elif known_t:
        d = 10 ** ((r.c20_uvista_j_mag_aper2 - 0.91 - 14.5 + 5) / 5); cls = "T dwarf (known: CFBDS J100113+022622, T5)"; note = "M_J(Vega) 14.5 for T5"
    elif r.gi >= 3.0:
        # optical colours of a mid-M star: solar-metallicity M_i(AB) against g-i (approximate, +-1 mag); a metal-poor
        # subdwarf is fainter at the same colour, hence nearer and slower than the value given
        Mi = np.interp(r.gi, [2.0, 2.5, 3.0, 3.5, 4.0, 4.5], [8.0, 9.2, 10.6, 11.9, 13.0, 14.3]); d = 10 ** ((r.c20_hsc_i_mag_aper2 - Mi + 5) / 5)
        cls = "M dwarf or subdwarf"; note = "solar-metallicity M_i(AB) %.1f from g-i; upper limit to the distance if metal-poor" % Mi
    else:
        # K7-M1 optical colours with a reduced proper motion far below the main sequence: a cool white dwarf (distance
        # given for M_F814W = 15.0) or an extreme halo subdwarf; the two are not separated here
        d = 10 ** ((r.F814W - 15.0 + 5) / 5); cls = "white dwarf or halo subdwarf (ambiguous)"; note = "distance for a cool white dwarf with M_F814W = 15.0 assumed; as a subdwarf 2 mag below the solar sequence it would be at %.0f pc with %.0f km/s" % (
            10 ** ((r.c20_hsc_i_mag_aper2 - (np.interp(r.gi, [2.0, 2.5, 3.0], [8.0, 9.2, 10.6]) + 2.0) + 5) / 5), 4.74 * r.pm / 1e3 * 10 ** ((r.c20_hsc_i_mag_aper2 - (np.interp(r.gi, [2.0, 2.5, 3.0], [8.0, 9.2, 10.6]) + 2.0) + 5) / 5))
    perr = 1.5       # wide channel: Gaia stars agree to 1.9 mas/yr median (5.6 max) without a local galaxy tie
    rows.append(dict(cls=cls, channel="wide", name=r["name"], ra=r.ra, dec=r.dec, t_roman=2026.87, ra_acs=r.a_ra, dec_acs=r.a_dec, t_acs=2026.87 - r.base_yr, pmra=r.pmx, pmdec=r.pmy, pm=r.pm, pm_err=perr, S=np.nan,
                     F814W=r.F814W, F062=r.mag_f062, F158=r.mag_f158, g_i=r.gi, c20_id=r.c20_id, c20_test="on track", c20_f=r.c20_f, J=r.c20_uvista_j_mag_aper2, Ks=r.c20_uvista_ks_mag_aper2, z=r.c20_hsc_z_mag_aper2,
                     gaia_dr3=(r.gaia_id if r.gaia_sep < 0.6 else np.nan), simbad=r.simbad, rid=r.rid, d_pc=d, vtan=4.74 * r.pm / 1e3 * d, dist_note=note))
K = pd.DataFrame(rows)
rp = np.array([roman_pm(r) for r in K.rid]); K["rom_pmra"] = rp[:, 0]; K["rom_pmra_err"] = rp[:, 1]; K["rom_pmdec"] = rp[:, 2]; K["rom_pmdec_err"] = rp[:, 3]
K["c20_ra"] = C.ra.reindex(K.c20_id.values).values; K["c20_dec"] = C.dec.reindex(K.c20_id.values).values
# rule 7 quantities for every row (the wide channel is classified with the same boundaries)
K["c814_158"] = K.F814W - K.F158; K["H"] = K.F814W + 5 * np.log10(K.pm / 1e3) + 5; K["Mms"] = ms_absmag(K.c814_158.values)
K["rule7"] = np.where(K.c814_158 >= 2.8, "UCD", np.where(~(K.c814_158 < 2.0), "-", np.where(K.H > K.Mms + 12.0, "WD", np.where(K.H > K.Mms + 10.1, "FAST", "-"))))
K["vtan_solar_ms"] = 4.74 * K.pm / 1e3 * 10 ** ((K.F814W - K.Mms + 5) / 5)
K["known"] = K.simbad.fillna("").str.contains(r"WD|BD\*|LM\*") | K.gaia_dr3.notna()
K = K.sort_values(["cls", "pm"], ascending=[True, False]).reset_index(drop=True)
K.round(6).to_csv(PR + "/cosmos_candidates.csv", index=False)
out = []
for c, g in K.groupby("cls"):
    out.append("%s: %d (known in SIMBAD as WD/BD/LM or present in Gaia DR3: %d)" % (c, len(g), g.known.sum()))
# Roman-only consistency (control c) for candidates whose predicted 45-day motion exceeds twice the Roman-only error
big = K[np.isfinite(K.rom_pmra) & (K.pm > 2 * np.hypot(K.rom_pmra_err, K.rom_pmdec_err))]
proj = (big.rom_pmra * big.pmra + big.rom_pmdec * big.pmdec) / big.pm ** 2
out.append("control (c), Roman-only motion over 45 d: informative for %d candidates (motion > 2 x Roman-only error); ratio Roman-only / long-baseline along the long-baseline direction: median %.2f, range %.2f to %.2f; positive for %d of %d" % (
    len(big), proj.median(), proj.min(), proj.max(), (proj > 0).sum(), len(big)))
open(PR + "/candidates.txt", "w").write("\n".join(out) + "\n"); print("\n".join(out))
pd.set_option("display.width", 260); pd.set_option("display.max_rows", 200)
print(K[["cls", "channel", "name", "ra", "dec", "pmra", "pmdec", "pm", "pm_err", "F814W", "F062", "F158", "g_i", "rule7", "vtan_solar_ms", "c20_test", "d_pc", "vtan", "rom_pmra", "rom_pmdec", "known", "simbad"]].round(2).to_string())
