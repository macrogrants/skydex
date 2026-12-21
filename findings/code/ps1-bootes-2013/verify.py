"""Reproduce the Boötes results from this directory, Python 3.10+.
  python3 verify.py                        # offline, standard library only
  python3 verify.py --raw INPUT            # remeasure downloaded FITS images
  python3 verify.py --raw INPUT --fetch    # obtain missing public files (~510 MB)
For --raw, install numpy, pandas, scipy and astropy. Tested with Python 3.13,
numpy 2.5.5, pandas 3.1.2, scipy 1.18.1 and astropy 8.0.3.
Only --fetch uses the network. For a pixel-by-pixel display replay see cutouts.py.
"""
import argparse
import csv
import hashlib
import io
import math
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import urlopen
from collections import defaultdict
from statistics import median
from datetime import datetime, timedelta, timezone

BASE = Path(__file__).resolve().parent
def read(name):
    return (BASE / name).read_bytes()
def rows(name):
    return list(csv.DictReader(io.StringIO(read(name).decode("utf-8-sig"))))
def require(test, msg):
    if not test:
        raise ValueError(msg)

def catalog():
    data = rows("photometry.csv")
    require(len(data)==len({e["detectID"] for e in data})==12,"Expected 12 unique detections")
    night = defaultdict(list)
    keep = set()
    for d in data:
        require(d["objID"]=="144512191802382047","Wrong source")
        # MAST DR2 obsTime is midpoint MJD in TAI. TAI-UTC was 35 s in April 2013.
        mjd = float(d["obsTime"]) - 35/86400
        when = datetime(1858,11,17,tzinfo=timezone.utc) + timedelta(days=mjd)
        require(abs(mjd-float(d["mjd_utc"])) < 1e-8, "Check time scale")
        require(when.date().isoformat()==d["utc"][:10] and when.month==4 and when.year==2013, "Wrong date")
        require(d["band"]=="grizy"[int(d["filterID"])-1], "Filter mismatch")
        flux = float(d["psfFlux"])
        mag = -2.5*math.log10(flux/3631.0)
        sigma = 2.5/math.log(10)*float(d["psfFluxErr"])/flux
        require(max(abs(mag-float(d["abmag"])),abs(sigma-float(d["sigma_mag"])))<1e-8, "Flux mismatch")
        if d["accepted"]=="0":
            require(bool(d["reason"]), "Missing reason")
            print("Excluded", d["imageID"], d["reason"])
            continue
        require(d["central_mask"]=="0" and d["warp"] and float(d["offset_arcsec"])<0.17,"Image check failed")
        keep.add(d["imageID"])
        night[d["band"],d["utc"][:10]].append((mag,sigma,mjd))
    require(len(keep)==9 and len(night)==6 and len({k[1] for k in night})==5, "Counts changed")
    out=defaultdict(list)
    for (band,day),a in sorted(night.items()):
        w=sum(1/e**2 for m,e,t in a)
        tbar=sum(t/e**2 for m,e,t in a)/w
        mean=sum(m/e**2 for m,e,t in a)/w
        err=w**-0.5
        print(day, band, f"{mean:.3f} +/- {err:.3f} AB     April day {tbar-56382:.6f}")
        out[band].append((mean,err))
    for band, v in sorted(out.items()):
        (m0,e0),(m1,e1)=v
        dm=m1-m0
        de=math.hypot(e0,e1)
        ratio=10**(-0.4*dm)
        drop=100*(1-ratio)
        uncertainty=100*ratio*(0.4*math.log(10))*de
        print(band, f"{dm:.3f} +/- {de:.3f} mag, decline {drop:.2f}% +/- {uncertainty:.2f} percentage points")
    # Count repeated comparisons separately from the number of detections.
    pairs=rows("comparisons.csv")
    active=[r for r in pairs if r["pair"]=="event"]
    blank=[r for r in pairs if r["pair"]=="baseline"]
    ids={r["image_id"] for r in active}
    refs={r["reference"] for r in active}
    require(len(active)==92 and len(blank)==46 and ids==keep and len(refs)==29, "Unexpected comparisons")
    for p in pairs:
        require(abs(float(p["snr_blank"])-float(p["diff_nmgy"])/float(p["noise_nmgy"]))<1e-6, "Pair mismatch")
    print("Minimum event signal / sky scatter",min(float(p["snr_blank"]) for p in active))
    print("Maximum absolute baseline signal / sky scatter",max(abs(float(p["snr_blank"])) for p in blank))
    jan=next(r for r in rows("images.csv") if "56319_61499" in r["warp"])
    print("January 27 local 5-sigma z limit",round(float(jan["limit5_ab"]),2))
    return keep

def remeasure(directory, fetch):
    import pandas as pd
    from subtract import run
    for x in rows("inputs.csv"):
        dest=(directory / x["file"]).resolve()
        require(dest.is_relative_to(directory.resolve()),"Invalid path")
        if not dest.exists() and fetch:
            url=x["public_url"]
            parsed=urlparse(url)
            require(parsed.scheme=="https" and parsed.hostname in ("mast.stsci.edu","ps1images.stsci.edu"),"Unexpected host")
            print("Reading",x["file"],flush=True)
            with urlopen(url,timeout=160) as response:
                blob=response.read(20*1024*1024)
            require(blob.startswith(b"SIMPLE") or (dest.suffix==".csv" and b"objid" in blob[:120]), "Unexpected input")
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(blob)
        require(dest.is_file(),f"Missing {dest}. Use --fetch to download public data.")
        if hashlib.sha256(dest.read_bytes()).hexdigest()!=x["sha256"]:
            print("Archive bytes changed. Verify before interpreting",x["file"])
    frames, pairs=run(directory,io.BytesIO(read("coverage.csv")))
    expect=rows("comparisons.csv")
    ref={(r["image"],r["reference"]):float(r["snr_blank"]) for r in expect}
    measured={(r.image,r.reference):r.snr_blank for r in pairs.itertuples()}
    require(ref.keys()==measured.keys(), "Different set of image pairs")
    print("Pairs remeasured",len(ref),"largest absolute change in signal / scatter",max(abs(ref[k]-measured[k]) for k in ref))
    first,_=run(directory,io.BytesIO(read("selection.csv")))
    jan=first[first.path.str.contains("56319_61499")].iloc[0]
    print("January z limit from FITS",jan.one_limit)
    print("Central-mask exclusions", first[(first.id>0)&(first.decision!="measured")][["id","mask0","decision"]].to_string(index=False))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw",type=Path)
    parser.add_argument("--fetch",action="store_true")
    args=parser.parse_args()
    if args.fetch and not args.raw:
        parser.error("--fetch needs --raw DIRECTORY")
    catalog()
    if args.raw:
        remeasure(args.raw,args.fetch)

if __name__=="__main__":
    main()
