"""Trạng thái giao diện độc lập với vòng đời widget Streamlit."""
from copy import deepcopy


def init_filters(state, defaults):
    for key, value in defaults.items():
        if key not in state:
            state[key] = deepcopy(value)
    if 'filters_open' not in state:
        state['filters_open'] = False
    if 'filter_epoch' not in state:
        state['filter_epoch'] = 0


def widget_key(state, key):
    return f"_filter_{key}_{state['filter_epoch']}"


def save_filter(state, key, current_widget_key):
    state[key] = deepcopy(state[current_widget_key])


def toggle_panel(state):
    state['filters_open'] = not state['filters_open']
    if state['filters_open']:
        # Widget mới nhận mặc định từ bộ lọc chính, kể cả sau khi Streamlit
        # đã xóa widget không được render ở trạng thái đóng.
        state['filter_epoch'] += 1


def reset_state(state, defaults):
    for key, value in defaults.items():
        state[key] = deepcopy(value)
    state['filter_epoch'] += 1  # Tạo widget mới với mặc định, tránh giá trị cũ.
    state['house_id'] = ''
