import show_chinese

def draw_weather_icon(weather_type, x, y):
    """在 (x,y) 绘制 32x32 天气图标区域（派发到具体图标）"""
    # 清除图标区域 (32x32像素)
    for i in range(32):
        for j in range(32):
            if y + j < 64 and x + i < 128:
                show_chinese.OLED.pixel(x + i, y + j, 0)

    if "晴" in weather_type:
        draw_sunny_icon(x, y)
    elif "云" in weather_type or "阴" in weather_type:
        draw_cloudy_icon(x, y)
    elif "雾" in weather_type:
        draw_foggy_icon(x, y)
    elif "雷" in weather_type or "暴" in weather_type:
        draw_thunderstorm_icon(x, y)
    elif "雨" in weather_type:
        draw_rainy_icon(x, y)
    elif "雪" in weather_type:
        draw_snowy_icon(x, y)
    elif "风" in weather_type:
        draw_windy_icon(x, y)
    else:
        draw_default_icon(x, y)

def draw_sunny_icon(x, y):
    # ...existing logic...
    for i in range(16):
        for j in range(16):
            if (i-8)**2 + (j-8)**2 <= 64:
                show_chinese.OLED.pixel(x+8+i, y+8+j, 1)
    for i in range(4):
        show_chinese.OLED.pixel(x+i, y+15, 1)
        show_chinese.OLED.pixel(x+28+i, y+15, 1)
    for i in range(4):
        show_chinese.OLED.pixel(x+15, y+i, 1)
        show_chinese.OLED.pixel(x+15, y+28+i, 1)
    for i in range(3):
        show_chinese.OLED.pixel(x+2+i, y+2+i, 1)
        show_chinese.OLED.pixel(x+26-i, y+2+i, 1)
        show_chinese.OLED.pixel(x+2+i, y+26-i, 1)
        show_chinese.OLED.pixel(x+26-i, y+26-i, 1)

def draw_foggy_icon(x, y):
    # ...existing logic...
    for i in range(28):
        show_chinese.OLED.pixel(x+2+i, y+10, 1)
        show_chinese.OLED.pixel(x+i, y+15, 1)
        show_chinese.OLED.pixel(x+4+i, y+20, 1)
    for i in range(0, 28, 4):
        show_chinese.OLED.pixel(x+2+i, y+9, 1)
        show_chinese.OLED.pixel(x+i, y+14, 1)
        show_chinese.OLED.pixel(x+4+i, y+19, 1)

def draw_thunderstorm_icon(x, y):
    # ...existing logic...
    for i in range(20):
        for j in range(8):
            if (i-4)**2 + (j-4)**2 <= 16 or (i-10)**2 + (j-4)**2 <= 16 or (i-16)**2 + (j-4)**2 <= 16:
                show_chinese.OLED.pixel(x+6+i, y+6+j, 1)
    for i in range(3):
        show_chinese.OLED.pixel(x+8+i*6, y+18, 1)
        show_chinese.OLED.pixel(x+10+i*6, y+20, 1)
        show_chinese.OLED.pixel(x+12+i*6, y+22, 1)
    for i in range(8):
        show_chinese.OLED.pixel(x+18, y+10+i, 1)
    show_chinese.OLED.pixel(x+17, y+12, 1)
    show_chinese.OLED.pixel(x+19, y+14, 1)
    show_chinese.OLED.pixel(x+16, y+15, 1)
    show_chinese.OLED.pixel(x+20, y+17, 1)

def draw_cloudy_icon(x, y):
    # ...existing logic...
    for i in range(24):
        for j in range(12):
            if ((i-6)**2)/36 + ((j-6)**2)/36 <= 1 or \
               ((i-12)**2)/64 + ((j-5)**2)/25 <= 1 or \
               ((i-18)**2)/36 + ((j-6)**2)/36 <= 1:
                show_chinese.OLED.pixel(x+4+i, y+10+j, 1)
    for i in range(16):
        for j in range(8):
            if ((i-4)**2)/25 + ((j-4)**2)/16 <= 1 or \
               ((i-10)**2)/36 + ((j-3)**2)/9 <= 1:
                show_chinese.OLED.pixel(x+8+i, y+8+j, 1)

def draw_rainy_icon(x, y):
    # ...existing logic...
    for i in range(20):
        for j in range(8):
            if (i-4)**2 + (j-4)**2 <= 16 or (i-10)**2 + (j-4)**2 <= 16 or (i-16)**2 + (j-4)**2 <= 16:
                show_chinese.OLED.pixel(x+6+i, y+8+j, 1)
    for i in range(3):
        show_chinese.OLED.pixel(x+8+i*6, y+20, 1)
        show_chinese.OLED.pixel(x+10+i*6, y+22, 1)
        show_chinese.OLED.pixel(x+12+i*6, y+24, 1)

def draw_snowy_icon(x, y):
    # ...existing logic...
    for i in range(20):
        for j in range(8):
            if (i-4)**2 + (j-4)**2 <= 16 or (i-10)**2 + (j-4)**2 <= 16 or (i-16)**2 + (j-4)**2 <= 16:
                show_chinese.OLED.pixel(x+6+i, y+8+j, 1)
    for i in range(3):
        show_chinese.OLED.pixel(x+10+i*8, y+20, 1)
        show_chinese.OLED.pixel(x+9+i*8, y+21, 1)
        show_chinese.OLED.pixel(x+11+i*8, y+21, 1)
        show_chinese.OLED.pixel(x+10+i*8, y+22, 1)

def draw_windy_icon(x, y):
    # ...existing logic...
    for i in range(20):
        show_chinese.OLED.pixel(x+i, y+10+i//4, 1)
        show_chinese.OLED.pixel(x+i, y+15+i//4, 1)
        show_chinese.OLED.pixel(x+i, y+20+i//4, 1)

def draw_default_icon(x, y):
    show_chinese.OLED.text("?", x+12, y+10)
