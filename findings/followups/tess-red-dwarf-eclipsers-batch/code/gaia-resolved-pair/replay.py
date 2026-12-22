"""Replay the calculations offline from the included derived tables."""
from pathlib import Path
import sys
import subprocess
root=Path(__file__).resolve().parent
for path in ['tic10747609/replay.py', 'tic10747609/challenge.py', 'tic316822151/replay.py']:
    script=root/path
    print('\n',path,flush=True)
    subprocess.run([sys.executable,'-B',script.name],cwd=script.parent,check=True)
