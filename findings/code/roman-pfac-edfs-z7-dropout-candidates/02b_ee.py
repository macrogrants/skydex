"""Point-source encircled-energy fractions of the catalogue apertures (r = 0.1, 0.2, 0.4, 0.8, 1.6 arcsec) per filter, read from the
schema metadata of one L4 catalogue of an L3 coadd per filter (key 'source_catalog.ee_fractions').  -> work/highz/ee_fractions.json"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import io, re, json, requests, pyarrow.parquet as pq
B = "https://stpubdata.s3.amazonaws.com/"; S = requests.Session(); S.headers["User-Agent"] = "python-requests"
want = ["f062", "f087", "f106", "f129", "f146", "f158", "f184", "f213"]; pick = {}
for l in open("data/index/keys.tsv"):
    m = re.search(r"roman/public/(1020|1084|1062|1089|1049|1042)/L4/r\d{5}_p_v\d{14}_\S+_(f\d{3})_cat\.parquet\t\S+\t(\d+)", l)
    if m and m.group(2) in want and m.group(2) not in pick and int(m.group(3)) > 300000: pick[m.group(2)] = l.split("\t")[0]
    if len(pick) == len(want): break
out = {}; src = {}
for f in want:
    if f not in pick: continue
    md = pq.read_table(io.BytesIO(S.get(B + pick[f], timeout=300).content)).schema.metadata
    out[f] = [float(v) for v in md[b"source_catalog.ee_fractions"].decode().strip("[] ").split()]; src[f] = pick[f]
    print(f, out[f], md[b"source_catalog.aperture_radii.circle_arcsec"].decode(), pick[f].split("/")[-1])
json.dump(out, open("work/highz/ee_fractions.json", "w"), indent=1); json.dump(src, open("work/highz/ee_fractions_source.json", "w"), indent=1)
