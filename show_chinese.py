# show_chinese.py
from machine import Pin, I2C
from ssd1306 import SSD1306_I2C 
from weather_fonts import get_font_data

i2c = I2C(0, scl=Pin(9), sda=Pin(8), freq=100000)
OLED = SSD1306_I2C(128, 64, i2c, addr=0x3c)

# 从字体文件导入字体数据
fonts = get_font_data()

# 显示汉字
def chinese(ch_str, x_axis, y_axis): 
    offset_ = 0 
    for k in ch_str: 
        code = 0x00
        data_code = k.encode("utf-8")
        
        # 根据UTF-8编码长度处理
        if len(data_code) == 1:
            # 单字节字符（ASCII）
            code = data_code[0]
        elif len(data_code) == 2:
            # 双字节字符
            code = (data_code[0] << 8) | data_code[1]
        elif len(data_code) == 3:
            # 三字节字符（常见中文字符）
            code = (data_code[0] << 16) | (data_code[1] << 8) | data_code[2]
        else:
            # 不支持的字符长度
            print(f"不支持的字符长度: {len(data_code)}")
            continue

        # 检查字符是否在字库中
        if code not in fonts:
            print(f"字符 '{k}' (编码: {hex(code)}) 不在字库中")
            # 跳过该字符
            continue
        
        byte_data = fonts[code]
        # 根据字模数据长度区分处理
        if len(byte_data) == 16:
            # 数字字符(0-9)，只有16字节数据
            for y in range(0, 16):
                a_ = bin(byte_data[y]).replace('0b', '')
                while len(a_) < 8:
                    a_ = '0'+ a_
                # 只处理前8列像素
                for x in range(0, 8):
                    OLED.pixel(x_axis + offset_ + x, y+y_axis, int(a_[x]))   
            offset_ += 8  # 数字字符宽度为8像素
        elif len(byte_data) == 32:
            # 中文字符，有32字节数据
            for y in range(0, 16):
                a_ = bin(byte_data[y]).replace('0b', '')
                while len(a_) < 8:
                    a_ = '0'+ a_
                b_ = bin(byte_data[y+16]).replace('0b', '')
                while len(b_) < 8:
                    b_ = '0'+ b_
                for x in range(0, 8):
                    OLED.pixel(x_axis + offset_ + x,    y+y_axis, int(a_[x]))   
                    OLED.pixel(x_axis + offset_ + x +8, y+y_axis, int(b_[x]))   
            offset_ += 16  # 中文字符宽度为16像素