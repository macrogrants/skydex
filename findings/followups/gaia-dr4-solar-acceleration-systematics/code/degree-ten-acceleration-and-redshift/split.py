from tap import *
import concurrent.futures as cf


def piece(i, n, src=query, pre="d"):
    f = pathlib.Path(f"{pre}{n}_{i}.csv")
    if f.exists():
        return True
    q = (
        src
        + f" and c.source_id>={6917529027641081856 * i // n} and c.source_id<{6917529027641081856 * (i + 1) // n}"
    )
    a = time.time()
    try:
        r = requests.post(
            base[:-5] + "sync",
            data=dict(
                REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q, MAXREC=1000000
            ),
            timeout=170,
        )
        print(
            i,
            r.status_code,
            len(r.content),
            round(time.time() - a, 1),
            r.text[:105],
            flush=True,
        )
        if not r.content.startswith(b"source_id,"):
            print(r.text[-330:], flush=True)
            return False
        f.write_bytes(r.content)
        return True
    except Exception as e:
        print(e)
        return False
