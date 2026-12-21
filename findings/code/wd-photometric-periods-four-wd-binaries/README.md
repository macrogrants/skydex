# `wd-photometric-periods-four-wd-binaries`

Catalogue-batch bundle for four periodic white-dwarf binary candidates from the Gaia DR4 + TESS + ZTF white-dwarf variability sweep (excluding `UCAC4 550-000280`, released standalone, and two targets dropped because Gaia DR4 `vari_short_timescale` already publishes their periods: `TIC 1052091518` / `Gaia DR3 6102602310856841088` with `ECL` class, and one target whose DR4 period was confirmed within `1.4σ`).

## Files

- `table.csv` — One row per object with catalogue IDs, coordinates, fitted constant `G` (`gaia_g_mean_mag`), joint `P ± σ`, `T0` (`BJD_TDB`), first 2027 minimum, error-scaled `Gaia G` and `TESS` amplitudes, detecting instruments, claim level (`new` / `alias-correction`), prior literature, key caveat, and `photometry.csv` SHA-256 receipt.
- `verify.py` — Runs each of the four component bundles' `verify.py --json` scripts and asserts exact agreement with `table.csv` (Gaia DR3/TIC IDs, `gaia_g_mean_mag`, `P`, `σ_P`, `P_hr`, `T0`, first 2027 min, `Gaia G` `a1`, bundle `TESS` `a1`) and the SHA-256 receipts below.

## Reproduction

Once staged alongside the four component bundle folders under `findings/code/`:

```bash
python3 findings/code/wd-photometric-periods-four-wd-binaries/verify.py
```

Pass `--jobs 1` on laptops to avoid four concurrent ~16–25 min permutation runs. Before staging, pass `--code-root` pointing to the directory containing the four component bundle folders.

## Component Bundle `photometry.csv` SHA-256 Checksums

| Bundle slug | Size (bytes) | `photometry.csv` SHA-256 |
|---|---:|---|
| `tic-632386014-wd-binary` | 256715 | `025c5e64794711a1fef07dacae45b8f1e8d4149c702cb56c28f3b886cbe1b690` |
| `galex-j103039-275438-wd-binary` | 295813 | `de40858dab993ad62a746ed773765650b89afc4b2732af950a18f4ab02f25772` |
| `galex-j233155-471754-wd-binary` | 392177 | `fd12e3ecc9f371d712ea980311eee1df7a55db6872881ea171305e7de400a7ea` |
| `galex-j233031-520005-wd-binary` | 313922 | `ac3b32c0f4e3773bb49c82cb5b6e2c04cff6e6144f9ff68ef92d2cbd510c1401` |
