import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import json
import pandas as pd

# Copies step-zero separators into thresholds.json and appends the dated
# Amendment A1 to RULES.md. Run BEFORE 02_fractions.py; separators are
# not read by any fraction code until this file exists.
S = pd.read_csv("work/muse_quench/results/stepzero_summary.csv", dtype={"prog": str})
th = {"date_frozen": "2026-12-12", "source": "01_stepzero.py output, frozen by 01b_freeze.py before fractions",
      "colours": {}}
lines = []
for r in S.itertuples():
    k = f"{r.prog}|{r.colour}"
    th["colours"][k] = {
        "separator": float(r.separator), "bimodal": bool(r.bimodal),
        "sep_source": str(r.sep_source), "is_primary": bool(r.is_primary),
        "valley_ratio": float(r.valley_ratio),
        "peak1_mag": float(r.peak1_mag), "peak2_mag": float(r.peak2_mag),
        "valley_mag": float(r.valley_mag),
        "gmm_mu_lo": float(r.gmm_mu_lo), "gmm_mu_hi": float(r.gmm_mu_hi),
        "gmm_w_lo": float(r.gmm_w_lo), "gmm_w_hi": float(r.gmm_w_hi),
        "gmm_crossing": float(r.gmm_crossing), "n_stepzero": int(r.n),
    }
    if str(r.bimodal) in ("True", "true") or r.bimodal is True:
        lines.append("- %s %s: separator %.3f mag (%s), bimodal=%s, valley/peak=%.3f, peaks %.2f/%.2f, valley %.2f, GMM mu %.2f/%.2f w %.2f/%.2f crossing %.3f, n=%d"
                     % (r.prog, r.colour, r.separator, r.sep_source, r.bimodal, r.valley_ratio,
                        r.peak1_mag, r.peak2_mag, r.valley_mag, r.gmm_mu_lo, r.gmm_mu_hi,
                        r.gmm_w_lo, r.gmm_w_hi, r.gmm_crossing, int(r.n)))
    else:
        lines.append("- %s %s: separator %.3f mag (%s), bimodal=%s (no qualifying second local peak; single peak at %.2f mag), GMM mu %.2f/%.2f w %.2f/%.2f crossing %.3f, n=%d"
                     % (r.prog, r.colour, r.separator, r.sep_source, r.bimodal,
                        r.peak1_mag, r.gmm_mu_lo, r.gmm_mu_hi,
                        r.gmm_w_lo, r.gmm_w_hi, r.gmm_crossing, int(r.n)))
with open("work/muse_quench/thresholds.json", "w") as f:
    json.dump(th, f, indent=1, sort_keys=True)

amend = ("\n## Amendment A1 (2026-12-12, after step-zero, BEFORE any fractions)\n"
         "Step-zero (01_stepzero.py) run under the frozen algorithm above; separators frozen by\n"
         "01b_freeze.py into thresholds.json. Fractions code (02+) reads only thresholds.json.\n"
         + "\n".join(lines) + "\n")
with open("work/muse_quench/RULES.md", "a") as f:
    f.write(amend)
print("wrote thresholds.json and appended Amendment A1")
print(json.dumps(th, indent=1, sort_keys=True))
