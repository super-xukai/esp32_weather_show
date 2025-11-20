# wifi_utils.py
import network
import json
import time
from machine import Pin, I2C
from ssd1306 import SSD1306_I2C

# 初始化OLED显示（与show_chinese.py中相同的配置）
i2c = I2C(0, scl=Pin(9), sda=Pin(8), freq=100000)
OLED = SSD1306_I2C(128, 64, i2c, addr=0x3c)

def display_message(message, clear=True):
    """
    在OLED屏幕上显示消息
    
    Args:
        message (str): 要显示的消息
        clear (bool): 是否清屏
    """
    OLED.fill(0)
    OLED.text(message, 0, 0)
    OLED.show()

def draw_progress_bar(progress, max_width=100):
    """
    在OLED上绘制进度条
    
    Args:
        progress (int): 进度值 (0-100)
        max_width (int): 进度条最大宽度
    """
    # 清除进度条区域
    for y in range(20, 30):
        for x in range(0, 128):
            OLED.pixel(x, y, 0)
    
    # 绘制进度条边框
    for x in range(0, max_width + 2):
        OLED.pixel(x, 19, 1)
        OLED.pixel(x, 30, 1)
    for y in range(20, 30):
        OLED.pixel(0, y, 1)
        OLED.pixel(max_width + 1, y, 1)
    
    # 绘制进度
    fill_width = int((progress / 100) * max_width)
    for x in range(1, fill_width + 1):
        for y in range(20, 30):
            OLED.pixel(x, y, 1)
    
    # 显示进度百分比
    OLED.text(f"{progress}%", max_width + 10, 22)
    OLED.show()

def connect_wifi(config_file='wifi_config.json', timeout=60, retry_delay=5, display=True):
    """
    连接WiFi网络并在OLED上显示状态；若连接失败则持续重试
    
    Args:
        config_file (str): WiFi配置文件路径，默认为 'wifi_config.json'
        timeout (int): 每次尝试等待连接的超时时间（秒）
        retry_delay (int): 每次失败后的重试间隔（秒）
        display (bool): 是否在OLED上显示连接状态
    
    Returns:
        network.WLAN: 已连接的 WiFi 对象（连接成功后返回）
    """
    # 读取WiFi配置文件
    try:
        with open(config_file, 'r') as f:
            config = json.load(f)
    except Exception as e:
        if display:
            display_message("Config file error")
        return None
    
    ssid = config.get('ssid')
    password = config.get('password')
    
    if not ssid or not password:
        if display:
            display_message("Missing SSID/PWD")
        return None
    
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    
    # 持续重试直到连接成功
    attempt = 0
    while True:
        attempt += 1
        try:
            # 断开之前的连接（如果有）
            if wlan.isconnected():
                wlan.disconnect()
            
            # 如果需要显示，则显示连接信息
            if display:
                # 将尝试次数信息换行显示
                OLED.fill(0)
                OLED.text("Connecting...", 0, 0)
                OLED.text(f"(try {attempt})", 0, 10)
                OLED.show()
            
            wlan.connect(ssid, password)
            
            # 等待本次尝试连接成功或超时
            start_time = time.time()
            progress = 0
            if display:
                draw_progress_bar(progress)
            
            while not wlan.isconnected() and (time.time() - start_time) < timeout:
                time.sleep(1)
                elapsed = time.time() - start_time
                progress = min(int((elapsed / timeout) * 100), 100)
                if display:
                    OLED.fill(0)
                    OLED.text("Connecting...", 0, 0)
                    OLED.text(f"(try {attempt})", 0, 10)
                    draw_progress_bar(progress)
            
            if wlan.isconnected():
                if display:
                    display_message("WiFi Connected!")
                return wlan
            
            # 本次尝试超时或失败，显示信息并在短暂延迟后重试
            if display:
                OLED.fill(0)
                OLED.text("Connect Failed,", 0, 0)
                OLED.text(f"retry in {retry_delay}s", 0, 10)
                OLED.show()
            time.sleep(retry_delay)
        
        except KeyboardInterrupt:
            # 允许外部通过 KeyboardInterrupt 中断重试
            if display:
                display_message("Connect Cancelled")
            return None
        except Exception:
            # 忽略异常并在延迟后重试
            if display:
                OLED.fill(0)
                OLED.text("Error,", 0, 0)
                OLED.text(f"retry in {retry_delay}s", 0, 10)
                OLED.show()
            time.sleep(retry_delay)

def disconnect_wifi(display=True):
    """
    断开WiFi连接并在OLED上显示状态
    
    Args:
        display (bool): 是否在OLED上显示断开状态
    """
    wlan = network.WLAN(network.STA_IF)
    if wlan.isconnected():
        wlan.disconnect()
        if display:
            display_message("WiFi Disconnected")
    else:
        if display:
            display_message("WiFi Not Connected")

def is_connected(display=False):
    """
    检查WiFi是否已连接
    
    Args:
        display (bool): 是否在OLED上显示连接状态
    
    Returns:
        bool: 连接状态
    """
    wlan = network.WLAN(network.STA_IF)
    connected = wlan.isconnected()
    if display:
        if connected:
            display_message("WiFi Connected")
        else:
            display_message("WiFi Disconnected")
    return connected

# 使用示例
if __name__ == "__main__":
    # 连接WiFi
    wifi = connect_wifi()
    if wifi and is_connected(False):  # 不显示状态
        if True:  # 如果要显示
            OLED.text("Status: OK", 0, 40)
            OLED.show()
    else:
        if True:  # 如果要显示
            OLED.text("Status: Error", 0, 40)
            OLED.show()