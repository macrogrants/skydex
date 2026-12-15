from fetch import *
from pathlib import Path
import csv


def get(k):
    if k == "sample":
        q = "select o.source_id,o.ra,o.dec,o.pmra,o.pmdec,m.m2 from gaiadr4.nss_two_body_orbit as o join gaiadr4.nss_masses as m on o.source_id=m.source_id where o.flags=0 and o.significance>=10 and o.tuwe<1.15 and m.m2>=1.8 and m.fluxratio_upper<=0.05"
        r = requests.post(
            "https://gea.esac.esa.int/tap-server/tap/sync",
            data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q),
            timeout=240,
        )
    else:
        g = next(
            i
            for i in csv.DictReader(open("gaiadr4.gaia_source.csv"))
            if i["source_id"] == ids["AB".index(k[-1])]
        )
        ra, dec = g["ra"], g["dec"]
        url = (
            f"https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv?ra={ra}&dec={dec}&radius=0.00055&nDetections.gte=2"
            if k.startswith("ps")
            else f"https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?POS=CIRCLE%20{ra}%20{dec}%200.00055&FORMAT=CSV"
        )
        r = requests.get(url, timeout=100)
    print(k, r.status_code, len(r.content), r.text[:120], flush=True)
    if r.ok:
        Path(k + ".csv").write_bytes(r.content)


if __name__ == "__main__":
    with cf.ThreadPoolExecutor(5) as pool:
        list(pool.map(get, ["psA", "psB", "sample"]))
