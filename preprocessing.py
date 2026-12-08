"""Tái lập dữ liệu sạch theo Notebook bản chốt; không cần chạy lại khi mở app."""
from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parent

def preprocess(raw):
    df = raw.drop_duplicates().copy()
    df['date'] = pd.to_datetime(df['date'], format='%Y%m%dT%H%M%S', errors='coerce')
    valid = (df.price.gt(0) & df.sqft_living.gt(0) & df.date.notna() & df.id.notna())
    removed = df.loc[~valid].copy()
    df = df.loc[valid].reset_index(drop=True)
    assert not df.duplicated(['id','date']).any(), 'Cần đối chiếu giao dịch trùng mã và ngày.'
    df['price_per_sqft'] = df.price / df.sqft_living
    df['sale_year'] = df.date.dt.year
    df['sale_month'] = df.date.dt.to_period('M').astype(str)
    df['house_age'] = (df.sale_year - df.yr_built).where(df.yr_built.le(df.sale_year)).astype('Int64')
    df['is_renovated'] = np.select([df.yr_renovated.eq(0), df.yr_renovated.between(df.yr_built, df.sale_year)],
                                   ['Không ghi nhận', 'Đã cải tạo'], default='Không xác định')
    df['waterfront_label'] = df.waterfront.map({0:'Không ven mặt nước',1:'Ven mặt nước'})
    df['size_group'] = pd.cut(df.sqft_living, [0,1500,2500,3500,np.inf], right=False,
                             labels=['< 1.500','1.500–2.499','2.500–3.499','≥ 3.500'])
    df['grade_group'] = pd.cut(df.grade,[0,6,8,10,13],labels=['≤ 6','7–8','9–10','11–13'])
    df['flag_rooms'] = (df.bedrooms.eq(0)|df.bathrooms.eq(0)|df.bedrooms.gt(10))
    df['flag_year'] = (df.yr_built.gt(df.sale_year)|df.yr_renovated.gt(df.sale_year)|
                       (df.yr_renovated.gt(0)&df.yr_renovated.lt(df.yr_built)))
    q1,q3 = df.price.quantile([.25,.75]); iqr=q3-q1
    df['flag_price_iqr'] = ~df.price.between(q1-1.5*iqr, q3+1.5*iqr)
    assert len(df)>0 and df.price_per_sqft.gt(0).all() and df.house_age.dropna().ge(0).all()
    return df

if __name__ == "__main__":
    raw = pd.read_csv(ROOT / "data/kc_house_data.csv", dtype={"id":str,"zipcode":str})
    clean = preprocess(raw)
    clean.to_csv(ROOT / "data/house_data_clean.csv", index=False, encoding="utf-8-sig", date_format="%Y-%m-%d")
    print(f"Hoàn thành: {len(clean):,} giao dịch × {clean.shape[1]} thuộc tính")
