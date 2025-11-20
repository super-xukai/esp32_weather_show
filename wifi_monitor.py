import time
import wifi_utils
import show_chinese
import display  # 用于在重连过程中保持天气显示

# WiFi 图标区域常量
_WIFI_ICON_X = 106  # 右下角 (128-16=112)
_WIFI_ICON_Y = 48   # 底部对齐 (64-16=48)
_WIFI_ICON_W = 16   # 16像素宽
_WIFI_ICON_H = 16   # 16像素高

def _clear_wifi_area():
    """清除右上角 WiFi 区域（不影响天气显示其他部分）"""
    for xx in range(_WIFI_ICON_X, _WIFI_ICON_X + _WIFI_ICON_W):
        for yy in range(_WIFI_ICON_Y, _WIFI_ICON_Y + _WIFI_ICON_H):
            show_chinese.OLED.pixel(xx, yy, 0)

def draw_wifi_connected(x=_WIFI_ICON_X, y=_WIFI_ICON_Y):
    """绘制中文【網】表示WiFi连接"""
    _clear_wifi_area()
    # 显示中文"網"字符
    show_chinese.chinese('網', x, y)

def draw_wifi_disconnected(x=_WIFI_ICON_X, y=_WIFI_ICON_Y):
    """绘制中文【冇】表示WiFi断开"""
    _clear_wifi_area()
    # 显示中文"冇"字符
    show_chinese.chinese('冇', x, y)

def wifi_is_connected(wifi_obj=None):
    """尽量兼容不同 wifi_utils 接口，返回布尔"""
    try:
        fn = getattr(wifi_utils, 'is_connected', None)
        if callable(fn):
            return bool(fn())
        fn2 = getattr(wifi_utils, 'isconnected', None)
        if callable(fn2):
            return bool(fn2())
    except Exception:
        pass
    try:
        if wifi_obj is not None:
            if hasattr(wifi_obj, 'isconnected'):
                return bool(wifi_obj.isconnected())
            if hasattr(wifi_obj, 'is_connected'):
                return bool(wifi_obj.is_connected())
    except Exception:
        pass
    return False

def attempt_reconnect_with_blink(last_live_data, wifi_obj_ref):
    """
    重连并闪烁指示：
    - last_live_data: 用于保持天气显示的数据（可能为 None）
    - wifi_obj_ref: 可变容器传入 wifi 对象引用，如 [wifi_obj]
    返回连接后的 wifi 对象或 None（如果未连接）
    """
    visible = True
    max_attempts = 10
    attempts = 0
    
    # 开始重连过程，先显示断开图标
    if last_live_data is not None:
        display.display_weather_on_oled(last_live_data)
    draw_wifi_disconnected()
    show_chinese.OLED.show()
    
    while attempts < max_attempts:
        try:
            new_wifi = wifi_utils.connect_wifi(display=False)
            if new_wifi:
                wifi_obj_ref[0] = new_wifi if not isinstance(new_wifi, bool) else wifi_obj_ref[0]
                # 重连成功：清除图标并重绘天气
                _clear_wifi_area()
                if last_live_data is not None:
                    display.display_weather_on_oled(last_live_data)
                show_chinese.OLED.show()
                return wifi_obj_ref[0]
        except Exception:
            pass

        # 闪烁显示（保持天气主体显示）
        if last_live_data is not None:
            display.display_weather_on_oled(last_live_data)
        if visible:
            draw_wifi_disconnected()
        else:
            _clear_wifi_area()
        show_chinese.OLED.show()
        visible = not visible
        time.sleep(0.5)
        attempts += 1
    
    # 超过最大尝试次数仍未连接，保持断开图标显示
    if last_live_data is not None:
        display.display_weather_on_oled(last_live_data)
    draw_wifi_disconnected()
    show_chinese.OLED.show()
    return None

def hide_wifi_icon_when_connected(last_live_data=None):
    """当WiFi连接正常时隐藏WiFi图标"""
    if wifi_is_connected():
        _clear_wifi_area()
        if last_live_data is not None:
            display.display_weather_on_oled(last_live_data)
        show_chinese.OLED.show()