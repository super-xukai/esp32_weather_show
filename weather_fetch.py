import urequests
import ujson
import time
import show_chinese

def fetch_weather_data():
    """获取天气数据并返回解析后的 JSON（包含重试逻辑）"""
    url = "https://restapi.amap.com/v3/weather/weatherInfo?key=bbe256a37b514448a386d3f8406bcca9&city=370112"
    max_retries = 10
    for attempt in range(max_retries):
        try:
            response = urequests.get(url)
            if response.status_code == 200:
                weather_data = ujson.loads(response.text)
                response.close()
                print("天气数据:")
                print(weather_data)
                if 'lives' in weather_data and len(weather_data['lives']) > 0:
                    live_data = weather_data['lives'][0]
                    print("\n解析后的天气信息:")
                    print(f"城市: {live_data.get('city', 'N/A')}")
                    print(f"天气: {live_data.get('weather', 'N/A')}")
                    print(f"温度: {live_data.get('temperature', 'N/A')}°C")
                    print(f"湿度: {live_data.get('humidity', 'N/A')}%")
                    print(f"风向: {live_data.get('winddirection', 'N/A')}")
                    print(f"风力: {live_data.get('windpower', 'N/A')}级")
                    print(f"更新时间: {live_data.get('reporttime', 'N/A')}")
                else:
                    print("未获取到有效的天气信息")
                return weather_data
            else:
                print(f"请求失败：{response.text}")
                print(f"请求失败，状态码: {response.status_code}")
                response.close()
                if attempt < max_retries - 1:
                    print(f"第{attempt + 1}次尝试失败，正在重试...")
                    show_chinese.OLED.text(f"retry({attempt + 1}/{max_retries})...")
                    time.sleep(2)
                else:
                    return None
        except Exception as e:
            print(f"获取天气数据时出错: {e}")
            if attempt < max_retries - 1:
                print(f"第{attempt + 1}次尝试失败，正在重试...")
                time.sleep(2)
            else:
                return None
    return None
