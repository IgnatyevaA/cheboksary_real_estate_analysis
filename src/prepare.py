from pathlib import Path
import pandas as pd
import numpy as np
ROOT=Path(__file__).resolve().parents[1]

def main():
    raw=pd.concat([pd.read_csv(p,sep='\t') for p in sorted((ROOT/'data/raw').glob('2025_*.csv'))],ignore_index=True)
    selected=raw.loc[(raw.city1=='Чебоксары') & (raw.ad_type_id==1)&(raw.cat1_id==1)&(raw.cat2_id==2)].copy()
    d=selected.drop_duplicates().copy()
    d['date']=pd.to_datetime(d.date,errors='coerce')
    for c in ['price','area','floor','floors_in_building','number_of_rooms']:
        d[c]=pd.to_numeric(d[c],errors='coerce')
    invalid=(~np.isfinite(d.price))|(~np.isfinite(d.area))|(d.price<=0)|(d.area<=0)|(~d.date.dt.year.eq(2025))
    d.loc[invalid].to_csv(ROOT/'data/rejected.csv',index=False)
    clean=d.loc[~invalid].copy()
    clean['price_per_m2']=clean.price/clean.area
    clean['month']=clean.date.dt.strftime('%Y-%m')
    for col in ['price','area','price_per_m2']:
        q1,q3=clean[col].quantile([.25,.75]); iqr=q3-q1
        clean[col+'_outlier']=(clean[col]<q1-1.5*iqr)|(clean[col]>q3+1.5*iqr)
    clean.to_csv(ROOT/'data/clean.csv',index=False)
    audit=pd.DataFrame({'stage':['raw','selected','deduplicated','invalid','clean'],'count':[len(raw),len(selected),len(d),int(invalid.sum()),len(clean)]})
    audit.to_csv(ROOT/'reports/audit.csv',index=False)
    stats=clean[['price','area','price_per_m2']].describe().T
    stats['outliers']=[clean[c+'_outlier'].sum() for c in stats.index]
    stats.to_csv(ROOT/'reports/statistics.csv')
    monthly=clean.groupby('month').agg(records=('price','size'),median_price=('price','median'),median_m2=('price_per_m2','median'),last_date=('date','max'))
    monthly.to_csv(ROOT/'reports/monthly.csv')
    print(audit.to_string(index=False)); print(stats.to_string()); print(monthly.to_string())
    assert len(d)==len(clean)+invalid.sum() and (clean.area>0).all() and (clean.price>0).all()
if __name__=='__main__': main()
