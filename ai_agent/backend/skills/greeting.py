from datetime import datetime

def handler(message):
    hour = datetime.now().hour
    if 6 <= hour < 12:
        greeting = "早上好！"
    elif 12 <= hour < 18:
        greeting = "下午好！"
    else:
        greeting = "晚上好！"
    
    return f"{greeting} 我是你的AI助手，很高兴为你服务！\n\n我支持以下技能：\n• 天气查询 - 说'北京天气'\n• 计算器 - 说'3 + 5'\n• 时间查询 - 说'现在几点'\n• 讲笑话 - 说'讲个笑话'"

def register():
    return {
        'name': '问候',
        'description': '友好的问候和自我介绍',
        'keywords': ['你好', '嗨', '哈喽', '介绍', '你是谁'],
        'handler': handler
    }