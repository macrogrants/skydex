"""Pure-stdlib verification of Harvard plate BH outburst photometry, Garwood rates, and exact period tests."""
import bisect as _bisect
import csv
import math
from pathlib import Path

DATA = Path(__file__).resolve().parent


def read_csv(name):
    with (DATA / name).open(newline="") as f:
        return list(csv.DictReader(f))


def poisson_cdf(k, mu):
    if mu <= 0.0:
        return 1.0 if k >= 0 else 0.0
    return sum(math.exp(-mu + i * math.log(mu) - math.lgamma(i + 1)) for i in range(k + 1))


def bisect(fn, lo, hi, tol=1e-12, max_iter=120):
    flo = fn(lo)
    for _ in range(max_iter):
        mid = 0.5 * (lo + hi)
        fm = fn(mid)
        if fm == 0.0 or hi - lo < tol * max(1.0, abs(mid)):
            return mid
        if (flo < 0) == (fm < 0):
            lo, flo = mid, fm
        else:
            hi = mid
    return 0.5 * (lo + hi)


def garwood_ci(n, years, alpha=0.05):
    if n == 0:
        mu_lo = 0.0
    else:
        mu_lo = bisect(lambda m: (1.0 - poisson_cdf(n - 1, m)) - alpha / 2.0, 1e-12, max(10.0, float(n) + 10.0))
    mu_hi = bisect(lambda m: poisson_cdf(n, m) - alpha / 2.0, max(1e-12, float(n)), max(10.0, float(n) + 20.0 + 10.0 * math.sqrt(max(1, n))))
    return mu_lo / years, mu_hi / years


def binom_pmf(k, n, p):
    if p <= 0.0:
        return 1.0 if k == 0 else 0.0
    if p >= 1.0:
        return 1.0 if k == n else 0.0
    return math.exp(math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1) + k * math.log(p) + (n - k) * math.log(1.0 - p))


def ratio_dist(surveys, r):
    dist = {0: 1.0}
    for n, ts, tl in surveys:
        p = (r * tl) / (ts + r * tl)
        nxt = {}
        for k0, v0 in dist.items():
            for k in range(n + 1):
                nxt[k0 + k] = nxt.get(k0 + k, 0.0) + v0 * binom_pmf(k, n, p)
        dist = nxt
    return dist


def exact_ratio_test(surveys, k_obs):
    def exp_k(log_r):
        d = ratio_dist(surveys, math.exp(log_r))
        return sum(k * v for k, v in d.items())

    log_r = bisect(lambda x: exp_k(x) - k_obs, -10.0, 10.0)
    lo = bisect(lambda x: sum(v for k, v in ratio_dist(surveys, math.exp(x)).items() if k >= k_obs) - 0.025, -10.0, log_r)
    hi = bisect(lambda x: sum(v for k, v in ratio_dist(surveys, math.exp(x)).items() if k <= k_obs) - 0.025, log_r, 10.0)
    d0 = ratio_dist(surveys, 1.0)
    p_high = sum(v for k, v in d0.items() if k >= k_obs)
    p_low = sum(v for k, v in d0.items() if k <= k_obs)
    return math.exp(log_r), math.exp(lo), math.exp(hi), p_high, p_low, min(1.0, 2.0 * min(p_high, p_low))


def compositions(total, m):
    if m == 1:
        yield (total,)
        return
    for x in range(total + 1):
        for rest in compositions(total - x, m - 1):
            yield (x,) + rest


def precompute_survey(rows):
    n_tot = sum(int(r["count"]) for r in rows)
    log_p = [math.log(float(r["period"]) / 12.0) for r in rows]
    years = [float(r["years"]) for r in rows]
    s_obs = sum(int(r["count"]) * lp for r, lp in zip(rows, log_p))
    log_fact_n = math.lgamma(n_tot + 1)
    states = []
    for c in compositions(n_tot, len(rows)):
        lcoef = log_fact_n - sum(math.lgamma(x + 1) for x in c)
        lT = sum(x * math.log(y) for x, y in zip(c, years) if x > 0)
        s = sum(x * lp for x, lp in zip(c, log_p))
        states.append((s, lcoef + lT))
    return n_tot, s_obs, states


def survey_probs(states, beta):
    logs = [base + beta * s for s, base in states]
    mx = max(logs)
    ws = [math.exp(v - mx) for v in logs]
    tot = sum(ws)
    return [w / tot for w in ws]


def exact_slope_test(survey_list):
    pre = [precompute_survey(rows) for rows in survey_list]
    s_obs = sum(p[1] for p in pre)

    def mean_s(beta):
        tot = 0.0
        for _, _, states in pre:
            ps = survey_probs(states, beta)
            tot += sum(p * s for p, (s, _) in zip(ps, states))
        return tot

    order = sorted(range(len(pre[0][2])), key=lambda i: pre[0][2][i][0])
    s0_vals = [pre[0][2][i][0] for i in order]
    s0_base = [pre[0][2][i][1] for i in order]
    states0 = list(zip(s0_vals, s0_base))

    def tails(beta, eps=1e-12):
        p0 = survey_probs(states0, beta)
        pref = [0.0]
        acc = 0.0
        for v in p0:
            acc += v
            pref.append(acc)
        if len(pre) == 1:
            return 1.0 - pref[_bisect.bisect_left(s0_vals, s_obs - eps)], pref[_bisect.bisect_right(s0_vals, s_obs + eps)]
        p1 = survey_probs(pre[1][2], beta)
        p_high = 0.0
        p_low = 0.0
        for q, (s1, _) in zip(p1, pre[1][2]):
            need = s_obs - s1
            p_high += q * (1.0 - pref[_bisect.bisect_left(s0_vals, need - eps)])
            p_low += q * pref[_bisect.bisect_right(s0_vals, need + eps)]
        return p_high, p_low

    b_hat = bisect(lambda b: mean_s(b) - s_obs, -3.0, 3.0, tol=1e-9)
    b_lo = bisect(lambda b: tails(b)[0] - 0.025, -3.0, b_hat, tol=1e-8)
    b_hi = bisect(lambda b: tails(b)[1] - 0.025, b_hat, 3.0, tol=1e-8)
    ph0, pl0 = tails(0.0)
    ph_m05, _ = tails(-0.5)
    return b_hat, b_lo, b_hi, ph0, pl0, min(1.0, 2.0 * min(ph0, pl0)), ph_m05


def main():
    inc = read_csv("inclusive_sample.csv")
    rates = {r["case"]: r for r in read_csv("inclusive_rates.csv")}
    multi_rates = {(r["survey"], r["group"]): r for r in read_csv("rates.csv")}
    comps = {(r["case"], r["model"]): r for r in read_csv("inclusive_comparisons.csv")}
    ptests = {r["case"]: r for r in read_csv("power_tests.csv")}
    ephot = read_csv("event_photometry.csv")
    evts = {(r["key"], r["start"]): r for r in read_csv("events.csv")}

    opt = [r for r in inc if r["survey"] == "opt"]
    bat = [r for r in inc if r["survey"] == "bat"]
    assert len(opt) == 9 and len(bat) == 7
    n_opt = sum(int(r["count"]) for r in opt)
    t_opt = sum(float(r["years"]) for r in opt)
    assert n_opt == 8 and sum(int(r["count"]) for r in bat) == 2

    lo95, hi95 = garwood_ci(n_opt, t_opt, 0.05)
    lo68, hi68 = garwood_ci(n_opt, t_opt, 0.32)
    base = rates["base"]
    assert abs(t_opt - float(base["years"])) < 1e-6
    assert abs(lo95 - float(base["lo95"])) < 1e-6 and abs(hi95 - float(base["hi95"])) < 1e-6
    assert abs(lo68 - float(base["lo68"])) < 1e-6 and abs(hi68 - float(base["hi68"])) < 1e-6

    m_all = multi_rates[("opt", "all")]
    mlo95, mhi95 = garwood_ci(int(m_all["N"]), float(m_all["years"]), 0.05)
    assert abs(mlo95 - float(m_all["lo95"])) < 1e-6 and abs(mhi95 - float(m_all["hi95"])) < 1e-6

    def split_ts_tl(rows):
        ts = sum(float(r["years"]) for r in rows if r["long"] == "False")
        tl = sum(float(r["years"]) for r in rows if r["long"] == "True")
        return (sum(int(r["count"]) for r in rows), ts, tl), sum(int(r["count"]) for r in rows if r["long"] == "True")

    s_opt, k_opt = split_ts_tl(opt)
    s_bat, k_bat = split_ts_tl(bat)
    R, Rlo, Rhi, _, _, Rp2 = exact_ratio_test([s_opt, s_bat], k_opt + k_bat)
    rc = comps[("base", "ratio")]
    assert abs(R - float(rc["estimate"])) < 1e-6 and abs(Rlo - float(rc["lower"])) < 1e-5
    assert abs(Rhi - float(rc["upper"])) < 1e-4 and abs(Rp2 - float(rc["p_two"])) < 1e-6

    b_hat, b_lo, b_hi, _, _, bp2, tail_m05 = exact_slope_test([opt, bat])
    sc = comps[("base", "slope")]
    assert abs(b_hat - float(sc["estimate"])) < 1e-5 and abs(b_lo - float(sc["lower"])) < 1e-5
    assert abs(b_hi - float(sc["upper"])) < 1e-5 and abs(bp2 - float(sc["p_two"])) < 1e-6
    assert abs(tail_m05 - float(ptests["base"]["tail_at_-0.5"])) < 1e-6

    _, _, _, _, _, _, tail_plates = exact_slope_test([opt])
    assert abs(tail_plates - float(ptests["plates"]["tail_at_-0.5"])) < 1e-6

    no2_opt = [r for r in opt if r["key"] not in ("V404Cyg", "V1033Sco")]
    no2_bat = [r for r in bat if r["key"] not in ("V404Cyg", "V1033Sco")]
    _, _, _, _, _, _, tail_no2 = exact_slope_test([no2_opt, no2_bat])
    assert abs(tail_no2 - float(ptests["both_except_gro_v404"]["tail_at_-0.5"])) < 1e-6

    qz = [r for r in ephot if r["key"] == "QZVul"][0]
    j06 = [r for r in ephot if r["key"] == "J0637"][0]
    gu = [r for r in ephot if r["key"] == "GUMus" and r["n"] == "8"][0]
    assert abs(float(qz["B"]) - 16.6696) < 1e-3 and abs(float(j06["B"]) - 16.3727) < 1e-3 and abs(float(gu["B"]) - 14.5812) < 1e-3
    assert evts[("QZVul", "1925-09-09")]["as_high"] == "0" and evts[("J0637", "1940-02-11")]["as_high"] == "0" and evts[("GUMus", "1923-03-25")]["as_high"] == "1"

    print("=== Harvard Plate BH Outbursts & Astra Rate Verification ===")
    print(f"Inclusive optical: {n_opt} / {t_opt:.2f} yr -> rate {n_opt/t_opt:.5f} yr^-1 (1 / {t_opt/n_opt:.2f} yr, 95% {1/hi95:.2f}-{1/lo95:.2f} yr, 68% {1/hi68:.2f}-{1/lo68:.2f} yr)")
    print(f"Multi-night only:  {m_all['N']} / {float(m_all['years']):.2f} yr -> 1 / {float(m_all['interval']):.2f} yr (95% {1/mhi95:.2f}-{1/mlo95:.2f} yr)")
    print(f"Exact long/short ratio R = {R:.4f} (95% {Rlo:.4f}-{Rhi:.4f}, two-sided p = {Rp2:.6f})")
    print(f"Exact conditional slope beta = {b_hat:+.4f} (95% {b_lo:+.4f} to {b_hi:+.4f}, two-sided p = {bp2:.6f})")
    print(f"sqrt(P) upper tail (beta=-0.5): joint={tail_m05:.6f}, plates={tail_plates:.6f}, drop V404+GRO={tail_no2:.4f}")
    print(f"Equiv B: QZ Vul={float(qz['B']):.2f} (W={float(evts[('QZVul','1925-09-09')]['W']):.2f}, 0/{evts[('QZVul','1925-09-09')]['nctrl']}), MAXI J0637-430={float(j06['B']):.2f} (W={float(evts[('J0637','1940-02-11')]['W']):.2f}, 0/{evts[('J0637','1940-02-11')]['nctrl']}), GU Mus={float(gu['B']):.2f} (W={float(evts[('GUMus','1923-03-25')]['W']):.2f}, {evts[('GUMus','1923-03-25')]['as_high']}/{evts[('GUMus','1923-03-25')]['nctrl']})")
    print("ALL ASSERTIONS PASSED.")


if __name__ == "__main__":
    main()
