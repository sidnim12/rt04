"""Run from the research worktree root. Replaces generated results only."""
from pathlib import Path
from subprocess import run
import sys
import hashlib
import shutil
import time
from .data import OUT

def call(*args):
    start=time.perf_counter()
    run([sys.executable,'-X','utf8',*args],check=True)
    return time.perf_counter()-start

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    local=OUT/'local'
    local.mkdir(exist_ok=True)
    files=list(Path('data').glob('*.csv'))+[Path('baseline/baseline.py'),Path('evaluate.py')]
    (OUT/'inputs.sha256').write_text(''.join(f'{digest(p)}  {p.as_posix()}\n' for p in sorted(files)))
    dev=['evaluate.py','--submission','submission/R4_dev_predictions.csv','--truth','data/dev_truth.csv']
    seconds=call('baseline/baseline.py')
    scoring=call(*dev,'--out',str(OUT/'baseline.json'))
    for path in Path('submission').glob('R4*.csv'):
        shutil.copyfile(path,local/path.name)
    print('Baseline generation and scoring in seconds',seconds,scoring,flush=True)
    for step in ['audit','models','study','decisions','explain','diagnostics']:
        call('-m','research.src.'+step)
    call(*dev,'--allocation',str(OUT/'dev_sub.csv'),'--out',str(OUT/'dev.json'))
    call('evaluate.py','--submission','submission/R4_predictions.csv','--check-only')
    call('-m','pytest','-q','research/tests')
    call('-m','research.src.notebooks')

if __name__=='__main__':
    main()
