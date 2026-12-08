"""Kiểm thử trạng thái bộ lọc (không phụ thuộc trình duyệt hay Streamlit)."""
from analysis import load_data, filter_data, calculate_kpis, lookup_house
from ui_state import init_filters, widget_key, save_filter, toggle_panel, reset_state


def main():
    df = load_data()
    defaults = {'zipcodes': [], 'bedrooms': [], 'grades': [],
                'price_range': (int(df.price.min()), int(df.price.max())),
                'area_range': (int(df.sqft_living.min()), int(df.sqft_living.max()))}
    state = {}
    init_filters(state, defaults)
    def filtered():
        return filter_data(df, **{k: state[k] for k in defaults})
    def choose(key, value):
        wk = widget_key(state, key)
        state[wk] = value
        save_filter(state, key, wk)
    assert not state['filters_open'] and len(filtered()) == 21613
    toggle_panel(state)
    assert state['filters_open']
    choose('price_range', (300000,600000))
    choose('area_range', (1500,2500))
    choose('bedrooms', [3,4])
    assert len(filtered()) == 5196
    expected = calculate_kpis(filtered())
    toggle_panel(state)
    for key in list(state):
        if key.startswith('_filter_'): del state[key]  # Streamlit cleanup mô phỏng
    assert not state['filters_open'] and calculate_kpis(filtered()) == expected
    toggle_panel(state)
    assert state['filters_open'] and calculate_kpis(filtered()) == expected
    reset_state(state, defaults)
    assert state['filters_open'] and len(filtered()) == 21613
    choose('zipcodes', [str(df.zipcode.iloc[0])])
    choose('grades', [int(df.grade.iloc[0])])
    assert len(filtered()) < len(df)
    choose('price_range', (75000,75000))
    choose('area_range', (13540,13540))
    assert filtered().empty
    toggle_panel(state)
    assert not state['filters_open'] and filtered().empty
    state['house_id'] = df.loc[df.id.duplicated(),'id'].iloc[0]
    assert len(lookup_house(df,state['house_id'])) >= 2
    reset_state(state, defaults)
    assert not state['filters_open'] and len(filtered()) == 21613 and state['house_id'] == ''
    print('PASS: 5 bộ lọc, giữ lựa chọn qua đóng/mở và dọn widget, Reset mở/đóng, tập rỗng, tra cứu độc lập.')

if __name__ == '__main__': main()
