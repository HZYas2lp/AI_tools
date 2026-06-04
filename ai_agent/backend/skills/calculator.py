import re

def handler(message):
    pattern = r'(\d+\.?\d*)\s*([+\-*/])\s*(\d+\.?\d*)'
    match = re.search(pattern, message)
    
    if match:
        num1 = float(match.group(1))
        operator = match.group(2)
        num2 = float(match.group(3))
        
        try:
            if operator == '+':
                result = num1 + num2
            elif operator == '-':
                result = num1 - num2
            elif operator == '*':
                result = num1 * num2
            elif operator == '/':
                if num2 == 0:
                    return "错误：除数不能为零"
                result = num1 / num2
            else:
                return "不支持的运算符"
            
            return f"🧮 计算结果：{num1} {operator} {num2} = {result}"
        except Exception as e:
            return f"计算错误：{str(e)}"
    else:
        return "请提供有效的数学表达式，例如：3 + 5 或 10 * 2"

def register():
    return {
        'name': '计算器',
        'description': '进行简单的数学运算',
        'keywords': ['计算', '加', '减', '乘', '除', '+', '-', '*', '/'],
        'handler': handler
    }