"""Statistics of the 100 Myr fate runs (forward and backward) for 2025 NM236.
Usage: fate_stats.py runs/fate_f0.npz,runs/fate_f1.npz runs/fate_b0.npz,runs/fate_b1.npz out.json"""
import sys, json, numpy as np
def load(lst):
    D = [np.load(p) for p in lst.split(',')]
    t = np.abs(D[0]['t']); cat = lambda k: np.concatenate([d[k] for d in D], axis=-1)
    return t, cat('a'), cat('e'), cat('inc'), cat('q'), cat('rem_t'), cat('rem_why')
def first(t, mask):
    idx = np.argmax(mask, axis=0); has = mask.any(axis=0)
    return np.where(has, t[idx], np.nan)
out = {}
for lab, lst in (('forward', sys.argv[1]), ('backward', sys.argv[2])):
    t, a, e, inc, q, rt, rw = load(lst); K = a.shape[1]
    alive = np.isfinite(a)
    life = np.where(np.isfinite(rt), np.abs(rt), np.nan)
    surv = {f'{T:g} Myr': int(alive[np.searchsorted(t, T * 1e6) - 1].sum()) for T in (0.1, 0.5, 1, 2, 5, 10, 20, 50, 100)}
    tq52 = first(t, q < 5.2); tq25 = first(t, q < 2.5); tq13 = first(t, q < 1.3)
    ta30 = first(t, a > 30.1)
    tleaveSat = first(t, np.abs(a - 9.55) > 2)  # coarse; 1-kyr samples
    pc = lambda x: [round(float(v), 4) for v in np.nanpercentile(x, [16, 50, 84])] if np.isfinite(x).any() else None
    r = dict(n=K, removed=int(np.isfinite(rt).sum()), removed_far=int((rw == 1).sum()), removed_sun=int((rw == 2).sum()), still_bound_at_end=int(alive[-1].sum()),
             survivors=surv, lifetime_myr_16_50_84=pc(life / 1e6), median_lifetime_myr=float(np.nanmedian(np.where(np.isfinite(life), life, t[-1]) / 1e6)),
             frac_q_lt_5p2=float(np.isfinite(tq52).mean()), t_q_lt_5p2_kyr=pc(tq52 / 1e3),
             frac_q_lt_2p5=float(np.isfinite(tq25).mean()), t_q_lt_2p5_kyr=pc(tq25 / 1e3),
             frac_q_lt_1p3=float(np.isfinite(tq13).mean()),
             frac_a_gt_30=float(np.isfinite(ta30).mean()), t_a_gt_30_kyr=pc(ta30 / 1e3),
             nominal=dict(removed_at_myr=None if np.isnan(rt[0]) else float(abs(rt[0]) / 1e6), why=int(rw[0]), first_q_lt_5p2_kyr=None if np.isnan(tq52[0]) else float(tq52[0] / 1e3), first_a_gt_30_kyr=None if np.isnan(ta30[0]) else float(ta30[0] / 1e3)))
    # fraction of clone-time (while bound) spent in regions
    m = alive
    reg = dict(centaur=((q > 5.2) & (a < 30.1)), jfc_like=(q <= 5.2), beyond_neptune=(a >= 30.1) & (q > 5.2))
    tot = m.sum()
    r['time_share_while_bound'] = {k: round(float((v & m).sum() / tot), 3) for k, v in reg.items()}
    out[lab] = r
    print(lab, json.dumps(r, indent=1))
json.dump(out, open(sys.argv[3], 'w'), indent=1)
