"""Kiểm thử dữ liệu, bộ lọc, tra cứu và 12 hàm vẽ (không cần Streamlit)."""
import warnings
import numpy as np
import pandas as pd
from analysis import load_data, calculate_kpis, filter_data, lookup_house, DATA_PATH
from preprocessing import preprocess
import visualization as v


def main():
    d = load_data()
    k = calculate_kpis(d)
    assert d.shape == (21613,32) and d.id.nunique() == 21436
    assert np.isclose(k['mean_price'],540088.1417665294)
    assert k['median_price'] == 450000
    assert np.isclose(k['median_price_per_sqft'],244.64454976303318)
    assert np.allclose(d.price_per_sqft,d.price/d.sqft_living)
    raw = pd.read_csv(DATA_PATH.parent/'kc_house_data.csv', dtype={'id':str,'zipcode':str})
    rebuilt = preprocess(raw)
    pd.testing.assert_frame_equal(d.reset_index(drop=True), rebuilt.reset_index(drop=True), check_dtype=False, check_categorical=False)
    subset = filter_data(d,price_range=(300000,600000),area_range=(1500,2500),bedrooms=[3,4])
    assert len(subset)==5196 and subset.price.between(300000,600000).all()
    assert subset.sqft_living.between(1500,2500).all() and subset.bedrooms.isin([3,4]).all()
    assert len(filter_data(d))==len(d)
    empty=filter_data(d,price_range=(0,1)); assert empty.empty and pd.isna(calculate_kpis(empty)['median_price'])
    house_id=d.loc[d.id.duplicated(),'id'].iloc[0]
    assert len(lookup_house(d,house_id))==d.id.eq(house_id).sum()
    assert lookup_house(d,'ID_KHONG_TON_TAI').empty
    builders=[v.price_distribution,v.zipcode_ranking,v.monthly_price,v.monthly_volume,v.geographic_map,v.coordinates,v.area_price,v.grade_boxplot,v.waterfront,v.correlation_chart,v.multivariate_scatter,v.multivariate_heatmap]
    sets=[d,subset,d.iloc[:1],d[d.waterfront==1],d[d.grade==13]]
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        for data in sets:
            for f in builders:
                assert f(data).to_json()
            assert sum(v.price_distribution(data).data[0].y)==len(data)
            # Tâm các điểm ZIP phải nằm trong khung Web Mercator bảo thủ,
            # chừa tối thiểu 42 px cho marker và sai khác kích thước.
            geo=data.groupby('zipcode',as_index=False).agg(lat=('lat','median'),lon=('long','median'))
            center,zoom=v.map_view(geo)
            scale=512*2**zoom
            merc=lambda lat:(1-np.arcsinh(np.tan(np.deg2rad(lat)))/np.pi)/2
            px=(geo.lon-center['lon'])/360*scale
            py=(merc(geo.lat)-merc(center['lat']))*scale
            assert abs(px).max() <= 330/2-42+1e-6
            assert abs(py).max() <= 360/2-42+1e-6
            print(f'OK: 12 biểu đồ, {len(data):,} giao dịch')
    print('PASS: tái lập dữ liệu, KPI, lọc, Reset logic, tập rỗng, tra cứu và 60 lượt dựng biểu đồ.')

if __name__ == '__main__':
    main()
