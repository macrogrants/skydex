import requests

q = "select source_id,ra,dec,phot_g_mean_mag,bp_rp,pmra,pmdec,parallax from gaiadr4.gaia_source where 1=contains(point('ICRS',ra,dec),circle('ICRS',272.545288,-26.857825,0.03333333)) and phot_g_mean_mag<19.5"
r = requests.post(
    "https://gea.esac.esa.int/tap-server/tap/sync",
    data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q, MAXREC=50000),
    timeout=70,
)
r.raise_for_status()
open("field.csv", "wb").write(r.content)
