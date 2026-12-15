"""Statistics for a control set: per config, share of clones in a QS episode now (qsclass), the |phi|<90 window
containing the present and its turning points (the criterion of the Zenodo 24554629 note), and phi now."""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qsclass as C
obj, P = sys.argv[1], sys.argv[2]
cfgs = sys.argv[3].split(',') if len(sys.argv) > 3 else ['base', 'host', '6', '5']
tag = obj.replace(' ', '_').replace('/', '_')
out = {}
for c in cfgs:
    t, D, names = C.load(f'ctrl/{tag}_{c}_fwd.npz', f'ctrl/{tag}_{c}_bwd.npz')
    res = C.classify_all(t, D, names, Pzones=(P,))
    i0 = np.searchsorted(t, 0.0); dt = t[1] - t[0]
    now = []; win = []; ntp = []; phi0 = []; qsfrac = []
    for j in range(5, D['a'].shape[1]):
        nm = str(names[j - 5]); eps = res[(nm, P)]['episodes']
        now.append(any(e['t0'] <= 0 <= e['t1'] for e in eps))
        ph = C.phi_of(D, j, P); ok = np.isfinite(ph)
        ps = C.smooth(np.where(ok, ph, 0), int(C.SM[P] / dt))
        phi0.append(np.degrees(ps[i0]))
        inw = np.abs(ps) < np.radians(90)
        if inw[i0]:
            lo = i0
            while lo > 0 and inw[lo - 1]: lo -= 1
            hi = i0
            while hi < len(t) - 1 and inw[hi + 1]: hi += 1
            win.append((t[lo], t[hi]))
            u = np.unwrap(ps[lo:hi + 1]); tp = C_tp = 0
            # turning points with 8 deg hysteresis (as in the note)
            import qsclass
            from math import radians
            tps = []
            imax = imin = 0; dirn = 0; R = radians(8)
            for k in range(1, len(u)):
                if dirn == 0:
                    if u[k] > u[imax]: imax = k
                    if u[k] < u[imin]: imin = k
                    if u[imax] - u[k] > R: tps.append(imax); dirn = -1; imin = k
                    elif u[k] - u[imin] > R: tps.append(imin); dirn = 1; imax = k
                elif dirn == 1:
                    if u[k] > u[imax]: imax = k
                    elif u[imax] - u[k] > R: tps.append(imax); dirn = -1; imin = k
                else:
                    if u[k] < u[imin]: imin = k
                    elif u[k] - u[imin] > R: tps.append(imin); dirn = 1; imax = k
            ntp.append(len([q for q in tps if 0 < q < len(u) - 1]))  # window edges are not turning points
        else:
            win.append(None); ntp.append(0)
        # fraction of +-20 kyr spent in QS episodes
        tot = sum(min(e['t1'], 20000) - max(e['t0'], -20000) for e in eps if e['t1'] > -20000 and e['t0'] < 20000)
        qsfrac.append(max(tot, 0) / 40000)
    n = len(now); w = [x for x in win if x]
    r = dict(n=n, qs_now=int(sum(now)), in90_now=len(w), in90_tp1=int(sum(1 for x, k in zip(win, ntp) if x and k >= 1)),
             in90_tp3=int(sum(1 for x, k in zip(win, ntp) if x and k >= 3)),
             win_start_med=float(np.median([x[0] for x in w])) if w else None,
             win_end_med=float(np.median([x[1] for x in w])) if w else None,
             win_end_rng=[float(min(x[1] for x in w)), float(max(x[1] for x in w))] if w else None,
             phi0_med=float(np.median(phi0)), qsfrac_med=float(np.median(qsfrac)))
    out[c] = r
    print(obj, P, c, json.dumps(r))
json.dump(out, open(f'ctrl/{tag}_stats.json', 'w'), indent=1)
