from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]
d = pd.read_csv(ROOT / 'data/analysis.csv')
valid = d.coords_lat.between(55.9, 56.3) & d.coords_lng.between(47, 47.5)
d['geo_zone'] = 'Вне окна карты'
d.loc[valid, 'geo_zone'] = d.loc[valid].coords_lng.map(lambda x: 'Западная зона' if x < 47.22 else 'Центральная зона' if x < 47.30 else 'Восточная зона')
d.groupby('geo_zone').agg(records=('price','size'), median_price=('price','median'), median_m2=('price_per_m2','median'), outlier_share=('any_outlier','mean')).to_csv(ROOT / 'reports/by_geo_zone.csv')
