"""Extra Gaia DR4 tables for the members of the robust quintuples: RV orbits, RV-constrained multiples,
combined orbits, masses, RV variability statistics, variability classes, resolved-pair orbits, GBMS multiples.
Writes ~/data/star-multiples/extra/<table>.csv and prints hits."""
import os, sys, io, pathlib, time
import pandas as pd, requests

D = pathlib.Path(os.path.expanduser("~/data/star-multiples"))
URL = "https://gea.esac.esa.int/tap-server/tap/sync"
TABLES = ["rvs_two_body_orbit", "rv_constrained_multiple_systems", "rv_constrained_single_systems",
          "rv_combined_orbital_solutions", "nss_masses", "vari_rad_vel_statistics", "vari_classifier_result",
          "vari_eclipsing_binary", "resolved_pair_orbit", "gbms_multiples", "nss_multiplicity", "vari_rotation_modulation"]


def q(sql):
    for k in range(3):
        try:
            r = requests.post(URL, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=sql), timeout=180)
            if r.ok:
                return pd.read_csv(io.StringIO(r.text))
            return pd.DataFrame({"error": [r.text[:300]]})
        except requests.RequestException:
            time.sleep(10)
    return pd.DataFrame()


def main():
    S = pd.read_parquet(D / "derived/systems.parquet"); M = pd.read_parquet(D / "derived/members.parquet")
    top = S[(S.G_min < 13) & (S.robust_n >= 5)].index
    ids = M[M.grp.isin(top)].source_id.astype(int).tolist()
    print(len(top), "systems", len(ids), "members")
    inl = ",".join(map(str, ids))
    for t in TABLES:
        col = "source_id"
        df = q(f"SELECT * FROM gaiadr4.{t} WHERE {col} IN ({inl})")
        if "error" in df and len(df.columns) == 1:
            # some tables key on other names
            df = q(f"SELECT TOP 1 * FROM gaiadr4.{t}")
            print(t, "query failed; columns:", list(df.columns)[:15]); continue
        df.to_csv(D / f"extra/{t}.csv", index=False)
        print(t, len(df), "rows")


if __name__ == "__main__":
    main()
