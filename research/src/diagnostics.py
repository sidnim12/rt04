"""Supporting holdout charts for calibration, tail errors and fit time."""
import numpy as np
import pandas as pd
from .plots import scores,OUT,chart,INK,BLUE
from .study import load
from .data import read

def save(ax,name):
    dest=OUT/'figures'
    dest.mkdir(exist_ok=True)
    if ax.get_legend_handles_labels()[0]:
        ax.legend(frameon=False)
    ax.figure.savefig(dest/(name+'.png'),dpi=140)

def main():
    v=scores()
    ax=chart('The direct upper bound misses too often','Observed fraction below quantile (%)')
    x=[10,50,90]
    ax.plot(x,x,'--',color='#879db8',label='Target')
    for key in ['scaled','direct']:
        ax.plot(x,100*v.loc[key,['cdf10','cdf50','cdf90']],marker='o',label=key)
    ax.set_xlabel('Nominal quantile (%)')
    save(ax,'calibration')
    s=pd.read_csv(OUT/'groups.csv')
    groups=s.query("model=='scaled' and split=='test' and field=='sub_category'").sort_values('coverage')
    ax=chart('Winterwear falls furthest below target','Coverage (%)')
    ax.bar(groups.value.str.replace('_',' '),100*groups.coverage)
    ax.axhline(80,color=INK,ls='--',label='80% target')
    ax.tick_params(axis='x',labelrotation=55)
    save(ax,'coverage')
    ax=chart('A small number of large purchase errors dominate','Number of products')
    error=pd.read_csv(OUT/'local/test_risk.csv').error
    ax.hist(error,bins=22,color=BLUE)
    ax.axvline(error.median(),color=INK,label='Median')
    ax.set_xlabel('Absolute purchase error (units)')
    save(ax,'errors')
    ax=chart('Forecast quality and measured computation','Primary score')
    t=pd.read_csv(OUT/'timings.csv').set_index('split').loc['test']
    for key,sec in [('weighted',t.knn),('strict',t.strict),('raw',t.raw),('direct',t.direct),('scaled',t.log)]:
        ax.scatter(sec,v.loc[key,'primary'],label=key,s=55)
    ax.set_xscale('log')
    ax.set_xlabel('Fit and prediction seconds, log scale (excludes calibration)')
    ax.set_xlim(.01,15)
    ax.legend(loc='upper left')
    ax.figure.savefig(OUT/'figures/tradeoff.png',dpi=140)
    a,y,*_=read()
    p=load('test')
    q=load('test_bands')['scaled']
    mask=p['hits']>0
    ax=chart('Exact matches do not guarantee smaller relative errors','Absolute weekly error / actual units (%)')
    actual=y.loc[p['ids']].to_numpy()
    for i,key in enumerate(['weighted','scaled']):
        pred=p['weighted'] if key=='weighted' else q[:,:,1]
        vals=[100*abs(pred[g]-actual[g]).sum()/actual[g].sum() for g in [mask,~mask]]
        ax.bar(np.arange(2)+i*.35,vals,width=.35,label=key)
    ax.set_xticks([.175,1.175],['Exact support','No exact support'])
    save(ax,'support')

if __name__=='__main__':
    main()
