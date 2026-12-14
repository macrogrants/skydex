"""Fetch DR4 epoch measurements by HTTP ranges in sorted VOParquet tiles."""

import io

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

s = requests.Session()
s.mount(
    "https://",
    HTTPAdapter(
        max_retries=Retry(
            total=3, backoff_factor=1, status_forcelist=[429, 502, 503, 504]
        )
    ),
)
BASE = "https://cdn.gea.esac.esa.int/Gaia/gdr4/"
RV = "Spectroscopy/RvsEpochParametersSingle"
PHOT = "Photometry/EpochPhotometry"


def region(n):
    return f"{n >> 59:X}" + np.base_repr((n % (1 << 59)) >> 35, 4).zfill(12)


def block(url, left, right):
    r = s.get(url, headers={"Range": f"bytes={left}-{right - 1}"}, timeout=90)
    r.raise_for_status()
    assert r.status_code == 206 and len(r.content) == right - left
    return r.content


def tile(product, ids, cache, columns=None):
    prefix = BASE + product + "/"
    name = cache / (product.split("/")[-1] + ".txt")
    if not name.exists():
        r = s.get(prefix + "_data_file_sizes.txt", timeout=40)
        r.raise_for_status()
        name.write_bytes(r.content)
    key = region(ids[0])
    files = [
        line.split()
        for line in name.read_text().splitlines()
        if key.startswith(line.split("region=")[1].split("/")[0])
    ]
    assert files and all(
        region(n).startswith(files[0][0].split("region=")[1].split("/")[0]) for n in ids
    )
    lo, hi = 0, len(files)
    while lo < hi:
        mid = (hi + lo) // 2
        path, size = files[mid]
        size = int(size)
        url = prefix + path[2:]
        footer = block(url, max(0, size - 65536), size)
        flen = int.from_bytes(footer[-8:-4], "little") + 8
        if flen > len(footer):
            footer = block(url, size - flen, size)
        meta = pq.ParquetFile(io.BytesIO(footer)).metadata
        idx = meta.schema.names.index("source_id")
        for k in range(meta.num_row_groups):
            rg = meta.row_group(k)
            stats = rg.column(idx).statistics
            if stats.min <= ids[0] <= stats.max:
                assert min(ids) >= stats.min and max(ids) <= stats.max
                print(url, k, flush=True)
                # Keep the original offsets but only fetch this row group.
                spans = []
                for j in range(rg.num_columns):
                    c = rg.column(j)
                    if columns and c.path_in_schema not in columns:
                        continue
                    start = c.dictionary_page_offset or c.data_page_offset
                    end = start + c.total_compressed_size
                    if spans and start - spans[-1][1] < 65536:
                        spans[-1][1] = end
                    else:
                        spans.append([start, end])
                # Reuse the recorded footer and a sparse local file.
                import tempfile

                with tempfile.TemporaryFile() as f:
                    f.write(b"PAR1")
                    f.seek(size - len(footer))
                    f.write(footer)
                    for start, end in spans:
                        f.seek(start)
                        for a in range(start, end, 16 * 1024**2):
                            f.write(block(url, a, min(end, a + 16 * 1024**2)))
                    table = pq.ParquetFile(f).read_row_group(
                        k, columns=columns, use_threads=False
                    )
                    result = table.filter(
                        pc.is_in(table["source_id"], value_set=pa.array(ids))
                    ).to_pandas()
                    print(result.source_id.value_counts(), flush=True)
                    assert set(result.source_id) == set(ids)
                    return result
        if ids[0] > stats.max:
            lo = mid + 1
        else:
            hi = mid
    raise ValueError(key)
