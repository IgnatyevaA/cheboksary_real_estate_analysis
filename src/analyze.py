from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import sqlite3
ROOT=Path(__file__).resolve().parents[1]
def main():
 d=pd.read_csv(ROOT/'data/clean.csv'); r=ROOT/'reports'; c=ROOT/'charts'
 flags=['price_outlier','area_outlier','price_per_m2_outlier']
 d['any_outlier']=d[flags].any(axis=1)
 d['room_group']=d.number_of_rooms.map(lambda x: 'Не указано' if pd.isna(x) else str(int(x)) if x>=0 and x%1==0 else 'Некорректно')
 d['floor_group']='Не указано / некорректно'
 valid=d.floor.ge(1)&d.floors_in_building.ge(d.floor)&d.floor.mod(1).eq(0)&d.floors_in_building.mod(1).eq(0)
 d.loc[valid,'floor_group']='Средний'; d.loc[valid&d.floor.eq(d.floors_in_building),'floor_group']='Последний'; d.loc[valid&d.floor.eq(1),'floor_group']='Первый'
 for col in ['room_group','floor_group','month','source_id']:
  d.groupby(col,dropna=False).agg(records=('price','size'),median_price=('price','median'),median_m2=('price_per_m2','median'),outlier_share=('any_outlier','mean')).to_csv(r/f'by_{col}.csv')
 rows=[]
 for col in ['price','area','price_per_m2']:
  q1,q3=d[col].quantile([.25,.75]); iqr=q3-q1; lo=q1-1.5*iqr; hi=q3+1.5*iqr
  rows.append([col,q1,q3,iqr,lo,hi,int((d[col]<lo).sum()),int((d[col]>hi).sum())]); assert d[col+'_outlier'].eq((d[col]<lo)|(d[col]>hi)).all()
 pd.DataFrame(rows,columns=['metric','q1','q3','iqr','lower','upper','low_count','high_count']).to_csv(r/'iqr.csv',index=False)
 d[ d.any_outlier ].to_csv(r/'anomalies.csv',index=False)
 d.isna().sum().rename('missing').to_csv(r/'missing.csv'); d[['price','area','price_per_m2','number_of_rooms','floor','floors_in_building']].corr(method='spearman').to_csv(r/'spearman.csv')
 d.to_csv(ROOT/'data/analysis.csv',index=False)
 for col,label in [('price','Цена, ₽'),('price_per_m2','Цена за м², ₽'),('area','Площадь, м²')]:
  fig,ax=plt.subplots(figsize=(9,5)); x=d.loc[d[col].between(d[col].quantile(.01),d[col].quantile(.99)),col]; ax.hist(x,bins=45); ax.set(xlabel=label,ylabel='Записи',title='Распределение (1–99-й процентили)'); fig.tight_layout(); fig.savefig(c/f'{col}.png',dpi=150); plt.close(fig)
 m=d.groupby('month').price_per_m2.median(); fig,ax=plt.subplots(figsize=(10,5)); ax.plot(m.index,m.values,marker='o'); ax.tick_params(axis='x',rotation=45); ax.set(ylabel='₽/м²',title='Медианная цена предложения (декабрь неполный)'); fig.tight_layout(); fig.savefig(c/'monthly.png',dpi=150); plt.close(fig)
 fig,ax=plt.subplots(figsize=(9,6)); ax.scatter(d.coords_lng,d.coords_lat,s=1,alpha=.2); ax.set(xlabel='Долгота',ylabel='Широта',title='Координаты объявлений (без границ районов)'); fig.tight_layout(); fig.savefig(c/'coordinates.png',dpi=150); plt.close(fig)
 with sqlite3.connect(ROOT/'data/market.sqlite') as conn:
  d.to_sql('listings',conn,index=False,if_exists='replace'); assert conn.execute('select count(*) from listings').fetchone()[0]==len(d)
  for p in sorted((ROOT/'sql').glob('*.sql')): pd.read_sql_query(p.read_text(),conn).to_csv(r/(p.stem+'.csv'),index=False)
 print('records',len(d),'any outliers',d.any_outlier.sum()); print(pd.read_csv(r/'by_room_group.csv').to_string(index=False)); print(pd.read_csv(r/'iqr.csv').to_string(index=False))
if __name__=='__main__': main()
