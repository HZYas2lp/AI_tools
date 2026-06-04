from datetime import datetime

def handler(message):
    now = datetime.now()
    return f"⏰ 当前时间：\n日期：{now.strftime('%Y年%m月%d日')}\n时间：{now.strftime('%H:%M:%S')}\n星期：{['一', '二', '三', '四', '五', '六', '日'][now.weekday()]}"

def register():
    return {
        'name': '时间查询',
        'description': '获取当前日期和时间',
        'keywords': ['时间', '几点', '日期', '今天'],
        'handler': handler
    }