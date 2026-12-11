"""Gathers RUN/excess.json, localise.json, unwise_localise.json, chance.json, frames.json, dust.json, known_check.json
and any earlier known-object checks saved as RUN/known_check_<date>.json into results.json next to this script.

usage: python3 collect.py [RUN]
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import inputs

RUN = inputs.run_dir()
parts = ("excess", "localise", "unwise_localise", "chance", "frames", "dust", "known_check")
out = {p: json.loads((RUN / f"{p}.json").read_text()) for p in parts}
out.update({p.stem: json.loads(p.read_text()) for p in sorted(RUN.glob("known_check_*.json"))})
(Path(__file__).resolve().parent / "results.json").write_text(json.dumps(out, indent=1) + "\n")
print("results.json", ", ".join(parts))
