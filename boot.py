# boot.py
import time
import wifi_utils
import show_chinese
from weather_fetch import fetch_weather_data
from display import display_weather_on_oled, display_message
# 从新模块导入 WiFi 相关接口
from wifi_monitor import wifi_is_connected, draw_wifi_connected, draw_wifi_disconnected, attempt_reconnect_with_blink

# 修改主函数：使用定时器分别做天气刷新与1分钟 wifi 检查，断网时执行重连闪烁逻辑
def main():
    """主函数：连接WiFi并在循环中获取并显示天气；每1分钟检查WiFi并自动重连（闪烁指示）"""
    print("开始WiFi连接...")
    wifi_obj = None
    try:
        wifi_obj = wifi_utils.connect_wifi()
    except Exception:
        wifi_obj = None

    if not wifi_is_connected(wifi_obj):
        print("初次连接 WiFi 失败，进入重连流程...")
        # 在这里使用一个可变引用以便回传新的 wifi 对象
        wifi_container = [wifi_obj]
        wifi_container[0] = attempt_reconnect_with_blink(None, wifi_container)
        wifi_obj = wifi_container[0]

    print("WiFi 已连接或已尝试重连完毕")
    last_fetch_time = 0
    last_wifi_check = 0
    fetch_interval = 1200  # 20分钟
    wifi_check_interval = 1  # 1分钟
    last_live_data = None
    first_fetch = True

    try:
        while True:
            now = time.time()
            
            # 计算天气获取进度百分比
            elapsed_since_fetch = now - last_fetch_time
            progress_percent = min(100, int(elapsed_since_fetch * 100 / fetch_interval))
            
            # 定时获取天气
            if now - last_fetch_time >= fetch_interval:
                if first_fetch:
                    display_message("Fetching Weather...")
                    first_fetch = False
                # 或者可以完全移除这个显示，只在首次时显示
                # 保留原有天气获取逻辑
                weather_data = fetch_weather_data()
                if weather_data and 'lives' in weather_data and len(weather_data['lives']) > 0:
                    last_live_data = weather_data['lives'][0]
                    display_weather_on_oled(last_live_data, progress_percent)
                else:
                    if first_fetch:  # 只有首次获取失败时显示错误
                        display_message("Weather Failed")
                last_fetch_time = now

            # 每1分钟检查一次WiFi状态
            if now - last_wifi_check >= wifi_check_interval:
                if not wifi_is_connected(wifi_obj):
                    print("检测到 WiFi 断开，开始自动重连（OLED 显示闪烁）")
                    wifi_container = [wifi_obj]
                    wifi_container[0] = attempt_reconnect_with_blink(last_live_data, wifi_container)
                    wifi_obj = wifi_container[0]
                    print("重连结束，返回主循环")
                else:
                    # WiFi 正常：在屏幕上确保显示已连接图标（不刷新整个天气，仅覆盖图标区域）
                    if last_live_data:
                        # 先重新绘制天气（以避免图标覆盖导致残影），然后绘制WiFi图标
                        display_weather_on_oled(last_live_data, progress_percent)
                    # draw_wifi_connected()
                    show_chinese.OLED.show()
                last_wifi_check = now
            
            # 如果没有到获取天气的时间，但有上次数据，也更新显示（包括进度条）
            elif last_live_data and now - last_fetch_time < fetch_interval:
                display_weather_on_oled(last_live_data, progress_percent)
                show_chinese.OLED.show()

            # 小间隔睡眠，保持响应
            time.sleep(1)

    except KeyboardInterrupt:
        print("程序被用户中断")
        show_chinese.OLED.fill(0)
        show_chinese.OLED.show()

if __name__ == "__main__":
    main()