"""Summarize where saved incumbent P50s contribute most to the WAPE numerator."""
from .data import read,OUT
import pandas as pd
import numpy as np
a,y,*_=read()
out=OUT/"accuracy"
p=pd.read_csv(OUT/"advanced"/"rolling_predictions.csv").merge(
    y.rename_axis(columns="week_number").stack().rename("actual").reset_index(),
    on=["sku_id","week_number"],validate="1:1")
p["error"]=(p.p50-p.actual).abs()
p["signed"]=p.p50-p.actual
sku=p.groupby("sku_id")[["actual","p50","signed","error"]].sum().join(a[["sub_category","price_band","material","launch_date","marketing_spend_flag"]])
sku["relative_error"]=sku.error/sku.actual
sku["wape_contribution"]=sku.error/p.actual.sum()
sku["abs_total_error"]=sku.signed.abs()
sku["volume_quartile"]=pd.qcut(sku.actual,4,labels=["low","medium-low","medium-high","high"])
sku.sort_values("error",ascending=False).to_csv(out/"sku_errors.csv")
for field in ["volume_quartile","price_band","material","marketing_spend_flag"]:
    stats=sku.groupby(field,observed=True)[["actual","signed","error"]].sum()
    stats["wape"]=stats.error/stats.actual
    stats["bias"]=stats.signed/stats.actual
    stats.to_csv(out/("diagnostic_"+field+".csv"))
print(sku.loc["SKU-HDTLM9ZI",["actual","p50","error","price_band"]])
print(pd.read_csv(out/"diagnostic_volume_quartile.csv").to_string(index=False))
