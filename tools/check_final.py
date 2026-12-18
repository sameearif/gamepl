"""Replay the experiments using saved inputs, with all writes in a temporary copy."""
from pathlib import Path
import argparse
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]

def check(condition, reason):
    if not condition:
        raise ValueError(reason)

def same(a,b):
    check(a.read_bytes()==b.read_bytes(),f'Reproduction mismatch between {a} and {b}')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lean',help='Full path to the elan lean launcher')
    parser.add_argument('--skip-lean', action='store_true', help='Run the Python checks only')
    args = parser.parse_args()
    source = ROOT/'outputs/tic_tac_toe'
    with tempfile.TemporaryDirectory() as directory:
        work = Path(directory)/'gamepl'
        for key in ['formal','src','tests','tools','outputs/tic_tac_toe/first_run',
                    'outputs/tic_tac_toe/pl_study','outputs/tic_tac_toe/final_study',
                    'reports/cross_game/data']:
            shutil.copytree(ROOT/key, work/key,ignore=shutil.ignore_patterns('__pycache__','*.egg-info'))
        shutil.copyfile(ROOT/'pyproject.toml',work/'pyproject.toml')
        env = dict(os.environ,PYTHONPATH=str(work/'src'),PYTHONDONTWRITEBYTECODE='1')
        def execute(*command,cwd=work):
            subprocess.run(command,cwd=cwd,env=env,check=True)
        def py(*args):
            execute(sys.executable,*args)
        if not args.skip_lean:
            lean=args.lean or shutil.which('lean')
            if not lean and (ROOT/'.tooling/elan/bin/lean').exists():
                lean=str(ROOT/'.tooling/elan/bin/lean')
            check(lean,'Install Lean using elan or run --skip-lean for Python only')
            for name in ['Policy.lean','Preference.lean']:
                result=subprocess.run([lean,name],cwd=work/'formal',text=True,capture_output=True,check=True)
                print(result.stdout,flush=True)
                check('sorryAx' not in result.stdout and 'warning:' not in result.stdout and not result.stderr,
                      f'Unexpected Lean output for {name}')
        py('-m','pytest','-q','-p','no:cacheprovider')
        for command, report in [
            ('audit_language_compiler','reports/cross_game/language_audit/audit.json'),
            ('analyze_tictactoe_controls','reports/cross_game/data/tictactoe_controlled.json'),
            ('audit_pl_study','outputs/tic_tac_toe/pl_study/independent_audit.json')]:
            py('tools/'+command+'.py')
            same(work/report,ROOT/report)
        for command,key,expected in [('run_pl_study','pl_study',53),('final_repair','final_study',19)]:
            out=work/('repeat_'+key)
            py('tools/'+command+'.py','--output',str(out))
            paths=[p for p in out.rglob('*') if p.is_file()]
            check(len(paths)==expected,'Unexpected number of output files')
            for p in paths:
                same(p,source/key/p.relative_to(out))
            print(f'{key} reproduced {len(paths)} files byte for byte.',flush=True)
        py('tools/final_figures.py', '--output', 'figures')
        for key in ('edits','fork','pairs'):
            check((work/'figures'/(key+'.pdf')).read_bytes().startswith(b'%PDF'),
                  'Figure generation failed')
        print('Checks completed. Lean '+('skipped.' if args.skip_lean else 'checked.'))

if __name__=='__main__':
    main()
