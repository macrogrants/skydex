"""Check both source IDs against Gaia DR4 independently of the TAP service."""

import csv
import hashlib

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
from dr4 import BASE, region
from photometry import A, B
from pixels import fetch

PRODUCTS = {
    "Variability/VariClassifierResult": [
        "classifier_best_class_name",
        "classifier_best_class_prob",
    ],
    "Variability/VariEclipsingBinary": ["frequency"],
    "Non-single_stars/NssTwoBodyOrbit": ["solution_type", "period"],
    "Variability/VariPlanetaryTransit": ["transit_period"],
    "Performance_verification/BhTwoBodyOrbit": ["gaia_black_hole_name"],
    "Performance_verification/GaiaExoplanetCandidates": ["gaia_candidate_id"],
}


def run(cache, out):
    receipts = []
    for product, fields in PRODUCTS.items():
        name = product.split("/")[-1]
        prefix = BASE + product + "/"
        index = fetch(cache / (name + ".txt"), prefix + "_data_file_sizes.txt")
        files = []
        for line in index.read_text().splitlines():
            path, size = line.split()
            if "region=" in path:
                tile = path.split("region=")[1].split("/")[0]
                if not any(region(n).startswith(tile) for n in [A, B]):
                    continue
                assert all(region(n).startswith(tile) for n in [A, B])
            files.append((prefix + path.removeprefix("./"), int(size)))
        assert len(files) == 1
        url, size = files[0]
        path = fetch(cache / (name + ".parquet"), url)
        assert path.stat().st_size == size
        table = pq.ParquetFile(path).read(columns=["source_id", *fields])
        assert len(table) > 0
        hits = table.filter(
            pc.is_in(table["source_id"], value_set=pa.array([A, B]))
        ).to_pylist()
        print(name, len(table), "rows checked", hits)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        for star, source_id in [("A", A), ("B", B)]:
            matches = [r for r in hits if r["source_id"] == source_id]
            assert len(matches) <= 1
            result = (
                ", ".join(f"{k}={matches[0][k]}" for k in fields) if matches else ""
            )
            receipts.append(
                [star, source_id, name, len(table), len(matches), result, url, digest]
            )
    with (out / "catalogs.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "star",
                "source_id",
                "product",
                "rows_in_file",
                "matches",
                "values",
                "url",
                "file_sha256",
            ]
        )
        w.writerows(receipts)
