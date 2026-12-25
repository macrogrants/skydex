"""Optional new nested-sampling run, independent of the archived summaries."""

import argparse
from pathlib import Path

import numpy as np
from dynesty import NestedSampler
from model import data, lnL, pt


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new .npz path")
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--nlive", type=int, default=1000)
    parser.add_argument("--walks", type=int, default=140)
    parser.add_argument("--no-hg", action="store_true")
    parser.add_argument("--no-2019", action="store_true")
    parser.add_argument("--smoke", action="store_true", help="quick software test only")
    opt = parser.parse_args()
    if opt.output.suffix != ".npz" or opt.output.exists():
        parser.error("use a new .npz path")
    S = data("ccd", hg=not opt.no_hg, skip2019=opt.no_2019)
    sampler = NestedSampler(
        lambda q: lnL(q, S),
        lambda u: pt(u, S),
        11,
        nlive=50 if opt.smoke else opt.nlive,
        sample="rwalk",
        walks=opt.walks,
        bound="multi",
        periodic=[3, 5, 6],
        rstate=np.random.default_rng(opt.seed),
    )
    sampler.run_nested(
        dlogz=0.1,
        maxcall=6000000,
        maxiter=10 if opt.smoke else None,
        print_progress=not opt.smoke,
    )
    r = sampler.results
    with opt.output.open("xb") as f:
        np.savez_compressed(
            f,
            x=r.samples_equal(rstate=np.random.default_rng(1)),
            logz=r.logz[-1],
            elogz=r.logzerr[-1],
            lmax=r.logl.max(),
            ncall=np.sum(r.ncall),
        )
    if opt.smoke:
        print("Smoke test only. These draws are unsuitable for inference.")


if __name__ == "__main__":
    run()
