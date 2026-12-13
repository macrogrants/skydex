#!/usr/bin/env python3
"""Load-gated 2-worker pipeline orchestrator for `gal_lsb_ring`:
  1. Runs `02b_supplement_lsb_known.py` (if not already completed) so all known UDG/LSB/ring catalogs are ready.
  2. Streams each field with `03_stream_cells.py` using at most 2 concurrent single-threaded workers
     gated on 1-min `/proc/loadavg < 25.5` under `nice -n 19 ionice -c3`.
  3. Immediately after a field's 2 streaming workers complete, runs `04_channel_a_udg.py <field_tag>`
     and removes temporary `work/cells/<field_tag>/*.npz` block files so peak disk stays < 1.2 GB!
  4. Aggregates `channel_a_all_fields_summary.csv` and runs `05_channel_b_ring.py` across all fields.
"""
from __future__ import annotations

import os
for _k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "BLIS_NUM_THREADS",
):
    os.environ[_k] = "1"

import json
import pathlib
import shutil
import subprocess
import sys
import time
import pandas as pd

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT_ROOT / "agy" / "common"))
from agy_lib import single_thread_env, wait_for_load_gate

WORK_DIR = PROJECT_ROOT / "agy" / "gal_lsb_ring" / "work"
CODE_DIR = PROJECT_ROOT / "agy" / "gal_lsb_ring" / "code"
LOG_DIR = WORK_DIR / "logs_stream"
LOG_DIR.mkdir(parents=True, exist_ok=True)

FIELDS_ORDER = [
    "F1060_Fornax",
    "F1023_207p50",
    "F1023_220p54",
    "F1093_255p34",
    "F1009_075m57",
    "F1062_EDFS",
    "F1009_245p55",
    "F1009_165p72",
    "F1009_255p34",
    "F1009_239p55",
    "F1084_NEP",
    "F1049_COSMOS",
]


def run_single_gated(py: str, script: pathlib.Path, args: list[str], log_path: pathlib.Path, label: str) -> int:
    ld = wait_for_load_gate(25.5, label=label)
    print(f"[orch] starting {label} (load1m={ld:.2f}) -> {log_path.name}", flush=True)
    with open(log_path, "w", encoding="utf-8") as fh:
        p = subprocess.run(
            ["nice", "-n", "19", "ionice", "-c3", py, str(script)] + args,
            cwd=str(PROJECT_ROOT),
            env=single_thread_env(),
            stdout=fh,
            stderr=subprocess.STDOUT,
        )
    print(f"[orch] finished {label} rc={p.returncode}", flush=True)
    return p.returncode


def main() -> None:
    t0 = time.time()
    py = str(PROJECT_ROOT / ".venv" / "bin" / "python")
    env = single_thread_env()

    if not (WORK_DIR / "masks" / "supplement_known_audit.json").exists():
        run_single_gated(py, CODE_DIR / "02b_supplement_lsb_known.py", [], LOG_DIR / "02b_supplement.log", "02b_supplement")

    fields = sys.argv[1:] if len(sys.argv) > 1 else FIELDS_ORDER

    for f_i, ftag in enumerate(fields, 1):
        done_a_json = WORK_DIR / "channel_a" / ftag / "field_summary.json"
        ring_dir = WORK_DIR / "ring_cells" / ftag
        if ftag != "F1049_COSMOS" and done_a_json.exists() and ring_dir.exists() and any(ring_dir.glob("*.npz")):
            print(f"[orch] ({f_i}/{len(fields)}) {ftag} already processed, skipping", flush=True)
            continue

        # Launch worker 0 and worker 1 (max 2 concurrent single-threaded workers!)
        procs = []
        for wi in (0, 1):
            label = f"{ftag}_w{wi}"
            ld = wait_for_load_gate(25.5, label=label)
            fh = open(LOG_DIR / f"{label}.log", "w", encoding="utf-8")
            cmd = ["nice", "-n", "19", "ionice", "-c3", py, str(CODE_DIR / "03_stream_cells.py"), ftag, str(wi), "2"]
            p = subprocess.Popen(cmd, cwd=str(PROJECT_ROOT), env=env, stdout=fh, stderr=subprocess.STDOUT)
            procs.append((label, p, fh))
            print(f"[orch] ({f_i}/{len(fields)}) launched {label} pid={p.pid} load1m={ld:.2f}", flush=True)
            time.sleep(0.5)

        for label, p, fh in procs:
            rc = p.wait()
            fh.close()
            print(f"[orch] completed {label} rc={rc} elapsed={time.time()-t0:.0f}s", flush=True)

        # Immediately run Channel A mosaic + UDG analysis on this field and delete raw cell block cache!
        if ftag != "F1049_COSMOS":
            rc_a = run_single_gated(
                py, CODE_DIR / "04_channel_a_udg.py", [ftag],
                LOG_DIR / f"04_udg_{ftag}.log", f"04_udg_{ftag}"
            )
            if rc_a == 0 and done_a_json.exists():
                cdir = WORK_DIR / "cells" / ftag
                if cdir.exists():
                    shutil.rmtree(cdir)
                    print(f"[orch] cleaned temporary cell cache {cdir.name} (disk hygiene < 3 GB)", flush=True)
        else:
            cdir = WORK_DIR / "cells" / ftag
            if cdir.exists():
                shutil.rmtree(cdir)

    # Aggregate Channel A field summaries
    sum_rows = []
    for ftag in FIELDS_ORDER:
        jp = WORK_DIR / "channel_a" / ftag / "field_summary.json"
        if jp.exists():
            sum_rows.append(json.loads(jp.read_text(encoding="utf-8")))
    if sum_rows:
        pd.DataFrame(sum_rows).to_csv(WORK_DIR / "channel_a" / "channel_a_all_fields_summary.csv", index=False)

    # Run Channel B ring aggregator + multi-band analyzer across all fields
    run_single_gated(py, CODE_DIR / "05_channel_b_ring.py", [], LOG_DIR / "05_channel_b_ring.log", "05_channel_b_ring")
    print(f"[orch] FULL PIPELINE COMPLETE in {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
