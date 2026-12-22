"""Replay the calculations offline from the included derived tables."""
from pathlib import Path
import sys
import subprocess
root=Path(__file__).resolve().parent
for path in ['tic7485187/replay.py', 'tic146454180/replay.py']:
    script=root/path
    print('\n',path,flush=True)
    subprocess.run([sys.executable,'-B',script.name],cwd=script.parent,check=True)
