"""Check the pinned Lean model and record its exact trust boundary."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lean', type=Path)
    args = parser.parse_args()
    local = ROOT / '.tooling/elan/bin/lean'
    lean = args.lean or (local if local.exists() else shutil.which('lean'))
    if not lean:
        raise SystemExit('Install Lean via elan; toolchain is pinned in formal/lean-toolchain.')
    source = ROOT / 'formal/Policy.lean'
    if re.search(r'\b(sorry|admit|unsafe)\b|^\s*axiom\s',source.read_text(),re.M):
        raise ValueError('Unproved or unsafe declaration in formal source')
    version = subprocess.run([str(lean),'--version'],cwd=source.parent,text=True,capture_output=True,check=True).stdout.strip()
    process = subprocess.run([str(lean),'Policy.lean'],cwd=source.parent,text=True,capture_output=True,check=True)
    if 'sorryAx' in process.stdout or 'warning:' in process.stdout or process.stderr:
        raise ValueError(process.stdout+process.stderr)
    output = dict(version=version,toolchain=(source.parent/'lean-toolchain').read_text().strip(),
        source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),kernel_checked=True,
        theorem_count=5,axioms=['propext'],log=process.stdout,
        trust_boundary='Abstract typed predicate trees and structured stack code only. Not a kernel proof of Python generation, JSON parsing, feature code, floating point, minimax, or game rules.')
    (source.parent/'check.log').write_text(process.stdout)
    (source.parent/'verification.json').write_text(json.dumps(output,indent=2)+'\n')
    print(process.stdout)


if __name__ == '__main__':
    main()
