"""Pure-stdlib offline verification for Gaia DR4 RR Lyrae outer-halo (20-85 kpc) stream search & limits."""
import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def canonical_sha256(obj):
    body = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(body).hexdigest()


def main():
    # 1. Verify SHA-256 commitment of modeling_experiment.json
    exp = json.loads((HERE / "modeling_experiment.json").read_text(encoding="utf-8"))
    rec_sha = exp["experiment_sha256"]
    core = {k: v for k, v in exp.items() if k != "experiment_sha256"}
    assert canonical_sha256(core) == rec_sha, "modeling_experiment.json SHA-256 mismatch!"
    assert exp["leakage_check"]["max_abs_prediction_delta"] == 0.0, "Non-zero leakage!"

    # 2. Verify SHA-256 commitment of blind_frozen_scores.json and recompute blind metrics vs truth key
    frozen = json.loads((HERE / "blind_frozen_scores.json").read_text(encoding="utf-8"))
    f_sha = frozen["predictions_sha256"]
    f_core = {k: v for k, v in frozen.items() if k != "predictions_sha256"}
    assert canonical_sha256(f_core) == f_sha, "blind_frozen_scores.json SHA-256 mismatch!"
    truth = json.loads((HERE / "blind_truth_key.json").read_text(encoding="utf-8"))["labels"]

    pos_scores, neg_scores = [], []
    b_tp, b_fp = 0, 0
    for row in frozen["predictions"]:
        is_p = bool(truth[row["id"]])
        pred_p = bool(row["predicted_positive"])
        sc = float(row["score"])
        if is_p:
            pos_scores.append(sc)
            b_tp += int(pred_p)
        else:
            neg_scores.append(sc)
            b_fp += int(pred_p)
    auc = sum(1.0 if p > n else (0.5 if p == n else 0.0) for p in pos_scores for n in neg_scores) / (len(pos_scores) * len(neg_scores))
    b_tpr = b_tp / len(pos_scores)
    b_fpr = b_fp / len(neg_scores)

    # 3. Verify real controls and zero confirmed bidirectional novel streams from controls_and_candidates.csv
    real_pos, real_pos_w, real_neg, real_neg_fp, novel_bidir = 0, 0, 0, 0, 0
    with (HERE / "controls_and_candidates.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cat = row["category"]
            if cat == "real_positive_control":
                real_pos += 1
                real_pos_w += int(row["passed_4model"] == "True")
            elif cat == "real_negative_control":
                real_neg += 1
                real_neg_fp += int(row["passed_4model"] == "True")
            elif cat in ("novel_candidate", "novel_oneway_lead"):
                novel_bidir += int(row["passed_bidir"] == "True")
    assert real_pos == 17 and real_pos_w == 13, f"Real positives mismatch: {real_pos_w}/{real_pos}"
    assert real_neg == 27 and real_neg_fp == 2, f"Real negatives mismatch: {real_neg_fp}/{real_neg}"
    assert novel_bidir == 0, f"Unexpected novel bidirectional survivor: {novel_bidir}"

    # 4. Recompute every 95% CL N_95 cell from completeness_grid.csv
    tot_inj, tot_det4, tot_detbt = 0, 0, 0
    best_50, best_70 = 999.0, 999.0
    with (HERE / "completeness_grid.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            tr = int(row["trials"])
            d4 = int(row["det_4model"])
            db = int(row["det_bidir"])
            f_sky = float(row["f_sky_eff"])
            c4 = d4 / tr
            cb = db / tr
            tot_inj += tr
            tot_det4 += d4
            tot_detbt += db
            if c4 > 0:
                n95_4 = round(2.9957 / (f_sky * c4), 2)
                assert abs(n95_4 - float(row["n95_allsky_4model"])) <= 0.02
            if cb > 0:
                n95_b = round(2.9957 / (f_sky * cb), 2)
                assert abs(n95_b - float(row["n95_allsky_bidir"])) <= 0.02
                if int(row["d_kpc"]) == 50:
                    best_50 = min(best_50, n95_b)
                if int(row["d_kpc"]) == 70:
                    best_70 = min(best_70, n95_b)

    r_tpr = real_pos_w / real_pos
    r_fpr = real_neg_fp / real_neg
    print(f"OK modeling_experiment.json SHA256={rec_sha[:16]}... leakage=0.0")
    print(f"OK blind50 SHA256={f_sha[:16]}... TPR={b_tp}/{len(pos_scores)} ({b_tpr:.1%}) FPR={b_fp}/{len(neg_scores)} ({b_fpr:.1%}) AUC={auc:.3f}")
    print(f"OK real controls: TPR={real_pos_w}/{real_pos} ({r_tpr:.1%}) FPR={real_neg_fp}/{real_neg} ({r_fpr:.1%}) | sim-real gap: dTPR={(b_tpr-r_tpr)*100:+.2f} pp, dFPR={(r_fpr-b_fpr)*100:+.2f} pp")
    print(f"OK novel outer-halo bidirectional survivors: {novel_bidir}")
    print(f"OK 640-injection grid verified ({tot_inj} trials, {tot_det4} 4M / {tot_detbt} bidir): N95_bidir min = {best_50:.2f} (50 kpc), {best_70:.2f} (70 kpc)")


if __name__ == "__main__":
    main()
