"""Replay the calculations offline from the included derived tables."""
from pathlib import Path
import sys
import subprocess
root=Path(__file__).resolve().parent
for path in ['pixels/replay.py', 'timing/replay.py']:
    script=root/path
    print('\n',path,flush=True)
    subprocess.run([sys.executable,'-B',script.name],cwd=script.parent,check=True)
