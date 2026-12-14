"""Minimal stand-in for the private lanekit.prereg: reads the frozen thresholds block of PREREG.md."""
import re
import tomllib
from pathlib import Path


def thresholds(path):
    text = Path(path).read_text()
    m = re.search(r"<!-- thresholds:begin -->\s*```toml\n(.*?)```\s*<!-- thresholds:end -->", text, re.S)
    return tomllib.loads(m.group(1)) if m else {}
