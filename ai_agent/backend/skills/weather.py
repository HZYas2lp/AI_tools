def get_weather(city):
    mock_weather = {
        '北京': {'temperature': '25°C', 'condition': '晴朗', 'wind': '东北风3级', 'humidity': '45%'},
        '上海': {'temperature': '28°C', 'condition': '多云', 'wind': '东南风2级', 'humidity': '65%'},
        '广州': {'temperature': '32°C', 'condition': '晴转多云', 'wind': '南风1级', 'humidity': '78%'},
        '深圳': {'temperature': '30°C', 'condition': '阴天', 'wind': '东风2级', 'humidity': '82%'},
        '杭州': {'temperature': '26°C', 'condition': '小雨', 'wind': '西北风3级', 'humidity': '70%'},
        '成都': {'temperature': '23°C', 'condition': '阴', 'wind': '北风1级', 'humidity': '85%'},
    }
    return mock_weather.get(city, {'temperature': '未知', 'condition': '未知', 'wind': '未知', 'humidity': '未知'})

def handler(message):
    cities = ['北京', '上海', '广州', '深圳', '杭州', '成都']
    city = None
    for c in cities:
        if c in message:
            city = c
            break
    if not city:
        city = '北京'
    
    weather = get_weather(city)
    return f"🌤️ {city}天气情况：\n温度：{weather['temperature']}\n天气：{weather['condition']}\n风向：{weather['wind']}\n湿度：{weather['humidity']}"

def register():
    return {
        'name': '天气查询',
        'description': '查询各大城市的天气信息',
        'keywords': ['天气', '温度', '下雨', '晴天'],
        'handler': handler
    }