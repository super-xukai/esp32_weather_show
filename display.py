import show_chinese
from icons import draw_weather_icon

def display_message(message, clear=True):
    """在OLED上显示单行文本消息"""
    if clear:
        show_chinese.OLED.fill(0)
    show_chinese.OLED.text(message, 0, 0)
    show_chinese.OLED.show()

_DIGIT_FONT = {
    '0': ["01110","10001","10011","10101","11001","10001","01110"],
    '1': ["00100","01100","00100","00100","00100","00100","01110"],
    '2': ["01110","10001","00001","00010","00100","01000","11111"],
    '3': ["01110","10001","00001","00110","00001","10001","01110"],
    '4': ["00010","00110","01010","10010","11111","00010","00010"],
    '5': ["11111","10000","11110","00001","00001","10001","01110"],
    '6': ["00110","01000","10000","11110","10001","10001","01110"],
    '7': ["11111","00001","00010","00100","00100","00100","00100"],
    '8': ["01110","10001","10001","01110","10001","10001","01110"],
    '9': ["01110","10001","10001","01111","00001","00010","01100"],
    '-': ["00000","00000","00000","11111","00000","00000","00000"],
    'C': ["01110","10001","10000","10000","10000","10001","01110"],
    'c': ["00000","00000","01110","10001","10000","10001","01110"],
    '°': ["01100","10010","01100","00000","00000","00000","00000"],
    '.': ["00000","00000","00000","00000","00000","01100","01100"],
    ' ': ["00000","00000","00000","00000","00000","00000","00000"],
}

def draw_large_text(oled, text, x, y, scale=2, spacing=1):
    """在 oled 上以 scale 放大绘制 text（仅支持 _DIGIT_FONT 中字符）"""
    cur_x = x
    for ch in str(text):
        if ch in _DIGIT_FONT:
            bitmap = _DIGIT_FONT[ch]
            for row_idx, row in enumerate(bitmap):
                for col_idx, bit in enumerate(row):
                    if bit == '1':
                        for dy in range(scale):
                            for dx in range(scale):
                                px = cur_x + col_idx * scale + dx
                                py = y + row_idx * scale + dy
                                if 0 <= px < 128 and 0 <= py < 64:
                                    oled.pixel(px, py, 1)
            cur_x += len(bitmap[0]) * scale + spacing
        else:
            oled.text(ch, cur_x, y)
            cur_x += 8 + spacing

def display_weather_on_oled(live_data, progress_percent=0):
    """在OLED上显示天气信息（组合中文、图标与放大温度）"""
    show_chinese.OLED.fill(0)
    city = live_data.get('city', 'N/A')
    show_chinese.chinese(city, 0, 0)

    weather = live_data.get('weather', '未知')
    show_chinese.chinese(weather[:2], 0, 24)
    if len(weather) > 2:
        show_chinese.chinese(weather[2:4], 64, 24)

    windpower = live_data.get('windpower', 'N/A')
    show_chinese.chinese(f"风力{windpower}级", 0, 48)
    # 在天气图标右上角显示温度
    temperature = live_data.get('temperature', 'N/A')
    show_chinese.chinese(f"{temperature}℃", 90, 0)
    # 天气图标
    draw_weather_icon(weather, 77, 16)
    
    # 绘制右侧垂直进度条 (3像素宽)
    if progress_percent > 0:
        bar_height = int(64 * progress_percent / 100)
        for y in range(bar_height):
            for x in range(125, 128):  # 屏幕右侧3像素宽度 (128-3=125 到 127)
                show_chinese.OLED.pixel(x, y, 1)

    show_chinese.OLED.show()
