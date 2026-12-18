import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np

def finite(x):
    try: return x is not None and np.isfinite(float(x))
    except Exception: return False

def verdict_of(row):
    """gaia4spec class order. row keys: in_qso,in_gal,in_gumq,in_gumg,ap_pS,ap_pG,ap_pQ,
    q_pQ,q_pG,g_pG,g_pQ,z_qsoc,z_gal_ugc. Returns (cls, z, zkind)."""
    in_q = bool(row.get("in_qso") or row.get("in_gumq"))
    in_g = bool(row.get("in_gal") or row.get("in_gumg"))
    pq = float(row["q_pQ"]) if finite(row.get("q_pQ")) else (1.0 if row.get("in_gumq") else 0.0)
    pg_q = float(row["q_pG"]) if finite(row.get("q_pG")) else 0.0
    pgal = float(row["g_pG"]) if finite(row.get("g_pG")) else (1.0 if row.get("in_gumg") else 0.0)
    pq_g = float(row["g_pQ"]) if finite(row.get("g_pQ")) else 0.0
    pS = float(row["ap_pS"]) if finite(row.get("ap_pS")) else np.nan
    pGa = float(row["ap_pG"]) if finite(row.get("ap_pG")) else np.nan
    pQa = float(row["ap_pQ"]) if finite(row.get("ap_pQ")) else np.nan
    if in_q and in_g:
        # combined probs: use max evidence per class
        QP = max(pq, pq_g); GP = max(pgal, pg_q)
        if abs(QP-GP) <= 0.1:
            z = row.get("z_qsoc") if finite(row.get("z_qsoc")) else row.get("z_gal_ugc")
            return "BOTH/AMBIG", (float(z) if finite(z) else np.nan), ("qsoc" if finite(row.get("z_qsoc")) else "ugc")
        if QP > GP:
            return "QSO", (float(row["z_qsoc"]) if finite(row.get("z_qsoc")) else np.nan), "qsoc"
        return "GALAXY", (float(row["z_gal_ugc"]) if finite(row.get("z_gal_ugc")) else np.nan), "ugc"
    if in_q:
        return "QSO", (float(row["z_qsoc"]) if finite(row.get("z_qsoc")) else np.nan), "qsoc"
    if in_g:
        return "GALAXY", (float(row["z_gal_ugc"]) if finite(row.get("z_gal_ugc")) else np.nan), "ugc"
    if finite(pS) and pS > 0.9 and finite(pGa) and finite(pQa) and (pGa+pQa) < 0.1:
        return "STELLAR", np.nan, ""
    return "NONE", np.nan, ""

def novelty_pre(row, roman_sep, roman_mag):
    """Frozen criteria (1)+(2) only (Skydex/dedupe applied later). row: verdict cls etc.
    Requires QSO class, pQ>=0.5 in qso table (or gum_qso only with pQ treated 1.0 via row q_pQ),
    finite z_qsoc + zprob>=0.5, roman sep<=1.0, 15<=mag<=25."""
    if row.get("cls") != "QSO": return False
    if not finite(row.get("q_pQ")) or float(row["q_pQ"]) < 0.5: return False
    if finite(row.get("q_pG")) and float(row["q_pQ"]) < float(row["q_pG"]): return False
    if not finite(row.get("z_qsoc")): return False
    if not finite(row.get("z_qsoc_prob")) or float(row["z_qsoc_prob"]) < 0.5: return False
    if not finite(roman_sep) or float(roman_sep) > 1.0: return False
    if not finite(roman_mag) or not (15.0 <= float(roman_mag) <= 25.0): return False
    return True
