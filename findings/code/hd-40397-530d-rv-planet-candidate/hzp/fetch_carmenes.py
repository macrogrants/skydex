"""CARMENES DR1 (Ribas+2023) per-star SERVAL+RACCOON CSVs (anonymous public download)."""
import time, urllib.request
from pathlib import Path
from .data import RAW, read_psv
OUT = RAW / "carmenes"
URL = "http://carmenes.cab.inta-csic.es/gto/getDR1DataPublic.action?id={}_SERVAL%2BRACOON.csv"
if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    st = read_psv(RAW / "carmenes_dr1_stars.tsv")
    n = 0
    for k in st.Karmn.astype(str).str.strip():
        f = OUT / f"{k}.csv"
        if f.exists():
            continue
        try:
            data = urllib.request.urlopen(URL.format(k), timeout=120).read()
            if data[:200].lstrip().startswith(b"<"):
                print(k, "html (no data)"); continue
            f.write_bytes(data); n += 1
        except Exception as e:
            print(k, "error", e)
        time.sleep(0.3)
    print("downloaded", n, "files")
