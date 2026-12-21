def inject_synthetic_kilonovae_v3(flux_cube, t_btjd, prf_obj, cam, ccd, avoid_xy, sat_mask, M0,
                                  n_inj=224, seed=42, texpo_eff=TEXPO_HR):
    """Inject synthetic GW170817-like transients directly into pixel cube (same RNG sequence as v1/v2c,
    with exact TEXPO_HR/subsample Poisson noise scaling).
    """
    rng = np.random.default_rng(seed + cam * 10 + ccd)
    cube_inj = flux_cube.copy()
    n_t, ny, nx = cube_inj.shape

    bins = np.linspace(16.0, 19.5, 15)
    mags = []
    per_bin = max(1, n_inj // 14)
    for b0, b1 in zip(bins[:-1], bins[1:]):
        mags.extend(rng.uniform(b0, b1, per_bin))
    mags = np.array(mags[:n_inj])

    inj_x, inj_y = [], []
    star_cand_y, star_cand_x = np.nonzero((M0 > 20.0) & (M0 < 500.0) & (~sat_mask))
    attempts = 0
    while len(inj_x) < len(mags) and attempts < 50000:
        attempts += 1
        if len(inj_x) % 2 == 1 and len(star_cand_x) > 100:
            k = int(rng.integers(0, len(star_cand_x)))
            x = float(star_cand_x[k]) + float(rng.uniform(-0.8, 0.8))
            y = float(star_cand_y[k]) + float(rng.uniform(-0.8, 0.8))
        else:
            x = float(rng.uniform(15.0, nx - 15.0))
            y = float(rng.uniform(15.0, ny - 15.0))
        if not (15.0 <= x <= nx - 15.0 and 15.0 <= y <= ny - 15.0):
            continue
        if sat_mask[int(round(y)), int(round(x))]:
            continue
        if len(avoid_xy) > 0:
            d2 = (avoid_xy[:, 0] - x) ** 2 + (avoid_xy[:, 1] - y) ** 2
            if np.min(d2) < 15.0 ** 2:
                continue
        if len(inj_x) > 0:
            d2i = (np.array(inj_x) - x) ** 2 + (np.array(inj_y) - y) ** 2
            if np.min(d2i) < 18.0 ** 2:
                continue
        inj_x.append(x)
        inj_y.append(y)

    n_actual = len(inj_x)
    inj_rows = []
    t0_min = float(t_btjd[0]) + 1.2
    t0_max = float(t_btjd[-1]) - 2.5

    for idx in range(n_actual):
        x, y = inj_x[idx], inj_y[idx]
        m_pk = float(mags[idx])
        t_pk = float(rng.uniform(t0_min, t0_max))
        tau_rise = float(rng.uniform(0.15, 0.85))
        tau_fade = float(rng.uniform(2.0, 7.5))
        f_pk = 10.0 ** (-0.4 * (m_pk - ZP_TESS))
        dt = t_btjd - t_pk
        lc = np.where(dt <= 0.0, np.exp(dt / tau_rise), (1.0 + np.maximum(dt, 0.0) / tau_fade) ** (-1.5))
        lc[dt < -5.0 * tau_rise] = 0.0
        f_t = f_pk * lc

        ix, iy = int(round(x)), int(round(y))
        xa, xb = ix - 6, ix + 7
        ya, yb = iy - 6, iy + 7
        P = prf_obj.stamp(cam, ccd, 45.0 + xa, 1.0 + ya, 13, 13, x - xa, y - ya).astype(np.float32)
        expected = f_t[:, None, None] * P[None, :, :]
        noise_std = np.sqrt(np.maximum(expected, 0.0) / float(texpo_eff))
        cube_inj[:, ya:yb, xa:xb] += expected + rng.normal(0.0, noise_std).astype(np.float32)
        inj_rows.append({
            'inj_id': idx,
            'x_pix': x,
            'y_pix': y,
            't_mag_true': m_pk,
            't_pk_true': t_pk,
            'tau_rise_true': tau_rise,
            'tau_fade_true': tau_fade,
            'f_pk_true': f_pk,
            'on_star': idx % 2 == 1,
        })
