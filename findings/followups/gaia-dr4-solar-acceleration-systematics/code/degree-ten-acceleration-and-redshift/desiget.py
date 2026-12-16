import requests, hashlib

base = "https://data.desi.lbl.gov/public/dr1/survey/catalogs/dr1/QSO/iron/"
f = "QSO_cat_iron_cumulative_v0.fits"
with requests.get(base + f, stream=True, timeout=120) as r:
    r.raise_for_status()
    with open("desi.fits", "wb") as h:
        for b in r.iter_content(1048576):
            h.write(b)
with open("desi.fits", "rb") as h:
    assert (
        hashlib.file_digest(h, "sha256").hexdigest()
        in requests.get(base + "dr1_survey_catalogs_dr1_QSO_iron.sha256sum").text
    )
