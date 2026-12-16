"""Translate weekly log-scale contributions into product-level evidence."""
import pandas as pd
import numpy as np
from .data import OUT,read
from .study import load

def main():
    a,y,*_=read()
    names={'price_inr':'price in rupees','sub_category':'product type','age':'weeks since launch',
           'trend':'launch date','campaign':'first-month campaign','imd_season':'season',
           'marketing_spend_flag':'campaign status'}
    for split in ['dev','test','new']:
        shap=pd.read_csv(OUT/f'{split}_drivers.csv').drop(columns=['week','intercept'])
        drivers=shap.groupby('sku_id').mean()
        plans=pd.read_csv(OUT/f'{split}_buys.csv',index_col=0)
        p=load(split)
        details=[]
        for i,sku in enumerate(p['ids']):
            row=drivers.loc[sku]
            factors=[]
            for feature in row.abs().nlargest(3).index:
                label=names.get(feature,feature.replace('_',' '))
                if feature in a and feature!='trend':
                    label+=f" ({str(a.at[sku,feature]).replace('_',' ')})"
                factors.append(f"{label} pushed the estimate {'up' if row[feature]>0 else 'down'}")
            details.append(dict(sku_id=sku,name=a.at[sku,'sku_name'],drivers='. '.join(factors)+'.',
                unseen_attribute=p['novel'][i],forecast_basis='Average contribution to weekly log demand relative to model reference',
                buy_reason=f"Equal shortage and leftover costs favor the median scenario total of {plans.at[sku,'buy_qty']} units after rounding."))
        pd.DataFrame(details).to_csv(OUT/f'{split}_explanations.csv',index=False)
        print(split,'clipped',p['cliprate'],'crossings',np.sum(np.diff(p['direct'],axis=2)<0))

if __name__=='__main__':
    main()
