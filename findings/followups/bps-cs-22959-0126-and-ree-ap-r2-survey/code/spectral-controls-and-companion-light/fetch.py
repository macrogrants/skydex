from pathlib import Path
import json

D = json.load(
    open(
        Path(__file__).resolve().parents[4]
        / "code"
        / "bps-cs-22959-0126-and-ree-ap-r2-survey"
        / "results.json",
        encoding="utf8",
    )
)
A = D["track_a1_new_discoveries"]
B = D["track_b_novel_r2_cemp_discoveries"]
H = D["track_a2_new_discoveries"]
out = Path("fits")
out.mkdir(exist_ok=True)
