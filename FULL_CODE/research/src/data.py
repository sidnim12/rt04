from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'research/outputs'
ALIASES = dict(zip(['gray','navy','off-white','multi','multi-colour','mustard','charcoal','light blue wash'],
                   ['grey','navy blue','off white','multicolour','multicolour','mustard yellow','charcoal grey','light wash blue']))
CAT = ['category','sub_category','price_band','brand_tier','material','colour']
MARK = 'marketing_spend_flag'
KEY = ['sku_id','cluster_id','week_start']

def clean(s):
    return s.str.strip().str.lower().replace(ALIASES)

def week(start, launch):
    days = (start-launch).dt.days
    assert (days.ge(0) & days.mod(7).eq(0)).all()
    return days//7+1

def eligible(frame, date):
    return frame.launch_date + pd.Timedelta(weeks=8) <= pd.Timestamp(date)

def read(root=ROOT):
    h,n,s,c,g,d = [pd.read_csv(Path(root) / 'data' / (name + '.csv')) for name in
        ['sku_attributes_history','new_skus','weekly_sales_history','holiday_calendar','store_clusters','dev_truth']]
    print('rows',*[len(t) for t in (h,n,s,c,g,d)],'missing',h.material.isna().sum(),h.discontinued_date.isna().sum())
    assert not set(h.sku_id)&set(n.sku_id)
    for frame,keys in [(h,['sku_id']),(n,['sku_id']),(s,KEY),(g,['cluster_id']),(c,['week_start']),(d,KEY)]:
        assert not frame.duplicated(keys).any() and not frame[keys].isna().any().any()
    assert s.sku_id.isin(h.sku_id).all() and s.cluster_id.isin(g.cluster_id).all() and s.week_start.isin(c.week_start).all()
    assert np.isfinite(s.units_sold).all() and s.units_sold.ge(0).all() and s.units_sold.mod(1).eq(0).all()
    overlap=d.merge(s,on=KEY,validate='1:1')
    assert len(overlap)==len(d) and overlap.actual_units.eq(overlap.units_sold).all()
    a=pd.concat([h,n],ignore_index=True).set_index('sku_id')
    a.launch_date=pd.to_datetime(a.launch_date)
    assert a.launch_date.dt.day_of_week.eq(0).all() and a.launch_month.eq(a.launch_date.dt.month).all()
    assert a.price_inr.gt(0).all() and a[MARK].isin([0,1]).all()
    for col in CAT:
        a[col]=clean(a[col]).fillna('?')
    novel=[~a.loc[n.sku_id,k].isin(a.loc[h.sku_id,k]) for k in ['colour','material']]
    print('colours',h.colour.nunique(),a.loc[h.sku_id,'colour'].nunique(),'unseen',*[v.sum() for v in novel],(novel[0]|novel[1]).sum())
    s.week_start=pd.to_datetime(s.week_start)
    s['week_number']=week(s.week_start,s.sku_id.map(a.launch_date))
    end=pd.to_datetime(s.sku_id.map(a.discontinued_date))
    assert (end.isna() | s.week_start.lt(end)).all()
    start=s[s.week_number<=8]
    wide=start.pivot(index='sku_id',columns=['week_number','cluster_id'],values='units_sold')
    cols=pd.MultiIndex.from_product([range(1,9),sorted(g.cluster_id)])
    curves=wide.reindex(index=h.sku_id,columns=cols).dropna()
    regions=curves.to_numpy(float).reshape(-1,8,6)
    y=pd.DataFrame(regions.sum(2),index=curves.index,columns=range(1,9))
    print('complete',len(y),'zeros',int((regions==0).sum()),'excluded',len(h)-len(y),'mean',y.mean().round(1).tolist())
    print('early discontinuations',((pd.to_datetime(a.discontinued_date)-a.launch_date).dt.days<56).sum())
    assert set(h.sku_id)-set(y.index)==set(a.index[a.launch_date<s.week_start.min()])
    c=c.set_index(pd.to_datetime(c.week_start))
    a=a.loc[list(y.index)+list(n.sku_id)].copy()
    a['season']=a.launch_date.map(c.imd_season)
    a['trend']=(a.launch_date-pd.Timestamp('2023-07-03')).dt.days/365
    return a,y,regions,c,g.sort_values('cluster_id'),d,n.sku_id.to_numpy()

def features(a,c):
    f=a[CAT+['price_inr','launch_month',MARK,'trend']].loc[a.index.repeat(8)].copy()
    f['age']=np.tile(np.arange(1,9),len(a))
    dates=f.index.map(a.launch_date)+pd.to_timedelta((f.age.to_numpy()-1)*7,unit='D')
    for col in [k for k in c if k.endswith('_flag') or k in ['has_national_holiday','imd_season']]:
        f[col]=c.loc[dates,col].to_numpy()
    f['calendar_week']=dates.isocalendar().week.to_numpy(int)
    f['campaign']=f[MARK]*(f.age<=4)
    assert not f.isna().any().any()
    return f

if __name__=='__main__':
    a,y,r,c,g,d,n=read()
    print(features(a,c).shape)
    print(a.loc[y.index].groupby('sub_category').size())
    print(a.loc[y.index].assign(total=y.sum(axis=1)).groupby(['sub_category','season']).total.mean().unstack().round().to_string())
