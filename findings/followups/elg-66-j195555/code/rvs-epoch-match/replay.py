"""Gaia epoch audit. Python 3.10+, no dependencies. Run without -O.

Default reads the bundled derived evidence. --download reconstructs it from
ESA and checks for changes. --raw DIR uses a directory of the same downloads.
--write with either option writes a new table to stdout for comparison.
"""
import argparse
import csv
import datetime as dt
import io
import json
import time
from pathlib import Path
from statistics import median, mean, stdev
from urllib.request import urlopen
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
EPOCH = dt.datetime(2010, 1, 1)  # BJD(TCB) 2455197.5
def stamp(x):
    return (EPOCH + dt.timedelta(days=x)).isoformat(timespec="seconds")

def get(key, folder):
    if folder:
        data = (folder / key).read_bytes()
    else:
        for attempt in range(3):
            try:
                with urlopen(URLS[key], timeout=70) as response:
                    data = response.read()
                break
            except OSError:
                if attempt == 2:
                    raise
                time.sleep(5 * (attempt+1))
    files = [data]
    if key.endswith(".zip"):
        with ZipFile(io.BytesIO(data)) as z:
            files = [z.read(n) for n in z.namelist() if n.endswith(".csv")]
    rows = [r for f in files for r in csv.DictReader(io.StringIO(f.decode("utf-8-sig")))]
    assert rows and all(r["source_id"] == SOURCE for r in rows)
    return rows

def byid(rows):
    table = {r["transit_id"]: r for r in rows}
    assert len(table) == len(rows)
    return table

def load():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--raw", type=Path)
    group.add_argument("--download", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.raw or args.download:
        data = reduce_archive(args.raw)
        if args.write:
            print(json.dumps(data, indent=1, sort_keys=True, allow_nan=False))
            raise SystemExit()
        assert data == json.loads((ROOT / "epochs.json").read_text()), "Archive differs, inspect --write"
        print("ESA reconstruction matches epochs.json")
    elif args.write:
        parser.error("--write requires --raw or --download")
    return json.loads((ROOT / "epochs.json").read_text())

SOURCE = "1820352795302619008"
URLS = {
    "epoch27.zip": "https://gea.esac.esa.int/data-server/data?VALID_DATA=false&ID=1820352795302619008&RELEASE=Gaia+DR4&DATA_STRUCTURE=DATAMODEL_STANDARD&FORMAT=csv&RETRIEVAL_TYPE=EPOCH_PHOTOMETRY&USE_ZIP_ALWAYS=true",
    "rvscheck27.zip": "https://gea.esac.esa.int/data-server/data?VALID_DATA=false&ID=1820352795302619008&RELEASE=Gaia+DR4&DATA_STRUCTURE=DATAMODEL_STANDARD&FORMAT=csv&RETRIEVAL_TYPE=EPOCH_PARAMETERS_RVS_SINGLE&USE_ZIP_ALWAYS=true",
    "spectra.zip": "https://gea.esac.esa.int/data-server/data?VALID_DATA=false&ID=1820352795302619008&RELEASE=Gaia+DR4&DATA_STRUCTURE=DATAMODEL_STANDARD&FORMAT=csv&RETRIEVAL_TYPE=EPOCH_SPECTRUM_RVS&USE_ZIP_ALWAYS=true",
    "fieldrvtrans27": "https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY=select+top+100+%2A+from+gaiadr4.rvs_transit_description+where+source_id%3D1820352795302619008",
    "fieldrvs27": "https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY=select+%2A+from+gaiadr4.all_source_rvs+where+source_id%3D1820352795302619008"
}


def reduce_archive(folder):
    optical = byid(get("epoch27.zip", folder))
    params = byid(get("rvscheck27.zip", folder))
    descriptions = byid(get("fieldrvtrans27", folder))
    spectra = get("spectra.zip", folder)
    spec_ids = {r["transit_id"] for r in spectra}
    summary, = get("fieldrvs27", folder)
    assert set(params) == spec_ids and spec_ids <= set(descriptions)
    rows = []
    for key in sorted(set(optical) | set(descriptions) | spec_ids, key=int):
        obs, rv = optical.get(key), params.get(key)
        row = {"id": key, "rvs_spectrum": key in spec_ids}
        if obs:
            flags = [int(x) for x in obs["phot_ccd_proc_flags"].strip("()").split(",")][1:10]
            row.update(day=float(obs["g_obs_time"]), g=float(obs["g_mag"]),
                       n_af_bit7=sum(bool(v & 128) for v in flags))
        if key in descriptions:
            d = descriptions[key]
            row["invalid_reasons"] = [int(i) for i in d["ccd_invalid_reason"].strip("()").split(",")]
            row["valid_ccds"] = d["is_ccd_valid"].count("true")
        if rv:
            row["rvs_day"] = float(rv["obs_time_rv"])
            if rv["grvs_validity_flag"].lower() == "true":
                assert int(rv["outlier_status"]) == 0
                row.update(grvs=float(rv["grvs_mag"]),
                           flux_over_error=float(rv["grvs_flux"])/float(rv["grvs_flux_error"]))
        rows.append(row)
    names = ("median", "pc05", "pc95", "mean", "mad", "std_dev", "amplitude_robust",
             "nb_transits", "nb_stat_transits_robust")
    return dict(source=SOURCE, rows=rows, catalog={k:float(summary["grvs_mag_"+k]) for k in names})

def check(data):
    assert data["source"] == SOURCE
    rows, cat = data["rows"], data["catalog"]
    assert len(set(r["id"] for r in rows)) == len(rows)
    optical = [r for r in rows if "g" in r]
    limit = median(r["g"] for r in optical) + 0.4
    dip = sorted((r for r in optical if r["g"] >= limit), key=lambda r:r["day"])
    base = median(r["g"] for r in optical if r["g"] < limit)
    print("G samples, dip count, median off-dip G, median loss, sampled hours")
    print(len(optical),len(dip),base,median(r["g"] for r in dip)-base,
          24*(dip[-1]["day"]-dip[0]["day"]))
    def row(r):
        return (int(r["id"]) >> 12) & 7
    spec = [r for r in rows if r["rvs_spectrum"]]
    assert all(4 <= row(r) <= 7 for r in spec)
    print("RVS spectrum transits, dip matches, nearest separation (days)",
          len(spec), sum(r["rvs_spectrum"] for r in dip),
          min(abs(r["rvs_day"]-d["day"]) for r in spec for d in dip))
    for d in dip:
        print(d["id"],stamp(d["day"]),d["g"],"row",row(d),"AF bit 7 count",d["n_af_bit7"],
              "RVS",d.get("invalid_reasons","outside RVS"))
        assert d["n_af_bit7"] and not d["rvs_spectrum"] and "rvs_day" not in d
        if row(d) >= 4:
            assert d["valid_ccds"] == 0 and d["invalid_reasons"] == [29]*3
        else:
            assert "invalid_reasons" not in d
    valid = [r for r in spec if "grvs" in r]
    mags = sorted(r["grvs"] for r in valid)
    assert len(valid) == cat["nb_transits"] == cat["nb_stat_transits_robust"] == 4
    checks = dict(mean=mean(mags),median=median(mags),std_dev=stdev(mags),
                  mad=median(abs(g-median(mags)) for g in mags),pc05=min(mags),
                  pc95=max(mags),amplitude_robust=max(mags)-min(mags))
    for name,value in checks.items():
        print(name, value, "catalog", cat[name])
        assert abs(value-cat[name]) < 2e-6
    print("ID, TCB, G_RVS, flux/error, G, RVS minus G time in seconds")
    for r in sorted(valid,key=lambda r:r["rvs_day"]):
        print(r["id"],stamp(r["rvs_day"]),r["grvs"],r["flux_over_error"],r["g"],
              (r["rvs_day"]-r["day"])*86400)
    print("Faint endpoint minus median",max(mags)-median(mags))
    assert [row(r) for r in dip]==[5,6,2,2] and len(spec)==22
    assert stamp(max(valid,key=lambda x:x["grvs"])["rvs_day"])[:10]=="2019-11-12"

if __name__ == "__main__":
    check(load())
