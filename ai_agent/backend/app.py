from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import importlib
import os

app = Flask(__name__, static_folder='../frontend', template_folder='../frontend')
CORS(app)

skills = {}

def load_skills():
    skills_dir = os.path.join(os.path.dirname(__file__), 'skills')
    for filename in os.listdir(skills_dir):
        if filename.endswith('.py') and filename != '__init__.py':
            module_name = filename[:-3]
            module = importlib.import_module(f'skills.{module_name}')
            if hasattr(module, 'register'):
                skill_info = module.register()
                skills[skill_info['name']] = skill_info
                print(f"Loaded skill: {skill_info['name']}")

load_skills()

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json
    message = data.get('message', '')
    
    matched_skill = None
    for skill_name, skill_info in skills.items():
        if 'keywords' in skill_info:
            for keyword in skill_info['keywords']:
                if keyword in message.lower():
                    matched_skill = skill_info
                    break
            if matched_skill:
                break
    
    if matched_skill:
        try:
            result = matched_skill['handler'](message)
            return jsonify({
                'response': result,
                'skill_used': matched_skill['name']
            })
        except Exception as e:
            return jsonify({
                'response': f"执行技能时出错: {str(e)}",
                'skill_used': matched_skill['name']
            })
    else:
        return jsonify({
            'response': f"我收到了你的消息: '{message}'\n\n我支持以下技能:\n" + 
                       "\n".join([f"- {skill_info['name']}: {skill_info['description']}" for skill_info in skills.values()]),
            'skill_used': '通用对话'
        })

@app.route('/api/skills', methods=['GET'])
def get_skills():
    skills_info = []
    for skill_name, skill_info in skills.items():
        skills_info.append({
            'name': skill_info['name'],
            'description': skill_info['description'],
            'keywords': skill_info.get('keywords', [])
        })
    return jsonify(skills_info)

@app.route('/')
def index():
    return send_from_directory(app.static_folder, 'index.html')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)