import random

jokes = [
    "为什么程序员总是分不清万圣节和圣诞节？因为 Oct 31 等于 Dec 25！",
    "一个 SQL 查询走进酒吧，走到两张桌子前问：'Can I join you?'",
    "程序员的口头禅：这在我机器上能运行啊！",
    "为什么计算机觉得冷？因为它有太多窗口！",
    "Java 和 JavaScript 的关系就像 Car 和 Carpet 的关系。",
    "我问 Siri '0 除以 0 等于多少'，她说 '想象一下，你有 0 块饼干，要分给 0 个朋友...'"
]

def handler(message):
    return f"😄 {random.choice(jokes)}"

def register():
    return {
        'name': '讲笑话',
        'description': '给你讲一个有趣的编程笑话',
        'keywords': ['笑话', '搞笑', '开心', '幽默'],
        'handler': handler
    }