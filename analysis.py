"""Đọc dữ liệu đã xử lý và tính toán theo cùng logic Notebook bản chốt."""
from pathlib import Path
import pandas as pd

DATA_PATH = Path(__file__).resolve().parent / 'data' / 'house_data_clean.csv'
SIZE_GROUPS = ['< 1.500', '1.500–2.499', '2.500–3.499', '≥ 3.500']
GRADE_GROUPS = ['≤ 6', '7–8', '9–10', '11–13']


def load_data(path=DATA_PATH):
    df = pd.read_csv(path, dtype={'id': str, 'zipcode': str}, parse_dates=['date'])
    df['size_group'] = pd.Categorical(df.size_group, categories=SIZE_GROUPS, ordered=True)
    df['grade_group'] = pd.Categorical(df.grade_group, categories=GRADE_GROUPS, ordered=True)
    return df


def calculate_kpis(data):
    return {'transactions': len(data), 'mean_price': data.price.mean(),
            'median_price': data.price.median(), 'median_price_per_sqft': data.price_per_sqft.median()}


def filter_data(data, zipcodes=None, price_range=None, area_range=None, bedrooms=None, grades=None):
    mask = pd.Series(True, index=data.index)
    if zipcodes: mask &= data.zipcode.isin(zipcodes)
    if price_range is not None: mask &= data.price.between(*price_range)
    if area_range is not None: mask &= data.sqft_living.between(*area_range)
    if bedrooms: mask &= data.bedrooms.isin(bedrooms)
    if grades: mask &= data.grade.isin(grades)
    return data.loc[mask].copy()


def lookup_house(data, house_id):
    return data.loc[data.id.eq(str(house_id).strip()),
                    ['id','date','zipcode','price','sqft_living','bedrooms','bathrooms','grade','price_per_sqft']].sort_values('date')


def money(value, digits=0):
    return '—' if pd.isna(value) else f'{value:,.{digits}f} USD'
