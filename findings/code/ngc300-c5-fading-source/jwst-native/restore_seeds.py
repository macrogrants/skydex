"""Restore six frozen empirical PSF seeds; no image reduction is performed."""
import json
from pathlib import Path
import numpy as np
R=Path(__file__).parent
if __name__ == '__main__':
    (R/'fits').mkdir(exist_ok=True)
    for p in (R/'psf-seeds').glob('*.json'):
        np.savez_compressed(R/'fits'/p.with_suffix('.npz').name,psf=np.asarray(json.loads(p.read_text())['psf']))
