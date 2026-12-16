"""From the Test root, run after the original research has generated local arrays."""
from .reproduce import call

if __name__=='__main__':
    for name in ['audit2','folds','combine','checks','advanced','portfolio','deltas','benchmark','execute_advanced']:
        call('-m','research.src.'+name)
    call('-m','pytest','-q','research/tests')
    call('evaluate.py','--submission','submission/R4_predictions.csv','--check-only')
