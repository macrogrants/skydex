from pathlib import Path
import requests

for tab in ["gaia_source", "spurious_signal", "ap_xp", "vari_microlensing"]:
    q = "select * from gaiadr4." + tab + " where source_id=4062279819226739072"
    r = requests.post(
        "https://gea.esac.esa.int/tap-server/tap/sync",
        data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q),
        timeout=90,
    )
    print(tab, r.status_code, len(r.content), flush=True)
    if r.ok:
        Path(tab + ".csv").write_bytes(r.content)
