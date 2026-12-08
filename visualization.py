"""Biểu đồ Plotly: tách từ Notebook bản chốt, tính lại theo dữ liệu lọc."""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from analysis import calculate_kpis

NAVY   = '#233B35'   # màu chính cho tiêu đề và chữ
BLUE   = '#4B758D'   # xanh thép dùng cho cột/điểm
TEAL   = '#397B69'   # xanh ngọc dùng cho chuỗi chính
GOLD   = '#B17B3D'   # vàng đồng làm điểm nhấn
SAGE   = '#90AD98'   # xanh xô thơm nhạt
SLATE  = '#50645C'   # xám xanh cho chữ phụ
PAPER  = '#FFFFFF'   # nền giấy sáng
GRID   = '#E0E7E2'   # màu lưới
PALETTE = [NAVY, TEAL, BLUE, GOLD, SAGE, '#B6C3CC']
PRICE_SCALE = ['#CADFD1', '#A5C9B3', '#7BAD98', '#508D78', '#347563', '#245445']
CORR_SCALE  = ['#9B603F', '#DAB48C', '#F8FAF8', '#9BC6B5', '#2B6F5C']



def contrast_text(scale, fraction):
    """Chọn màu chữ có độ tương phản tốt hơn với màu ô thực tế."""
    from plotly.colors import sample_colorscale
    rgb = sample_colorscale(scale, [float(np.clip(fraction, 0, 1))], colortype='rgb')[0]
    channels = np.array([float(v) for v in rgb[4:-1].split(',')]) / 255
    linear = np.where(channels <= 0.04045, channels / 12.92, ((channels + 0.055) / 1.055)**2.4)
    luminance = linear @ np.array([0.2126, 0.7152, 0.0722])
    return '#FFFFFF' if luminance < 0.179 else '#20372D'


def vi(value, digits=0):
    return '—' if pd.isna(value) else f'{value:,.{digits}f}'.translate(str.maketrans(',.', '.,'))


def usd(x):
    return f'{vi(x)} USD'


def usd_short(x):
    if pd.isna(x):
        return '—'
    if abs(x) >= 1_000_000:
        return f'{vi(x/1_000_000,2)} M'
    if abs(x) >= 1_000:
        return f'{vi(x/1_000)} k'
    return vi(x)


def style(fig, key, height=520):
    """Thiết kế thống nhất; không thay đổi dữ liệu hay loại biểu đồ."""
    fig.update_layout(template='plotly_white', height=height, autosize=True,
        separators=',.', paper_bgcolor=PAPER, plot_bgcolor=PAPER, colorway=PALETTE,
        font=dict(family='Arial, Noto Sans, DejaVu Sans, sans-serif', size=15, color=NAVY),
        title=dict(text=''), margin=dict(l=82,r=42,t=32,b=70), bargap=.16,
        legend=dict(title_text='', orientation='h', x=0,y=1.02,xanchor='left',yanchor='bottom',font=dict(size=14),itemsizing='constant'),
        hoverlabel=dict(bgcolor='white',font_size=14,font_color=NAVY),
        modebar=dict(orientation='h', bgcolor='rgba(255,255,255,.94)', color='#547266', activecolor=NAVY))
    fig.update_xaxes(tickfont=dict(size=14,color=SLATE),title_font=dict(size=15,color=NAVY),
        automargin=True,gridcolor=GRID,zeroline=False,showline=True,linecolor='#C4D1C8',title_standoff=9)
    fig.update_yaxes(tickfont=dict(size=14,color=SLATE),title_font=dict(size=15,color=NAVY),
        automargin=True,gridcolor=GRID,zeroline=False,showline=True,linecolor='#C4D1C8',title_standoff=9)
    # Đơn vị USD ghi tại trục; bỏ tiền tố $ để thống nhất và tránh lỗi MathJax.
    for axis in [fig.layout.xaxis, fig.layout.yaxis]:
        if axis.tickprefix == '$': axis.tickprefix = ''
    fig.update_coloraxes(colorbar=dict(thickness=16,tickfont=dict(size=12),title_font=dict(size=13),outlinewidth=0,x=1.015,xanchor='left',xpad=5,tickprefix=''))
    if key=='02_zipcode_ranking':
        fig.update_layout(margin=dict(l=80,r=65,t=34,b=66))
        fig.update_xaxes(showgrid=True)
        fig.update_yaxes(showgrid=False)
        fig.update_traces(textfont=dict(size=13,color=NAVY))
    if key=='05_geographic_map':
        fig.update_layout(margin=dict(l=10,r=95,t=34,b=18))
    if key=='05b_coordinates':
        fig.update_layout(margin=dict(l=80,r=92,t=34,b=70))
    if key in ['03_monthly_price','04_monthly_volume','07_grade_boxplot','08_waterfront']:
        fig.update_layout(margin=dict(l=76,r=40,t=34,b=76))
        fig.update_xaxes(showgrid=False)
    if key=='04_monthly_volume':
        # Nhãn giữ trong hover thay vì chen 13 số lên cột ở màn hình nhỏ.
        fig.update_traces(textposition='none')
    if key=='08_waterfront':
        fig.update_xaxes(tickmode='array',tickvals=['Không ven mặt nước','Ven mặt nước'],ticktext=['Không ven<br>mặt nước','Ven mặt nước'])
        fig.update_traces(textfont=dict(size=13,color=NAVY))
        fig.update_layout(margin=dict(l=78,r=40,t=48,b=90))
    if key=='01_price_distribution':
        fig.update_layout(margin=dict(l=85,r=46,t=100,b=70))
        for i,ann in enumerate(fig.layout.annotations):
            ann.update(x=0,y=1,xanchor='left',yanchor='bottom',yshift=12+i*25,bgcolor='rgba(0,0,0,0)',borderwidth=0,borderpad=2,font=dict(size=14))
        fig.layout.updatemenus[0].update(y=1.12,font=dict(size=13,color=NAVY),pad=dict(r=4,t=0))
    if key=='06_area_price':
        fig.update_layout(margin=dict(l=85,r=46,t=100,b=70))
        fig.layout.annotations[0].update(x=0,y=1.04,yanchor='bottom',borderpad=4,font=dict(size=15))
        fig.layout.updatemenus[0].update(y=1.10,font=dict(size=13,color=NAVY))
    if key in ['09_correlation','11_multivariate_heatmap']:
        fig.update_xaxes(showgrid=False); fig.update_yaxes(showgrid=False)
        fig.update_layout(margin=dict(l=125,r=90,t=18,b=76))
    if key=='09_correlation':
        fig.update_xaxes(tickangle=0)
        fig.update_layout(margin=dict(l=132,r=96,t=34,b=105))
    if key=='11_multivariate_heatmap':
        fig.update_layout(margin=dict(l=145,r=100,t=34,b=75))
        fig.update_traces(colorbar=dict(thickness=16,x=1.015,xanchor='left',xpad=5,tickfont=dict(size=12),title_font=dict(size=13),outlinewidth=0,tickprefix=''))
    if key=='10_multivariate_scatter':
        fig.update_layout(margin=dict(l=85,r=46,t=105,b=70), legend=dict(y=1.02,x=0))
        fig.layout.updatemenus[0].update(y=1.12,font=dict(size=13,color=NAVY))
    # Tooltip: đơn vị tiền rõ ràng, không dùng dấu $.
    for trace in fig.data:
        if getattr(trace,'hovertemplate',None):
            import re
            t=trace.hovertemplate
            t=re.sub(r'%\{([^{}:]+):\$([^{}]+)\}',r'%{\1:\2} USD',t)
            t=re.sub(r'\$%\{([^{}]+)\}',r'%{\1} USD',t)
            trace.hovertemplate=t
    return fig


def empty_chart(message):
    fig=go.Figure()
    fig.add_annotation(text=message,x=.5,y=.5,xref='paper',yref='paper',showarrow=False,
                       font=dict(size=15,color=SLATE))
    fig.update_xaxes(visible=False); fig.update_yaxes(visible=False)
    return style(fig,'empty',260)
def price_distribution(df):
    kpi = calculate_kpis(df)
    # ==================================================
    # BIỂU ĐỒ 01: PHÂN BỐ GIÁ BÁN NHÀ
    # ==================================================

    # Màu sắc
    HIST_COLOR = '#619782'
    MEDIAN_COLOR = '#365F58'
    MEAN_COLOR = '#966227'

    # Các giá trị thống kê
    median_price = kpi['median_price']
    mean_price = kpi['mean_price']

    # Chia khoảng giá, mỗi khoảng rộng 50.000 USD
    bin_width = 50_000
    max_price = df['price'].max()

    bins = np.arange(
        0,
        (np.ceil(max_price / bin_width) + 1) * bin_width,
        bin_width
    )

    counts, edges = np.histogram(df['price'], bins=bins)
    centers = (edges[:-1] + edges[1:]) / 2
    assert counts.sum() == len(df)  # Không bỏ sót giao dịch

    # Nội dung hiển thị khi di chuột
    hover_labels = [
        f'{vi(a)} – {vi(b)} USD'
        for a, b in zip(edges[:-1], edges[1:])
    ]

    # Tạo biểu đồ phân bố
    fig = go.Figure()

    fig.add_trace(go.Bar(
        x=centers,
        y=counts,
        width=bin_width * 0.90,
        marker=dict(
            color=HIST_COLOR,
            line=dict(color='#FFFFFF', width=0.6)
        ),
        opacity=0.96,
        customdata=hover_labels,
        hovertemplate=(
            'Khoảng giá: %{customdata}<br>'
            'Số giao dịch: %{y:,}'
            '<extra></extra>'
        ),
        showlegend=False
    ))

    # Đường tham chiếu giá trung vị
    fig.add_vline(
        x=median_price,
        line_color=MEDIAN_COLOR,
        line_width=2.8,
        line_dash='dash'
    )

    # Đường tham chiếu giá trung bình
    fig.add_vline(
        x=mean_price,
        line_color=MEAN_COLOR,
        line_width=2.8,
        line_dash='dot'
    )

    # Chú thích trung vị tại vị trí cố định
    fig.add_annotation(
        xref='paper',
        yref='paper',
        x=0.97,
        y=0.96,
        xanchor='right',
        yanchor='top',
        text=f'Trung vị: {vi(median_price)} USD',
        showarrow=False,
        font=dict(
            size=13,
            color=MEDIAN_COLOR
        ),
        bgcolor='#ECF1E9',
        bordercolor='#CAD8C9',
        borderwidth=1,
        borderpad=8
    )

    # Chú thích trung bình tại vị trí riêng biệt
    fig.add_annotation(
        xref='paper',
        yref='paper',
        x=0.97,
        y=0.79,
        xanchor='right',
        yanchor='top',
        text=f'Trung bình: {vi(mean_price)} USD',
        showarrow=False,
        font=dict(
            size=13,
            color=MEAN_COLOR
        ),
        bgcolor='#F4EBDD',
        bordercolor='#E0CFB1',
        borderwidth=1,
        borderpad=8
    )

    # Phạm vi giá phổ biến
    focus_max = max(2_000_000, int(df.price.min()*1.1))

    focus_pct = (
        df['price'].le(focus_max).mean() * 100
    )

    # Định dạng trục hoành
    fig.update_xaxes(
        title='Giá bán (USD)',
        range=[0, focus_max],
        tickprefix='$',
        tickformat='~s',
        showgrid=False
    )

    # Định dạng trục tung
    fig.update_yaxes(
        title='Số giao dịch',
        rangemode='tozero',
        tickformat=',d',
        gridcolor='#E2E5DD'
    )

    # Thiết lập tiêu đề và nút chuyển phạm vi
    fig.update_layout(
        title='01 | Phân bố giá bán nhà',
        showlegend=False,
        bargap=0.08,

        updatemenus=[
            dict(
                type='buttons',
                direction='left',
                x=1,
                y=1.04,
                xanchor='right',
                yanchor='bottom',
                showactive=True,
                bgcolor='#F1F2EC',
                bordercolor='#CBD4C9',
                borderwidth=1,
                font=dict(
                    size=12,
                    color='#253C33'
                ),
                buttons=[
                    dict(
                        label='Vùng phổ biến',
                        method='relayout',
                        args=[{
                            'xaxis.range': [0, focus_max]
                        }]
                    ),
                    dict(
                        label='Toàn bộ mức giá',
                        method='relayout',
                        args=[{
                            'xaxis.range': [0, float(edges[-1])]
                        }]
                    )
                ]
            )
        ]
    )

    # Hiển thị biểu đồ

    return style(fig,'01_price_distribution',420)


def zipcode_ranking(df):
    zip_stats = df.groupby('zipcode', as_index=False).agg(
        n=('price', 'size'),
        median_price=('price', 'median'),
        median_ppsf=('price_per_sqft', 'median')
    )
    zip_eligible = zip_stats.loc[zip_stats.n >= 30].sort_values('median_price', ascending=False)
    top = zip_eligible.head(10).sort_values('median_price')
    if top.empty: return empty_chart('Không có ZIP đủ 30 giao dịch.')
    fig = px.bar(
        top,
        x='median_price', y='zipcode', orientation='h', color='median_price',
        color_continuous_scale=PRICE_SCALE, custom_data=['n', 'median_ppsf'],
        title='02 | 10 mã bưu chính có giá trung vị cao nhất<br><sup>Chỉ xét ZIP có tối thiểu 30 giao dịch</sup>',
        labels={'median_price': 'Giá trung vị (USD)', 'zipcode': 'Mã bưu chính'}
    )
    fig.update_traces(
        hovertemplate='ZIP %{y}<br>Trung vị %{x:$,.0f}<br>Số giao dịch %{customdata[0]:,}<br>Đơn giá %{customdata[1]:$,.1f}/ft²<extra></extra>',
        text=[usd_short(v) for v in top.median_price],
        textposition='outside', cliponaxis=False,
        marker_line_width=0.4, marker_line_color='white'
    )
    fig.update_layout(coloraxis_showscale=False)
    fig.update_xaxes(range=[0, top.median_price.max() * 1.28], tickprefix='$', tickformat='~s', rangemode='tozero')
    fig.update_yaxes(type='category')

    return style(fig,'02_zipcode_ranking',420)


def monthly_price(df):
    monthly = df.groupby('sale_month', as_index=False).agg(n=('price', 'size'), median_price=('price', 'median'))
    monthly['month_date'] = pd.to_datetime(monthly.sale_month)

    fig = px.line(
        monthly,
        x='month_date', y='median_price', markers=True, custom_data=['n'],
        color_discrete_sequence=[TEAL],
        title='03 | Giá bán trung vị theo tháng<br><sup>Trục giá rút gọn để quan sát biến động</sup>',
        labels={'month_date': 'Tháng giao dịch', 'median_price': 'Giá trung vị (USD)'}
    )
    fig.update_traces(
        hovertemplate='%{x|%m/%Y}<br>Giá trung vị %{y:$,.0f}<br>Giao dịch %{customdata[0]:,}<extra></extra>',
        line=dict(width=3.4),
        marker=dict(size=8.5, line=dict(color='white', width=1.2), color=TEAL)
    )
    fig.update_xaxes(dtick='M2', tickformat='%m/%Y', tickangle=0)
    fig.update_yaxes(tickprefix='$', tickformat='~s', range=[monthly.median_price.min() * 0.94, monthly.median_price.max() * 1.06])
    # Đánh dấu cực trị trong tháng đầy đủ nếu có ít nhất hai tháng khác nhau.
    full_months = monthly[~monthly.sale_month.isin(['2014-05','2015-05'])]
    if len(full_months)>1 and full_months.median_price.nunique()>1:
        for row, color, offset in [(full_months.loc[full_months.median_price.idxmax()], GOLD, 30), (full_months.loc[full_months.median_price.idxmin()], NAVY, -30)]:
            fig.add_annotation(x=row.month_date, y=row.median_price, text=f'{vi(row.median_price/1000)} k', showarrow=True, arrowhead=2, arrowcolor=color, ax=0, ay=offset, font=dict(size=12,color=color), bgcolor='white')

    return style(fig,'03_monthly_price',340)


def monthly_volume(df):
    monthly = df.groupby('sale_month',as_index=False).agg(n=('price','size'))
    monthly['month_date'] = pd.to_datetime(monthly.sale_month)
    fig = px.bar(
        monthly,
        x='month_date', y='n',
        color_discrete_sequence=[BLUE],
        title='04 | Số giao dịch theo tháng<br><sup>Vàng đồng: tháng biên có phạm vi ngày không đầy đủ</sup>',
        labels={'month_date': 'Tháng giao dịch', 'n': 'Số giao dịch'}
    )
    fig.update_xaxes(dtick='M2', tickformat='%m/%Y', tickangle=0)
    fig.update_traces(
        marker_color=[GOLD if m in ['2014-05','2015-05'] else BLUE for m in monthly.sale_month],
        text=monthly['n'].map(lambda x: f'{x:,}'), textposition='outside', cliponaxis=False,
        marker_line_color='white', marker_line_width=0.5,
        hovertemplate='%{x|%m/%Y}<br>Số giao dịch %{y:,}<extra></extra>'
    )
    fig.update_yaxes(rangemode='tozero', range=[0, monthly['n'].max() * 1.18])

    return style(fig,'04_monthly_volume',340)


def map_view(geo, width=330, height=360, padding=42):
    """Khung nhìn Web Mercator: vừa toàn bộ tâm ZIP và chừa lề cho điểm.
    Kích thước tính bảo thủ cho cột bản đồ ở laptop; không đổi dữ liệu.
    """
    lat = np.clip(geo['lat'].to_numpy(dtype=float), -85.0, 85.0)
    lon = geo['lon'].to_numpy(dtype=float)
    x = (lon + 180) / 360
    y = (1 - np.arcsinh(np.tan(np.deg2rad(lat))) / np.pi) / 2
    dx, dy = max(np.ptp(x), 1e-8), max(np.ptp(y), 1e-8)
    zoom = min(10.5, np.log2((width-2*padding)/(512*dx)),
               np.log2((height-2*padding)/(512*dy)))
    center = {'lon': float((x.min()+x.max())*180-180),
              'lat': float(np.rad2deg(np.arctan(np.sinh(np.pi*(1-y.min()-y.max())))))}
    return center, float(zoom)


def geographic_map(df):
    # Bảng màu Pastel Blue – Sage Green
    MAP_SCALE = [
        '#89B49D',
        '#68A18C',
        '#3E8975',
        '#39758B',
        '#31566E'
    ]

    # Tổng hợp dữ liệu theo mã bưu chính
    geo = df.groupby('zipcode', as_index=False).agg(
        lat=('lat', 'median'),
        lon=('long', 'median'),
        n=('price', 'size'),
        median_price=('price', 'median')
    ).dropna(subset=['lat', 'lon'])

    # Giới hạn thang màu từ phân vị 5% đến 95%
    cmin = geo['median_price'].quantile(0.05)
    cmax = geo['median_price'].quantile(0.95)


    if cmin == cmax: cmin, cmax = cmin-1, cmax+1
    center, zoom = map_view(geo)
    fig = px.scatter_map(
        geo,
        lat='lat',
        lon='lon',
        size='n',
        color='median_price',
        hover_name='zipcode',
        hover_data={
            'lat': False,
            'lon': False,
            'n': ':,',
            'median_price': ':,.0f'
        },
        color_continuous_scale=MAP_SCALE,
        range_color=(cmin, cmax),
        size_max=24,
        zoom=zoom,
        center=center,
        map_style='carto-positron',
        title='05 | Bản đồ giá trung vị theo mã bưu chính',
        labels={
            'median_price': 'Giá (USD)',
            'n': 'Số giao dịch',
            'zipcode': 'Mã bưu chính'
        },
        custom_data=['zipcode', 'median_price', 'n']
    )

    # Định dạng các điểm trên bản đồ
    fig.update_traces(
        marker=dict(
            opacity=0.90,
            sizemin=6
        ),
        hovertemplate=(
            '<b>Mã bưu chính: %{customdata[0]}</b><br>'
            'Giá trung vị: $%{customdata[1]:,.0f}<br>'
            'Số giao dịch: %{customdata[2]:,}'
            '<extra></extra>'
        )
    )

    # Định dạng thanh màu
    fig.update_coloraxes(
        colorbar_tickprefix='$',
        colorbar_tickformat='~s',
        colorbar_title='Giá (USD)',
        colorbar_tickvals=np.linspace(cmin, cmax, 5),
        colorbar_ticktext=[f'≤ {vi(cmin/1000)} k', *[f'{vi(v/1000)} k' for v in np.linspace(cmin, cmax, 5)[1:-1]], f'≥ {vi(cmax/1000)} k']
    )


    return style(fig,'05_geographic_map',490)


def coordinates(df):
    # Bảng màu Pastel Blue – Sage Green
    MAP_SCALE = [
        '#89B49D',
        '#68A18C',
        '#3E8975',
        '#39758B',
        '#31566E'
    ]

    # Tổng hợp dữ liệu theo mã bưu chính
    geo = df.groupby('zipcode', as_index=False).agg(
        lat=('lat', 'median'),
        lon=('long', 'median'),
        n=('price', 'size'),
        median_price=('price', 'median')
    ).dropna(subset=['lat', 'lon'])

    # Giới hạn thang màu từ phân vị 5% đến 95%
    cmin = geo['median_price'].quantile(0.05)
    cmax = geo['median_price'].quantile(0.95)


    if cmin == cmax: cmin, cmax = cmin-1, cmax+1
    fig = px.scatter(
        geo,
        x='lon',
        y='lat',
        size='n',
        color='median_price',
        hover_name='zipcode',
        color_continuous_scale=MAP_SCALE,
        range_color=(cmin, cmax),
        size_max=22,
        title='05B | Phân bố không gian theo tọa độ (biểu đồ dự phòng)',
        labels={
            'lon': 'Kinh độ',
            'lat': 'Vĩ độ',
            'median_price': 'Giá (USD)',
            'n': 'Số giao dịch'
        },
        custom_data=['zipcode', 'median_price', 'n']
    )

    # Định dạng màu sắc và đường viền các điểm
    fig.update_traces(
        marker=dict(
            opacity=0.90,
            sizemin=6,
            line=dict(
                color='#FFFFFF',
                width=0.8
            )
        ),
        hovertemplate=(
            '<b>Mã bưu chính: %{customdata[0]}</b><br>'
            'Giá trung vị: $%{customdata[1]:,.0f}<br>'
            'Số giao dịch: %{customdata[2]:,}<br>'
            'Kinh độ: %{x:.4f}<br>'
            'Vĩ độ: %{y:.4f}'
            '<extra></extra>'
        )
    )

    # Thu gọn phạm vi hiển thị theo vùng dữ liệu
    fig.update_xaxes(
        range=[
            geo['lon'].min() - 0.08,
            geo['lon'].max() + 0.08
        ],
        tickformat='.2f'
    )

    fig.update_yaxes(
        range=[
            geo['lat'].min() - 0.05,
            geo['lat'].max() + 0.05
        ],
        tickformat='.2f'
    )

    # Định dạng thanh màu
    fig.update_coloraxes(
        colorbar_tickprefix='$',
        colorbar_tickformat='~s',
        colorbar_title='Giá (USD)',
        colorbar_tickvals=np.linspace(cmin, cmax, 5),
        colorbar_ticktext=[f'≤ {vi(cmin/1000)} k', *[f'{vi(v/1000)} k' for v in np.linspace(cmin, cmax, 5)[1:-1]], f'≥ {vi(cmax/1000)} k']
    )


    return style(fig,'05b_coordinates',490)


def area_price(df):
    r_area = df.price.corr(df.sqft_living)

    fig = px.scatter(
        df, x='sqft_living', y='price',
        opacity=0.34,
        color_discrete_sequence=['#508C7E'],
        hover_data=['id', 'zipcode', 'grade'],
        title='06 | Mối quan hệ giữa diện tích sinh hoạt và giá bán',
        labels={
            'sqft_living': 'Diện tích sinh hoạt (ft²)',
            'price': 'Giá bán (USD)'
        },
        render_mode='svg'
    )

    fig.update_traces(marker=dict(size=4.0, line=dict(width=0)))

    # Đường xu hướng tuyến tính
    if len(df)>1 and df.sqft_living.nunique()>1:
        a, b = np.polyfit(df.sqft_living, df.price, 1)
        x = np.linspace(df.sqft_living.min(), df.sqft_living.max(), 200)
        fig.add_trace(go.Scatter(x=x,y=a*x+b,mode='lines',line=dict(color='#365F58',width=3),name='Xu hướng tuyến tính',hoverinfo='skip'))
    # Điều chỉnh phạm vi hiển thị
    fig.update_xaxes(range=[0, max(6500,df.sqft_living.min()*1.1)], tickformat=',d')
    fig.update_yaxes(range=[0, max(3000000,df.price.min()*1.1)], tickprefix='$', tickformat='~s')

    fig.add_annotation(
        x=0.03, y=0.96, xref='paper', yref='paper',
        text=f'Pearson r = {vi(r_area,3)}' if pd.notna(r_area) else 'Pearson r: không xác định',
        showarrow=False, xanchor='left',
        font=dict(size=16, color='#365F58'),
        bgcolor='#ECF1E9', borderpad=8
    )

    focus_share = (df.sqft_living.le(6500) & df.price.le(3000000)).mean()*100
    fig.update_layout(showlegend=False, updatemenus=[dict(
        type='buttons', direction='left', x=1, y=1.02,
        xanchor='right', yanchor='bottom',
        buttons=[dict(label='Vùng phổ biến', method='relayout',
                      args=[{'xaxis.range':[0,max(6500,df.sqft_living.min()*1.1)], 'yaxis.range':[0,max(3000000,df.price.min()*1.1)]}]),
                 dict(label='Toàn bộ dữ liệu', method='relayout',
                      args=[{'xaxis.autorange':True, 'yaxis.autorange':True}])]
    )])

    return style(fig,'06_area_price',470)


def grade_boxplot(df):
    grade_stats = df.groupby('grade', as_index=False).agg(
        n=('price', 'size'),
        median_price=('price', 'median')
    )


    grade_ok = grade_stats.loc[grade_stats.n >= 30, 'grade']
    grade_plot = df[df.grade.isin(grade_ok)].copy()
    if grade_plot.empty: return empty_chart('Không có cấp chất lượng đủ 30 giao dịch.')
    grade_plot['grade_label'] = grade_plot.grade.astype(str)

    # Bảng màu pastel tăng dần theo cấp chất lượng
    GRADE_COLORS = [
        '#D8E8DD', '#C0D8C8', '#A4C8B3', '#88B7A2',
        '#6AA58E', '#559687', '#47817D', '#366A70'
    ]

    fig = px.box(
        grade_plot,
        x='grade_label', y='price',
        color='grade_label',
        points=False,
        color_discrete_map={str(g):GRADE_COLORS[min(7,max(0,g-5))] for g in grade_ok},
        category_orders={
            'grade_label': [str(v) for v in sorted(grade_ok)]
        },
        title='07 | Phân bố giá bán theo cấp chất lượng<br><sup>Nhóm có n ≥ 30 · Ẩn điểm ngoại lệ, không loại dữ liệu</sup>',
        labels={
            'grade_label': 'Cấp chất lượng',
            'price': 'Giá bán (USD)'
        }
    )

    for trace in fig.data:
        color = GRADE_COLORS[min(7,max(0,int(trace.name)-5))]
        trace.update(
            fillcolor=color,
            line=dict(color='#365F58', width=1.8),
            width=0.55,
            whiskerwidth=0.7
        )

    fig.update_layout(showlegend=False, boxmode='overlay')
    fig.update_xaxes(type='category', showgrid=False)
    fig.update_yaxes(tickprefix='$', tickformat='~s', rangemode='tozero')


    return style(fig,'07_grade_boxplot',390)


def waterfront(df):
    water = df.groupby('waterfront_label', as_index=False).agg(n=('price', 'size'), median_price=('price', 'median'))
    water['label'] = water.apply(lambda r: f"{vi(r.median_price/1000)} k USD<br>n={vi(r.n)}", axis=1)
    fig = px.bar(
        water,
        x='waterfront_label', y='median_price', text='label', color='waterfront_label', custom_data=['n'],
        color_discrete_map={'Không ven mặt nước': BLUE, 'Ven mặt nước': GOLD},
        title='08 | Giá trung vị theo vị trí ven mặt nước',
        labels={'waterfront_label': 'Nhóm nhà', 'median_price': 'Giá trung vị (USD)'}
    )
    fig.update_traces(
        textposition='outside', cliponaxis=False,
        marker_line_color='white', marker_line_width=0.6,
        hovertemplate='%{x}<br>Giá trung vị %{y:$,.0f}<br>Số giao dịch %{customdata[0]:,}<extra></extra>'
    )
    fig.update_layout(showlegend=False)
    fig.update_yaxes(tickprefix='$', tickformat='~s', range=[0, water.median_price.max() * 1.22])

    return style(fig,'08_waterfront',390)


def correlation_chart(df):
    corr_cols = ['price', 'sqft_living', 'sqft_lot', 'bedrooms', 'bathrooms', 'floors', 'grade', 'condition', 'view', 'house_age']
    correlation = df[corr_cols].corr(method='pearson')
    labels = ['Giá', 'DT sinh hoạt', 'DT đất', 'Phòng ngủ', 'Phòng tắm', 'Số tầng', 'Chất lượng', 'Tình trạng', 'Tầm nhìn', 'Tuổi nhà']

    fig = px.imshow(
        correlation.to_numpy(),
        x=labels, y=labels, zmin=-1, zmax=1,
        color_continuous_scale=CORR_SCALE, aspect='auto',
        title='09 | Ma trận tương quan Pearson'
    )
    fig.update_traces(xgap=2, ygap=2, hovertemplate='%{y} × %{x}<br>r = %{z:.3f}<extra></extra>')
    for i, y in enumerate(labels):
        for j, x in enumerate(labels):
            value = correlation.iloc[i, j]
            intensity = (value + 1) / 2  # Thang màu cố định từ -1 đến +1
            fig.add_annotation(
                x=x, y=y, text=vi(value,2) if pd.notna(value) else '—', showarrow=False,
                font=dict(size=15, color=contrast_text(CORR_SCALE, intensity) if pd.notna(value) else SLATE)
            )
    fig.update_coloraxes(colorbar_title='Hệ số r')
    fig.update_xaxes(tickangle=0)

    return style(fig,'09_correlation',530)


def multivariate_scatter(df):
    fig = px.scatter(
        df,
        x='sqft_living', y='price',
        color='grade_group', opacity=0.52,
        category_orders={
            'grade_group': ['≤ 6', '7–8', '9–10', '11–13']
        },
        color_discrete_map={
            '≤ 6': '#81749E',
            '7–8': '#4676A4',
            '9–10': '#338B6C',
            '11–13': '#B4773F'
        },
        hover_data=['id', 'zipcode', 'grade'],
        render_mode='svg',
        title='10 | Mối quan hệ giữa diện tích, chất lượng và giá bán',
        labels={
            'sqft_living': 'Diện tích sinh hoạt (ft²)',
            'price': 'Giá bán (USD)',
            'grade_group': 'Nhóm chất lượng'
        }
    )

    fig.update_traces(marker=dict(size=4.2, line=dict(width=0)))

    fig.update_xaxes(
        range=[0, max(6500,df.sqft_living.min()*1.1)], tickformat=',d', dtick=1000
    )
    fig.update_yaxes(
        range=[0, max(3000000,df.price.min()*1.1)], tickprefix='$',
        tickformat='~s', dtick=500000
    )

    # Chuyển đổi phạm vi hiển thị
    fig.update_layout(
        updatemenus=[dict(
            type='buttons', direction='left',
            x=1, y=1.02, xanchor='right', yanchor='bottom',
            buttons=[
                dict(label='Vùng phổ biến', method='relayout',
                     args=[{'xaxis.range': [0, max(6500,df.sqft_living.min()*1.1)],
                            'yaxis.range': [0, max(3000000,df.price.min()*1.1)], 'xaxis.dtick': 1000, 'yaxis.dtick': 500000}]),
                dict(label='Toàn bộ dữ liệu', method='relayout',
                     args=[{'xaxis.autorange': True,
                            'yaxis.autorange': True, 'xaxis.dtick': None, 'yaxis.dtick': None}])
            ]
        )]
    )


    return style(fig,'10_multivariate_scatter',500)


def multivariate_heatmap(df):
    multi = df.groupby(['size_group', 'grade_group'], observed=False).agg(n=('price', 'size'), median_price=('price', 'median')).reset_index()
    median_grid = multi.pivot(index='size_group', columns='grade_group', values='median_price')
    count_grid = multi.pivot(index='size_group', columns='grade_group', values='n')
    masked = median_grid.where(count_grid >= 30)

    text_grid = np.array([
        [f"{vi(masked.iloc[i,j]/1000)} k<br>n={vi(count_grid.iloc[i,j])}" if pd.notna(masked.iloc[i, j]) else f"—<br>n={vi(count_grid.iloc[i,j])}"
         for j in range(masked.shape[1])] for i in range(masked.shape[0])
    ])

    zvals = masked.to_numpy(dtype=float)
    valid_vals = zvals[~np.isnan(zvals)]
    zmin = valid_vals.min() if len(valid_vals) else 0
    zmax = valid_vals.max() if len(valid_vals) else 1
    fig = go.Figure(go.Heatmap(
        z=zvals,
        x=[str(c) for c in masked.columns],
        y=[str(i) for i in masked.index],
        customdata=count_grid.to_numpy(),
        colorscale=PRICE_SCALE,
        showscale=bool(len(valid_vals)),
        xgap=5, ygap=5, hoverongaps=False,
        colorbar=dict(title='USD', tickprefix='$', tickformat='~s'),
        hovertemplate='Diện tích %{y}<br>Nhóm chất lượng %{x}<br>Giá trung vị %{z:$,.0f}<br>Số giao dịch %{customdata:,}<extra></extra>'
    ))
    for i, y in enumerate(masked.index):
        for j, x in enumerate(masked.columns):
            val = masked.iloc[i, j]
            contrast = 0 if pd.isna(val) or zmax == zmin else (val - zmin) / (zmax - zmin)
            fig.add_annotation(
                x=str(x), y=str(y), text=text_grid[i, j], showarrow=False,
                font=dict(size=16, color=contrast_text(PRICE_SCALE, contrast) if pd.notna(val) else SLATE),
                bgcolor='#ECEEE8' if pd.isna(val) else 'rgba(0,0,0,0)', borderpad=3
            )
    fig.update_layout(
        title='11 | Giá trung vị theo diện tích và chất lượng<br><sup>n = số giao dịch · dấu “—” = nhóm dưới 30 giao dịch</sup>',
        xaxis_title='Nhóm chất lượng', yaxis_title='Diện tích sinh hoạt (ft²)'
    )
    fig.update_yaxes(autorange='reversed')

    return style(fig,'11_multivariate_heatmap',460)
