import requests, concurrent.futures as cf, io, zipfile

ids = ["1485978183845369856", "1485978179549964288"]


def fetch(k):
    if k in "AB":
        r = requests.post(
            "https://gea.esac.esa.int/data-server/data",
            data=dict(
                ID=ids["AB".index(k)],
                RETRIEVAL_TYPE="EPOCH_ASTROMETRY",
                RELEASE="Gaia DR4",
                DATA_STRUCTURE="DATAMODEL_GAIA",
                FORMAT="csv",
                USE_ZIP_ALWAYS="true",
            ),
            timeout=400,
        )
        z = zipfile.ZipFile(io.BytesIO(r.content))
        print(z.namelist(), flush=True)
        b = z.read(next(i for i in z.namelist() if i.endswith(".csv")))
    else:
        q = "select * from " + k + " where source_id in (" + ",".join(ids) + ")"
        if k == "field":
            q = "select source_id,ra,dec,parallax,pmra,pmdec,phot_g_mean_mag from gaiadr4.gaia_source where 1=contains(point('ICRS',ra,dec),circle('ICRS',212.6416,39.9369,3)) and phot_g_mean_mag<=19.68 and abs(pmra)<4 and abs(pmdec+23.4)<4"
        r = requests.post(
            "https://gea.esac.esa.int/tap-server/tap/sync",
            data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q),
            timeout=300,
        )
        b = r.content
    print(k, len(b), b[:75], flush=True)
    if r.ok:
        open(k + ".csv", "wb").write(b)


if __name__ == "__main__":
    with cf.ThreadPoolExecutor(5) as pool:
        for f in cf.as_completed(
            [
                pool.submit(fetch, k)
                for k in [
                    "A",
                    "B",
                    "gaiadr4.gaia_source",
                    "gaiadr4.ap_xp",
                    "gaiadr4.nss_two_body_orbit",
                    "gaiadr4.nss_masses",
                    "gaiadr4.all_source_astrometry",
                    "gaiadr3.gaia_source",
                    "field",
                ]
            ]
        ):
            print(f.exception())
