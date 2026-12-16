"""Paired realized cost improvements. Portfolio constraints couple products in each fold."""
from time import perf_counter
import numpy as np
import pandas as pd
from .data import read
from .advanced import DEST,loadfold,LOCAL
from .gower import gower,nearest,ess
from .decisions import buy

def paired(base,alt,groups):
    df=pd.DataFrame(dict(base=base,alt=alt,group=groups))
    sums=df.groupby('group').agg(base=('base','sum'),alt=('alt','sum'),n=('base','size')).to_numpy()
    boot=np.random.default_rng(42).integers(len(sums),size=(3000,len(sums)))
    b,a,n=sums[boot].sum(1).T
    return [np.mean(base),np.mean(alt),np.mean(base-alt),*np.quantile((b-a)/n,[.025,.975])]

def main():
    a,y,*_=read()
    table=pd.read_csv(DEST/'regret.csv')
    result=[]
    for u,o in [(1,3),(1,1),(2,1),(3,1),(5,1)]:
        v=table[(table.u==u)&(table.o==o)].pivot(index='sku_id',columns='policy',values='regret')
        for first,last in [('median','cb'),('cb','cost_selected'),('cb','direct'),('cb','no_trend')]:
            result.append([f'{u}/{o}',first,last,*paired(v[first].values,v[last].values,a.loc[v.index].launch_date.to_numpy())])
    regional=pd.read_csv(DEST/'regional_folds.csv')
    v=regional.pivot(index='fold',columns='method',values='total_error')
    counts=regional[regional.method=='category'].n.to_numpy()
    groups=np.repeat(np.arange(len(counts)),counts)
    for first,last in [('fixed','category'),('category','joint')]:
        result.append(['regional',first,last,*paired(np.repeat(v[first].values/counts,counts),np.repeat(v[last].values/counts,counts),groups)])
    portfolio=pd.read_csv(DEST/'portfolio.csv').query('fold<6').pivot(index='fold',columns='policy',values='realized')
    result.append(['budget','proportional','optimized',*paired(np.repeat(portfolio.proportional.values,counts),np.repeat(portfolio.optimized.values,counts),groups)])
    pd.DataFrame(result,columns='scenario base candidate old new gain low high'.split()).to_csv(DEST/'cost_delta.csv',index=False)
    records=[]
    for i in range(2,7):
        p=loadfold(0,i)
        e=pd.read_csv(LOCAL/f'f0_{i}gower.csv.gz')
        target=a.loc[e.target]
        neighbor=a.loc[e.source]
        e['same_type']=target.sub_category.values==neighbor.sub_category.values
        e['same_band']=target.price_band.values==neighbor.price_band.values
        e['same_season']=target.season.values==neighbor.season.values
        e['first']=e.groupby('target').cumcount()==0
        records.append(e[['target','source','distance','coverage','weight','same_type','same_band','same_season','first']].assign(fold=i))
    all_pairs=pd.concat(records)
    all_pairs.to_csv(DEST/'matches.csv',index=False)
    print(all_pairs.query('first and fold<6').mean(numeric_only=True))
    print(pd.read_csv(DEST/'cost_delta.csv').iloc[[-1,-2,-3,12,13]].round(3).to_string(index=False))

if __name__=='__main__':
    main()
