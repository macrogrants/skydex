"""Close co-moving companions the main cuts drop: Gaia DR4 sources within 5" of a member of a robust>=5
system, with no BP-RP requirement (close pairs often lack colours) but stricter astrometry:
parallax_over_error > 10, parallax within 3 sigma (combined) of the member, and dv_t below 1.5 v_orb + 2 sigma
for the projected separation. PREREG change log 11 Dec 2026."""
import os, pathlib, numpy as np, pandas as pd
from .extra import q

D = pathlib.Path(os.path.expanduser("~/data/star-multiples"))


def vorb(s_au, m):
    return 29.78 * np.sqrt(m / max(s_au, 1e-3))


def main():
    S = pd.read_parquet(D / "derived/systems.parquet"); M = pd.read_parquet(D / "derived/members.parquet")
    G = pd.read_parquet(D / "derived/groups.parquet").set_index("source_id")
    top = S[(S.G_min < 13) & (S.robust_n >= 5)].index
    mem = set(M.source_id); out = []
    for m in M[M.grp.isin(top)].itertuples():
        g = G.loc[m.source_id]
        df = q(f"SELECT source_id,ra,dec,phot_g_mean_mag,bp_rp,parallax,parallax_error,pmra,pmra_error,pmdec,pmdec_error,ruwe,unreliable_astrometry "
               f"FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{m.ra},{m.dec},{5/3600}))")
        if "source_id" not in df:
            print("query failed", m.source_id); continue
        for r in df.itertuples():
            if r.source_id in mem or not np.isfinite(r.parallax):
                continue
            sep = np.hypot((r.ra - m.ra) * np.cos(np.radians(m.dec)), r.dec - m.dec) * 3600
            pe = np.hypot(r.parallax_error, g.parallax_error)
            dmu = np.hypot(r.pmra - g.pmra, r.pmdec - g.pmdec)
            dmu_e = np.hypot(np.hypot(r.pmra_error, g.pmra_error), np.hypot(r.pmdec_error, g.pmdec_error))
            dv = 4.74 * dmu / g.parallax; dv_e = 4.74 * dmu_e / g.parallax
            s_au = sep * 1000 / g.parallax
            ok = (r.parallax / r.parallax_error > 10 and abs(r.parallax - g.parallax) < 3 * pe
                  and dv < 1.5 * vorb(s_au, m.mass + 0.5) + 2 * dv_e and not r.unreliable_astrometry)
            out.append(dict(grp=m.grp, member=m.source_id, member_G=m.G, source_id=r.source_id, sep=sep, G=r.phot_g_mean_mag,
                            bp_rp=r.bp_rp, plx=r.parallax, plx_err=r.parallax_error, member_plx=g.parallax, dv=dv,
                            vorb=vorb(s_au, m.mass + 0.5), ruwe=r.ruwe, comoving=bool(ok)))
    df = pd.DataFrame(out); df.to_csv(D / "derived/close_companions.csv", index=False)
    print(df[df.comoving].to_string())
    print(len(df), "neighbours,", int(df.comoving.sum()), "co-moving")


if __name__ == "__main__":
    main()
