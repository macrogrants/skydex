import requests

for table in ["vari_microlensing", "all_source_astrometry", "gaia_source_environment"]:
    q = "select * from gaiadr4." + table + " where source_id=4064569754002986240"
    r = requests.post(
        "https://gea.esac.esa.int/tap-server/tap/sync",
        data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q),
        timeout=40,
    )
    if r.ok:
        open(table + ".csv", "wb").write(r.content)
    print(table, r.status_code, len(r.content))
