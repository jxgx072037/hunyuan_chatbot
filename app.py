from flask import Flask, render_template, request, jsonify, Response, session
from main import chat_with_hunyuan
import json, os
import uuid

app = Flask(__name__)
app.secret_key = 'hunyuan-partner-secret-key'  # 用于session

# 配置
API_KEY = os.environ.get("hunyuan_api_token_woa")
print(API_KEY)

# 存储所有用户的对话历史
conversations = {}

@app.route('/')
def index():
    # 为每个用户生成唯一的会话ID
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
        conversations[session['session_id']] = []
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json()
    query = data.get('message', '')
    
    if not query:
        return jsonify({'error': '请输入消息'})
    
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
            
            # 调用混元API，传递完整的对话历史
            for content in chat_with_hunyuan(API_KEY, query, messages=messages[:-1]):  # 不包含刚添加的用户消息
                full_response += content
                yield f"data: {json.dumps({'content': content}, ensure_ascii=False)}\n\n"
            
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