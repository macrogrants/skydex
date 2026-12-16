"""Download the public FITS inputs for the optional full reduction."""

from fetch import A, B, D, H, out, Path
import requests, time
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits

root = "https://cloud.datacentral.org.au/teamdata/GALAH/public/GALAH_DR4/"


def products():
    yield (
        out / "korg_secondary_catalogue.fits",
        root
        + "catalogs/galah_dr4_vac_europium/galah_dr4_vac_europium_v1/korg_secondary_catalogue.fits",
    )
    ids = [r["sobject_id"] for r in A + B]
    controls = Path("controls.txt").read_text().split() + [
        x["label"][-15:] for x in D["track_a1_positive_controls_and_blind_recoveries"]
    ]
    for k in sorted(set(ids + controls)):
        yield (
            out / (k + ".fits"),
            root + f"analysis_products_single/{k[:6]}/{k}/{k}_single_fit_spectrum.fits",
        )
        if k in ids:
            yield (
                out / (k + "allstar_fit.fits"),
                root
                + f"analysis_products_allstar/{k[:6]}/{k}/{k}_allstar_fit_spectrum.fits",
            )
    for i in "BR":
        for j in (0, 1):
            yield (
                out / f"bps{i}{j}.fits",
                f"https://datacentral.org.au/vo/slink/links?ID=170910002101261&DR=galah_dr4&IDX={j}&FILT={i}&RESPONSEFORMAT=fits",
            )
    for i, key in [
        (2, "2023-09-25T11:36:20.400"),
        (7, "2023-09-25T11:36:20.436"),
        (10, "2023-07-06T14:51:26.240"),
    ]:
        yield (
            Path(f"{i}UV"),
            "https://dataportal.eso.org/dataportal_new/file/ADP." + key,
        )
    for r in H:
        k = str(r["sdss_id"])
        if k == "67994348":
            yield (
                out / "missing.fits",
                "https://sas.sdss.org/sas/dr20/spectro/apogee/redux/1.3/stars/apo25m/30/30938/apStar-1.3-apo25m-2M21020727%2B4328549-59360.fits",
            )
            continue
        for kind, path in [
            ("Star", out / (k + "0.6.0.fits")),
            ("Visit", Path(k + ".vis")),
        ]:
            yield (
                path,
                f"https://sas.sdss.org/sas/dr20/spectro/astra/0.6.0/spectra/{kind.lower()}/{k[-4:-2]}/{k[-2:]}/mwm{kind}-0.6.0-{k}.fits",
            )


def get(pair):
    path, url = pair
    if path.is_file():
        return
    for attempt in range(3):
        try:
            r = requests.get(url, timeout=90)
            r.raise_for_status()
            if not r.content.startswith(b"SIMPLE") or len(r.content) % 2880:
                raise ValueError(url)
            if path.name.startswith("bps"):
                import io

                if fits.getheader(io.BytesIO(r.content))["BAND"] != path.name[3]:
                    raise ValueError(url)
            path.write_bytes(r.content)
            print(path, flush=True)
            return
        except (requests.RequestException, ValueError):
            if attempt == 2:
                raise
            time.sleep(3 * (attempt + 1))


if __name__ == "__main__":
    with ThreadPoolExecutor(5) as pool:
        list(pool.map(get, products()))
