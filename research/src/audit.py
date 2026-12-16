"""Small aggregate checks extending the preserved EDA."""
import pandas as pd
from .data import read,OUT,CAT,MARK,features

def main():
    a,y,r,c,g,d,n=read()
    h=a.loc[y.index].assign(total=y.sum(axis=1),year=a.loc[y.index].launch_date.dt.year)
    records=[]
    for key in ['year',MARK,'price_band','season','sub_category']:
        for value,group in h.groupby(key):
            subset=y.loc[group.index]
            records.append(dict(field=key,value=value,n=len(group),mean=group.total.mean(),
                                first4=subset.iloc[:,:4].sum(axis=1).mean(),last4=subset.iloc[:,4:].sum(axis=1).mean()))
    pd.DataFrame(records).to_csv(OUT/'patterns.csv',index=False,float_format='%.2f')
    f=features(h,c)
    f['units']=y.to_numpy().ravel()
    f.groupby(['sub_category','festive_sale_flag']).units.agg(['mean','size']).to_csv(OUT/'festive.csv')
    records=[]
    for cols in [['sub_category'],['sub_category','price_band'],CAT,CAT+[MARK],CAT+['launch_month']]:
        available=pd.MultiIndex.from_frame(h[cols])
        records.append(dict(fields=' + '.join(cols),missing=(~pd.MultiIndex.from_frame(a.loc[n,cols]).isin(available)).sum()))
    pd.DataFrame(records).to_csv(OUT/'matching.csv',index=False)
    print(records)
    print(h.total.describe())
    print(h.groupby('price_band').total.mean())

if __name__=='__main__':
    main()
