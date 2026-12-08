"""Market Atlas — hai tab Streamlit, dùng đúng dữ liệu và hàm phân tích bản chốt."""
from pathlib import Path
from html import escape
import pandas as pd
import streamlit as st
from analysis import load_data, calculate_kpis, filter_data, lookup_house
from ui_state import init_filters, reset_state, save_filter, widget_key, toggle_panel
import visualization as viz

st.set_page_config(page_title='King County | Market Atlas', layout='wide', initial_sidebar_state='collapsed')
CSS = Path(__file__).resolve().parent / 'assets' / 'atlas.css'
st.markdown('<style>' + CSS.read_text(encoding='utf-8') + '</style>', unsafe_allow_html=True)

@st.cache_data(show_spinner=False)
def get_data():
    return load_data()

@st.cache_data(show_spinner=False, max_entries=24)
def build_chart(name, data):
    # Không lưu HTML tĩnh: mỗi figure tính từ cùng tập giao dịch sau lọc.
    return getattr(viz, name)(data)


def html(content):
    st.markdown(content, unsafe_allow_html=True)


def chapter(number, title, detail=''):
    html(f'<div class="atlas-chapter"><h2>{title}</h2><span class="detail">{detail}</span></div>')


def plate(number, title, caption):
    html(f'<div class="atlas-plate"><span class="index">{number}</span><h3>{title}</h3></div><div class="atlas-plate-caption">{caption}</div>')


def amount(value, digits=0):
    return '—' if pd.isna(value) else f'{value:,.{digits}f}'.translate(str.maketrans(',.', '.,'))


def money(value):
    return '—' if pd.isna(value) else f'{amount(value)} USD'


df = get_data()
price_bounds = (int(df.price.min()), int(df.price.max()))
area_bounds = (int(df.sqft_living.min()), int(df.sqft_living.max()))
filter_defaults = {'zipcodes': [], 'price_range': price_bounds, 'area_range': area_bounds,
                   'bedrooms': [], 'grades': []}


init_filters(st.session_state, filter_defaults)


def reset_filters():
    reset_state(st.session_state, filter_defaults)


# Nhận diện bằng đường nét thửa đất; SVG này là ký hiệu thương hiệu, không phải dữ liệu địa lý.
html(f'''<header class="atlas-head"><div class="atlas-lockup">
<svg class="atlas-mark" viewBox="0 0 48 48" fill="none" aria-hidden="true" xmlns="http://www.w3.org/2000/svg">
<path d="M2 2H46V46H2Z M2 19L19 14L31 20L46 12 M19 14V2 M31 20V46 M2 34L16 30L31 37L46 30 M16 30V46 M37 16V2" stroke="currentColor" stroke-width="1.5"/>
<path d="M19 14L31 20V37L16 30L16 15Z" fill="#A9BEAB" stroke="currentColor" stroke-width="1.2"/>
</svg><div><div class="atlas-wordmark">KING COUNTY · MARKET ATLAS</div>
<h1>Bất động sản &amp; Định giá tài sản</h1><p class="atlas-subtitle">Khảo sát các yếu tố định giá nhà ở tại King County</p></div></div>
<div class="atlas-edition"><b>WASHINGTON · USA</b><span>Giao dịch lịch sử</span><strong>{df.date.min():%d/%m/%Y} – {df.date.max():%d/%m/%Y}</strong></div></header>''')

# Giá trị chính được lưu riêng với khóa widget. Streamlit có thể dọn widget
# không được render khi đóng panel; các giá trị lọc chính vẫn tồn tại.
values = {key: st.session_state[key] for key in filter_defaults}
zipcodes, bedrooms, grades = values['zipcodes'], values['bedrooms'], values['grades']
price_range, area_range = values['price_range'], values['area_range']
filtered = filter_data(df, zipcodes, price_range, area_range, bedrooms, grades)
kpi = calculate_kpis(filtered)
share = len(filtered) / len(df) * 100
active = []
if zipcodes:
    active.append('ZIP: ' + ', '.join(map(str, zipcodes)))
if bedrooms:
    active.append('Phòng ngủ: ' + ', '.join(map(str, bedrooms)))
if grades:
    active.append('Chất lượng: ' + ', '.join(map(str, grades)))
if tuple(price_range) != price_bounds:
    active.append(f'Giá: {amount(price_range[0])}–{amount(price_range[1])} USD')
if tuple(area_range) != area_bounds:
    active.append(f'Diện tích: {amount(area_range[0])}–{amount(area_range[1])} ft²')
scope = ' · '.join(active) or 'Toàn bộ thị trường'

def compact_selection(label, selection):
    return label + ': ' + ', '.join(map(str, selection[:3])) + (f' +{len(selection)-3}' if len(selection)>3 else '')

compact = []
for label, selection in [('ZIP', zipcodes), ('Phòng ngủ', bedrooms), ('Chất lượng', grades)]:
    if selection: compact.append(compact_selection(label, selection))
compact.extend(item for item in active if item.startswith(('Giá:', 'Diện tích:')))
scope_short = ' · '.join(compact) or 'Toàn bộ thị trường'

with st.container(key='market_controls'):
    filter_col, reset_col, summary_col = st.columns([2.15, 1.95, 8], gap='small', vertical_alignment='center')
    with filter_col:
        arrow = '▴' if st.session_state['filters_open'] else '▾'
        st.button(f'Bộ lọc thị trường {arrow}', icon=':material/tune:', key='toggle_filters',
                  on_click=toggle_panel, args=(st.session_state,), use_container_width=True)
    with reset_col:
        st.button('Đặt lại bộ lọc', icon=':material/restart_alt:', key='reset_market',
                  on_click=reset_filters, use_container_width=True,
                  help='Khôi phục toàn bộ bộ lọc và xóa mã tra cứu.')
    with summary_col:
        html(f'<div class="atlas-scope"><div class="scope-count"><b>{amount(len(filtered))} / {amount(len(df))}</b> giao dịch <span class="scope-percent">{amount(share,1)}%</span></div><div class="scope-filters" title="{escape(scope, quote=True)}">{escape(scope_short)}</div></div>')

if st.session_state['filters_open']:
    with st.container(border=True, key='market_filter_panel'):
        category_cols = st.columns(3, gap='medium')
        for col, key, label, options, placeholder in zip(
            category_cols, ('zipcodes', 'bedrooms', 'grades'),
            ('Mã bưu chính (ZIP)', 'Số phòng ngủ', 'Cấp chất lượng'),
            (sorted(df.zipcode.unique()), sorted(df.bedrooms.unique()), sorted(df.grade.unique())),
            ('Tất cả ZIP', 'Tất cả', 'Tất cả')
        ):
            with col:
                wk = widget_key(st.session_state, key)
                st.multiselect(label, options, default=values[key], key=wk, placeholder=placeholder,
                               on_change=save_filter, args=(st.session_state, key, wk))
        range_cols = st.columns(2, gap='medium')
        for col, key, label, bounds, step, unit in zip(
            range_cols, ('price_range', 'area_range'), ('Giá bán (USD)', 'Diện tích sinh hoạt (ft²)'),
            (price_bounds, area_bounds), (1000, 1), ('USD', 'ft²')
        ):
            with col:
                # Giá trị hiển thị riêng bằng định dạng Việt Nam; slider vẫn là số nguyên.
                lo, hi = values[key]
                html(f'<div class="filter-range"><span>{label}</span><strong>{amount(lo)} – {amount(hi)} {unit}</strong></div>')
                wk = widget_key(st.session_state, key)
                st.slider(label, *bounds, value=tuple(values[key]), step=step, key=wk, format='%d',
                          label_visibility='collapsed', on_change=save_filter,
                          args=(st.session_state, key, wk))
        st.caption('Áp dụng đồng thời cho cả hai Tab. Không chọn giá trị phân loại đồng nghĩa với chọn tất cả.')

if filtered.empty:
    st.warning('Không có giao dịch phù hợp. Điều chỉnh bộ lọc hoặc đặt lại. Tra cứu ID vẫn sử dụng toàn bộ lịch sử.')

CONFIG = {'displaylogo': False, 'responsive': True, 'modeBarButtonsToRemove': ['select2d','lasso2d'], 'displayModeBar': 'hover',
          'toImageButtonOptions': {'format':'png','width':1380,'height':700,'scale':2}}


def chart(number, title, caption, builder, key, height=None):
    plate(number, title, caption)
    if filtered.empty:
        st.info('Không có dữ liệu phù hợp để hiển thị.')
        return
    fig = build_chart(builder.__name__, filtered)
    if not fig.data:
        message = fig.layout.annotations[0].text if fig.layout.annotations else "Không đủ dữ liệu để hiển thị."
        st.info(message)
        return
    if height is not None:
        fig.update_layout(height=height)
    st.plotly_chart(fig, use_container_width=True, theme=None, config=CONFIG, key=key)
    if key in ('area','multi_scatter'):
        xmax = max(6500, filtered.sqft_living.min()*1.1)
        ymax = max(3000000, filtered.price.min()*1.1)
        pct = (filtered.sqft_living.le(xmax) & filtered.price.le(ymax)).mean()*100
        st.caption(f'Vùng mặc định chứa {amount(pct,2)}% giao dịch đang lọc. Chọn Toàn bộ dữ liệu để xem tất cả.')
    elif key == 'hist':
        xmax = max(2000000, int(filtered.price.min()*1.1))
        st.caption(f'Vùng mặc định chứa {amount(filtered.price.le(xmax).mean()*100,2)}% giao dịch đang lọc. Chọn Toàn bộ mức giá để xem tất cả.')


def market_kpis():
    """Bốn thẻ riêng biệt, cập nhật từ cùng một tập dữ liệu sau lọc."""
    items = [
        ('Tổng giao dịch', amount(kpi['transactions']), 'giao dịch'),
        ('Giá bán trung bình', amount(kpi['mean_price']), 'USD'),
        ('Giá bán trung vị', amount(kpi['median_price']), 'USD'),
        ('Đơn giá trung vị', amount(kpi['median_price_per_sqft'], 2), 'USD/ft²')
    ]
    cards = ''.join(f'<div class="kpi-card"><div class="kpi-label">{label}</div><div class="kpi-value">{value}</div><div class="kpi-unit">{unit}</div></div>' for label,value,unit in items)
    html('<div class="kpi-grid">'+cards+'</div>')


def lookup_panel():
    html('<div class="atlas-dossier"><h3>Hồ sơ tài sản</h3><p>Tra cứu theo mã căn nhà, độc lập với bộ lọc thị trường.</p></div>')
    repeated = df.loc[df.id.duplicated(), 'id']
    example = repeated.iloc[0] if not repeated.empty else df.id.iloc[0]
    def fill_example():
        st.session_state['house_id'] = str(example)
    search, example_col = st.columns([3, 1], vertical_alignment='bottom')
    with search:
        house_id = st.text_input('Mã căn nhà (ID)', placeholder=str(example), key='house_id')
    with example_col:
        st.button('Dùng ID ví dụ', on_click=fill_example, use_container_width=True, help='Mã thực tế trong dữ liệu.')
    if not house_id.strip():
        st.caption('Nhập mã hoặc dùng ID ví dụ để xem thông tin và lịch sử giao dịch.')
        return None
    result = lookup_house(df, house_id)
    if result.empty:
        st.warning('Không tìm thấy mã căn nhà. Kiểm tra lại ID.')
        return None
    st.caption(f'{amount(len(result))} giao dịch · {amount(filtered.id.eq(house_id.strip()).sum())} thuộc phạm vi lọc hiện tại.')
    records = result.sort_values('date', ascending=False).reset_index(drop=True)
    record_col, history_col = st.columns([1.35, 1], gap='medium')
    with record_col:
        chosen = st.selectbox('Lần giao dịch xem chi tiết', list(range(len(records))), format_func=lambda i: f"{records.iloc[i].date:%d/%m/%Y} · {money(records.iloc[i].price)}", key='record_'+str(result.iloc[0].id))
        row = records.iloc[chosen]
        facts = [('Mã bưu chính', row.zipcode), ('Diện tích (ft²)', amount(row.sqft_living)), ('Phòng ngủ', amount(row.bedrooms)), ('Phòng tắm', amount(row.bathrooms, 2).rstrip('0').rstrip(',')), ('Cấp chất lượng', amount(row.grade)), ('Đơn giá (USD/ft²)', amount(row.price_per_sqft,2))]
        fields = ''.join(f'<div><dt>{escape(label)}</dt><dd>{escape(str(value))}</dd></div>' for label,value in facts)
        html(f'''<div class="atlas-record"><div class="record-id">Mã tài sản: {escape(str(row.id))}</div><div class="record-price">{money(row.price)}</div><div class="record-meta">Giá bán ghi nhận · {row.date:%d/%m/%Y}</div><dl>{fields}</dl></div>''')
    with history_col:
        html('<div class="history-heading">Lịch sử giao dịch</div>')
        rows = ''.join(f'<div class="history-row"><span>{r.date:%d/%m/%Y}</span><strong>{money(r.price)}</strong></div>' for r in records.itertuples())
        html('<div class="atlas-history">'+rows+'</div>')
    return result


def history_table(result):
    # Bảng chi tiết dùng toàn chiều rộng, tránh ép 9 cột vào vùng hồ sơ hẹp.
    if result is None:
        return
    with st.expander('Đối chiếu đầy đủ lịch sử giao dịch', expanded=False):
        table = result.rename(columns={'id':'ID','date':'Ngày bán','zipcode':'ZIP','price':'Giá bán (USD)','sqft_living':'Diện tích (ft²)','bedrooms':'Phòng ngủ','bathrooms':'Phòng tắm','grade':'Chất lượng','price_per_sqft':'USD/ft²'})
        # Styler chỉ đổi cách hiển thị, giữ cột số để sắp xếp theo giá trị thật.
        formats = {key: (lambda v: amount(v)) for key in ['Giá bán (USD)', 'Diện tích (ft²)', 'Phòng ngủ', 'Chất lượng']}
        formats['USD/ft²'] = lambda v: amount(v,2)
        formats['Phòng tắm'] = lambda v: amount(v,2).rstrip('0').rstrip(',')
        st.dataframe(table.style.format(formats), hide_index=True, use_container_width=True,
                     column_config={'Ngày bán':st.column_config.DateColumn(format='DD/MM/YYYY')})


# Đúng hai tab. Số hiển thị theo thứ tự khám phá; khóa biểu đồ vẫn giữ nguyên.
tab1, tab2 = st.tabs([':material/space_dashboard: 01 Tổng quan & KPI', ':material/analytics: 02 Yếu tố định giá & Tra cứu nhanh'])
with tab1:
    market_kpis()
    chapter('01', 'Thị trường theo vị trí', 'Giá trung vị và quy mô giao dịch')
    mode = st.radio('Chế độ bản đồ', ['Bản đồ địa lý', 'Tọa độ dự phòng'], horizontal=True, key='map_mode', label_visibility='collapsed')
    is_map = mode == 'Bản đồ địa lý'
    map_col, rank_col = st.columns([1.2, 1], gap='medium')
    with map_col:
        chart('01' if is_map else '01B', 'Bản đồ giá theo mã bưu chính' if is_map else 'Phân bố theo tọa độ', 'Màu: giá trung vị · Cỡ điểm: số giao dịch.', viz.geographic_map if is_map else viz.coordinates, 'map' if is_map else 'coords', 440)
        st.caption('Màu giới hạn P5–P95; tooltip giữ giá thực. Nền bản đồ cần Internet. Tọa độ dự phòng không giữ tỷ lệ địa lý.')
    with rank_col:
        chart('02', 'Top 10 mã bưu chính theo giá', 'Giá trung vị · Chỉ ZIP có ít nhất 30 giao dịch.', viz.zipcode_ranking, 'rank', 440)
    chapter('02', 'Phân bố và diễn biến giá', 'Giá bán theo giao dịch và theo tháng')
    chart('03', 'Phân bố giá bán nhà', 'Khoảng giá 50.000 USD · Nét đứt: trung vị · Nét chấm: trung bình.', viz.price_distribution, 'hist', 460)
    left, right = st.columns(2, gap='medium')
    with left:
        chart('04', 'Giá trung vị theo tháng', 'Trục giá rút gọn để quan sát biến động.', viz.monthly_price, 'monthly_price', 340)
    with right:
        chart('05', 'Số giao dịch theo tháng', 'Vàng đồng: tháng 05/2014 và 05/2015 không đầy đủ.', viz.monthly_volume, 'monthly_volume', 340)
    if not filtered.empty:
        html(f'<div class="atlas-note"><b>Tham chiếu thị trường.</b> Giá trung vị {money(kpi["median_price"])}; giá trung bình {money(kpi["mean_price"])}. So sánh tài sản có đặc điểm tương đồng để tham chiếu giá.</div>')
with tab2:
    # Tra cứu riêng một hàng: không buộc chiều cao ma trận phụ thuộc hồ sơ.
    with st.container(border=True):
        history = lookup_panel()
        history_table(history)
    chapter('03', 'Diện tích và chất lượng xây dựng', 'Phân tích đồng thời ba biến')
    chart('06', 'Giá trung vị theo diện tích và chất lượng', 'k = nghìn USD · n = giao dịch · —: nhóm dưới 30 giao dịch.', viz.multivariate_heatmap, 'multi_heat', 510)
    st.caption('So sánh các ô cùng hàng để xem chênh lệch theo chất lượng trong cùng nhóm diện tích.')
    chart('07', 'Diện tích × chất lượng × giá bán', 'Mỗi điểm là một giao dịch · Chọn chú giải để ẩn/hiện nhóm.', viz.multivariate_scatter, 'multi_scatter', 530)
    chapter('04', 'Đặc điểm tài sản và vị trí', 'So sánh giá theo nhóm')
    left, right = st.columns([1.3, 1], gap='medium')
    with left:
        chart('08', 'Giá bán theo cấp chất lượng', 'Nhóm có ít nhất 30 giao dịch · Ẩn điểm ngoại lệ, không loại dữ liệu.', viz.grade_boxplot, 'grade', 390)
    with right:
        chart('09', 'Giá theo vị trí ven mặt nước', 'Giá trung vị và số giao dịch theo nhóm.', viz.waterfront, 'water', 390)
    chapter('05', 'Mối liên hệ giữa các thuộc tính', 'Phân tích tương quan mô tả')
    chart('10', 'Diện tích sinh hoạt và giá bán', 'Pearson và đường xu hướng tính trên toàn bộ tập đang lọc.', viz.area_price, 'area', 490)
    chart('11', 'Ma trận tương quan Pearson', 'Thang −1 đến +1 · Ô —: không xác định · Không suy ra nhân quả.', viz.correlation_chart, 'corr', 650)
    if not filtered.empty:
        r = filtered.price.corr(filtered.sqft_living) if len(filtered)>1 else float('nan')
        corr_text = f'Pearson diện tích – giá: {amount(r,3)}. ' if pd.notna(r) else 'Không đủ biến thiên để tính tương quan diện tích – giá. '
        html('<div class="atlas-note"><b>Đọc kết quả.</b> '+corr_text+'Tham chiếu giá theo ZIP, diện tích, chất lượng tương đồng; xem riêng nhóm ven mặt nước. Chênh lệch quan sát không phải hệ số điều chỉnh giá hay quan hệ nhân quả.</div>')
html('<footer class="atlas-foot"><b>King County · Market Atlas</b> · Đề tài 7 · Thực hành trực quan hóa dữ liệu<br>Nguồn: House Sales in King County, USA (Kaggle) · Giao dịch lịch sử 2014–2015 · Pandas / Plotly / Streamlit</footer>')
