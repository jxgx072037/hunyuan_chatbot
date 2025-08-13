from flask import Flask, render_template, request, jsonify, Response, session
from main import chat_with_hunyuan
import json, os
import uuid
import datetime
import glob

app = Flask(__name__)
app.secret_key = 'hunyuan-partner-secret-key'  # 用于session

# 配置
DEFAULT_API_KEY = os.environ.get("hunyuan_api_token_woa")
# print(DEFAULT_API_KEY)

# 存储所有用户的对话历史
conversations = {}

# 配置文件相关功能
def ensure_log_directory():
    """确保log目录存在"""
    log_dir = "log"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    return log_dir

def save_config(api_key, model, system_prompt):
    """保存配置到log文件"""
    try:
        log_dir = ensure_log_directory()
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"config_{timestamp}.json"
        filepath = os.path.join(log_dir, filename)
        
        config = {
            "api_key": api_key,
            "model": model,
            "system_prompt": system_prompt,
            "save_time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
            
        return True
    except Exception as e:
        print(f"保存配置失败: {e}")
        return False

def load_latest_config():
    """加载最新的配置文件"""
    try:
        log_dir = ensure_log_directory()
        config_files = glob.glob(os.path.join(log_dir, "config_*.json"))
        
        if not config_files:
            return None
            
        # 按文件名中的时间戳排序，获取最新的配置文件
        # 文件名格式：config_YYYYMMDD_HHMMSS.json
        def extract_timestamp(filename):
            try:
                basename = os.path.basename(filename)
                # 提取时间戳部分：config_20250813_141044.json -> 20250813_141044
                timestamp_str = basename.replace('config_', '').replace('.json', '')
                return timestamp_str
            except:
                return '00000000_000000'
        
        latest_config_file = max(config_files, key=extract_timestamp)
        print(f"正在加载配置文件: {latest_config_file}")
        
        with open(latest_config_file, 'r', encoding='utf-8') as f:
            config = json.load(f)
            
        return config
    except Exception as e:
        print(f"加载配置失败: {e}")
        return None

@app.route('/')
def index():
    # 为每个用户生成唯一的会话ID
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
        conversations[session['session_id']] = []
    
    # 每次访问首页时重新加载最新配置
    latest_config = load_latest_config()
    return render_template('index.html', latest_config=latest_config)

@app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json()
    query = data.get('message', '')
    
    if not query:
        return jsonify({'error': '请输入消息'})
    
    # 获取前端传递的配置参数
    frontend_api_key = data.get('api_key', '').strip()
    model = data.get('model', 'hunyuan-turbos-latest').strip()
    system_prompt = data.get('system_prompt', '').strip()
    
    # 保存当前配置
    save_config(frontend_api_key, model, system_prompt)
    
    # 确定使用的API Key
    api_key = frontend_api_key if frontend_api_key else DEFAULT_API_KEY
    
    # 检查API Key是否有效
    if not api_key:
        return jsonify({'error': '请输入有效的hunyuan api key，申请地址：https://hunyuan.woa.com/portal/userApi/applyList'})
    
    # 获取当前用户的会话ID
    session_id = session.get('session_id')
    if not session_id:
        return jsonify({'error': '会话无效'})
    
    # 获取用户的对话历史
    if session_id not in conversations:
        conversations[session_id] = []
    
    messages = conversations[session_id]
    
    # 添加用户消息到历史
    messages.append({
        "role": "user",
        "content": query
    })
    
    def generate():
        try:
            # 收集AI的完整回复
            full_response = ""
            
            # 调用混元API，传递完整的对话历史和配置参数
            chat_params = {
                'api_key': api_key,
                'query': query,
                'messages': messages[:-1]  # 不包含刚添加的用户消息
            }
            
            # 如果用户提供了system_prompt，则添加到参数中
            if system_prompt:
                chat_params['system_prompt'] = system_prompt
            
            # 如果用户指定了模型，则添加到参数中
            if model and model != 'hunyuan-turbos-latest':
                chat_params['model'] = model
            
            for response_data in chat_with_hunyuan(**chat_params):
                try:
                    # 解析从main.py返回的JSON数据
                    data = json.loads(response_data)
                    
                    # 如果有推理内容，直接传递
                    if 'reasoning_content' in data and data['reasoning_content']:
                        yield f"data: {json.dumps({'reasoning_content': data['reasoning_content']}, ensure_ascii=False)}\n\n"
                    
                    # 如果有正文内容，传递并累加到完整回复中
                    if 'content' in data and data['content']:
                        full_response += data['content']
                        yield f"data: {json.dumps({'content': data['content']}, ensure_ascii=False)}\n\n"
                        
                except json.JSONDecodeError:
                    # 如果不是JSON格式，可能是错误信息，直接作为content处理
                    full_response += response_data
                    yield f"data: {json.dumps({'content': response_data}, ensure_ascii=False)}\n\n"
            
            # 添加AI回复到对话历史
            messages.append({
                "role": "assistant", 
                "content": full_response
            })
            
            yield f"data: {json.dumps({'done': True}, ensure_ascii=False)}\n\n"
            
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)}, ensure_ascii=False)}\n\n"
    
    return Response(generate(), mimetype='text/plain')

@app.route('/clear', methods=['POST'])
def clear_conversation():
    """清空当前用户的对话历史"""
    session_id = session.get('session_id')
    if session_id and session_id in conversations:
        conversations[session_id] = []
    return jsonify({'success': True})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000) 