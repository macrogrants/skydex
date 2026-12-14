#!/usr/bin/env python3
"""Inventory + frozen selection ONLY for muse_lmcpsfspatial (1018 + 1006).
No catalogue shape content is read. Lists public L4 direct catalogue keys
(excluding _p_ pixel tables), applies the frozen RULES.md (2026-12-14)
selection verbatim, and fetches the wfi01 _wcs.asdf header only for
selected exposures to log dates/pointing/roll (metadata only).
Run from the project root."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import io, json, sys
from collections import Counter, defaultdict
sys.path.insert(0, "code")
from s3util import ls  # noqa: E402
import requests  # noqa: E402

WORK = "work/muse_lmcpsfspatial"
os.makedirs(WORK, exist_ok=True)
BUCKET = "https://stpubdata.s3.amazonaws.com/"
IMAGING1006 = {"f062", "f087", "f106", "f129", "f146", "f158", "f184", "f213"}


def even_indices(n, k):
    if n <= 0:
        return []
    if k == 1 or n == 1:
        return [0]
    idx = []
    for i in range(k):
        j = int(round(i * (n - 1) / (k - 1)))
        if j not in idx:
            idx.append(j)
    return idx


def fetch_wcs(key, sess):
    r = sess.get(BUCKET + key, timeout=120)
    if r.status_code not in (200, 206):
        raise IOError(f"HTTP {r.status_code} for {key}")
    import asdf
    with asdf.open(io.BytesIO(r.content)) as af:
        m = af["roman"]["meta"]
        return dict(
            start=str(m["exposure"]["start_time"]), end=str(m["exposure"]["end_time"]),
            filt=str(m["instrument"]["optical_element"]),
            ra_ref=float(m["wcsinfo"]["ra_ref"]), dec_ref=float(m["wcsinfo"]["dec_ref"]),
            roll_ref=float(m["wcsinfo"]["roll_ref"]),
            target_ra=float(m["pointing"]["target_ra"]), target_dec=float(m["pointing"]["target_dec"]))


def main():
    lines = []
    all_rows = []
    selected_exps = {}  # exp -> (prog, grp, seg, raw_filt)
    for prog in ("1018", "1006"):
        _, keys = ls(f"roman/public/{prog}/L4/")
        cats = [(k, m, s) for k, m, s in keys if k.endswith("_cat.parquet") and "_p_" not in k]
        rows = []
        for k, m, s in cats:
            base = os.path.basename(k)[:-len("_cat.parquet")]
            parts = base.rsplit("_", 2)
            if len(parts) != 3:
                lines.append(f"UNPARSED {k}")
                continue
            exp, det, filt = parts
            rows.append(dict(key=k, prog=prog, exp=exp, det=det, filt=filt.lower(),
                             size=s, modified=m, grp="", seg="", selected=False))
        lines.append(f"program {prog}: L4 direct cat keys {len(rows)} total {sum(r['size'] for r in rows)/1e9:.2f} GB")
        lines.append(f"  keys per filt: {dict(sorted(Counter(r['filt'] for r in rows).items()))}")
        exps_by = defaultdict(set)
        for r in rows:
            exps_by[(r["filt"], r["exp"])].add(r["det"])
        all_exp = sorted({r["exp"] for r in rows})
        lines.append(f"  exposures: {len(all_exp)}; dets per exp min {min((len(v) for v in exps_by.values()), default=0)}")

        if prog == "1018":
            for seg_name, prefix, grp in (("E1", "r0101801003", "F146E1"), ("E2", "r0101802001", "F146E2")):
                exps = sorted(e for e in all_exp if e.startswith(prefix))
                lines.append(f"  epoch {seg_name} ({prefix}*): {len(exps)} exposures")
                sel = [exps[j] for j in even_indices(len(exps), 12)]
                lines.append(f"    selected {len(sel)} evenly spaced (indices {even_indices(len(exps), 12)}): {sel}")
                for e in sel:
                    selected_exps[e] = (prog, grp, seg_name, "f146")
            other = sorted(e for e in all_exp if not (e.startswith("r0101801003") or e.startswith("r0101802001")))
            lines.append(f"  other-segment exposures excluded by frozen rule: {len(other)} {other[:5]}")
            for r in rows:
                if r["exp"].startswith("r0101801003"):
                    r["grp"], r["seg"] = "F146E1", "E1"
                elif r["exp"].startswith("r0101802001"):
                    r["grp"], r["seg"] = "F146E2", "E2"
        else:
            out_tokens = sorted({r["filt"] for r in rows if r["filt"] not in IMAGING1006})
            lines.append(f"  out-of-scope filt tokens (excluded): {out_tokens}")
            groups = defaultdict(list)
            for e in all_exp:
                f = next(r["filt"] for r in rows if r["exp"] == e)
                if f not in IMAGING1006:
                    continue
                seg = e[10] if len(e) > 10 else "?"
                groups[(f, seg)].append(e)
            for (f, seg), exps in sorted(groups.items()):
                exps.sort()
                # frozen rule wording: indices 0, (N-1)//2, N-1
                idx = sorted({0, (len(exps) - 1) // 2, len(exps) - 1}) if exps else []
                sel = [exps[j] for j in idx]
                lines.append(f"  {f.upper()} seg{seg}: {len(exps)} exposures, selected {len(sel)} at {idx}: {sel}")
                for e in sel:
                    selected_exps[e] = (prog, f.upper(), seg, f)
            for r in rows:
                if r["filt"] in IMAGING1006:
                    r["grp"] = r["filt"].upper()
                    r["seg"] = r["exp"][10] if len(r["exp"]) > 10 else "?"
        for r in rows:
            if r["exp"] in selected_exps:
                r["selected"] = True
                r["grp"] = selected_exps[r["exp"]][1]
        all_rows.extend(rows)

    sel_rows = [r for r in all_rows if r["selected"]]
    sel_exp_set = sorted({r["exp"] for r in sel_rows})
    lines.append(f"TOTAL selected: {len(sel_exp_set)} exposures, {len(sel_rows)} cat files, "
                 f"full-file bytes {sum(r['size'] for r in sel_rows)/1e9:.2f} GB (range reads fetch part)")
    lines.append(f"selected exposures sorted: {sel_exp_set}")
    with open(f"{WORK}/cat_keys.json", "w") as fh:
        json.dump(all_rows, fh)
    with open(f"{WORK}/inventory.txt", "w") as fh:
        fh.write("\n".join(lines) + "\n")

    # wcs metadata for selected exposures only (dates/pointings/rolls; no shapes)
    sess = requests.Session()
    sess.headers["User-Agent"] = "python-requests"
    wlines = []
    for e in sel_exp_set:
        prog, grp, seg, raw_filt = selected_exps[e]
        key = f"roman/public/{prog}/L2/{e}_wfi01_{raw_filt}_wcs.asdf"
        try:
            w = fetch_wcs(key, sess)
            wlines.append(f"{e}\t{prog}\t{grp}\tseg={seg}\t{w['start']}\t{w['end']}\t{w['filt']}\t"
                          f"ra={w['ra_ref']:.6f} dec={w['dec_ref']:.6f} roll={w['roll_ref']:.3f} "
                          f"target={w['target_ra']:.6f},{w['target_dec']:.6f}")
        except Exception as ex:
            wlines.append(f"{e}\t{prog}\t{grp}\tseg={seg}\tWCS_FAIL {ex!r}")
    with open(f"{WORK}/selected_wcs.txt", "w") as fh:
        fh.write("\n".join(wlines) + "\n")
    lines.append(f"wcs metadata fetched for {len(wlines)} selected exposures -> selected_wcs.txt")
    with open(f"{WORK}/inventory.txt", "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines), flush=True)
    print("INVENTORY_DONE")


if __name__ == "__main__":
    main()
