import requests
import json, os

def chat_with_hunyuan(api_key, query, system_prompt=None, temperture = 0.8, model="hunyuan-turbos-latest", enable_enhancement=False, force_enhancement=False, messages=None):
    # API端点
    url = "http://hunyuanapi.woa.com/openapi/v1/chat/completions"
    
    # 请求头
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    # 构建消息列表
    if messages is None:
        messages = []
    
    # 如果有system_prompt，添加到消息列表开头
    if system_prompt:
        messages = [{"role": "system", "content": system_prompt}] + messages
    
    # 添加当前用户消息
    messages.append({"role": "user", "content": query})

    # 请求体
    data = {
        "model": model,
        "messages": messages,
        "temperature": temperture,
        "stream": True,  # 启用流式输出
        "enable_enhancement": enable_enhancement,
        "force_search_enhancement": force_enhancement
    }
    
    try:
        # 发送POST请求，启用流式输出
        with requests.post(url, headers=headers, json=data, stream=True) as response:
            response.raise_for_status()
            
            # 设置响应编码
            response.encoding = 'utf-8'
            
            # 逐行处理流式内容
            for line in response.iter_lines(decode_unicode=True):
                # print( "Received data: %s" % line)
                if line and line.startswith("data: "):
                    # 移除 "data: " 前缀
                    json_str = line[6:]
                    
                    # 检查是否为结束标记
                    if json_str.strip() == "[DONE]":
                        break
                    
                    try:
                        # 解析JSON数据
                        data = json.loads(json_str)
                        
                        # 提取choices中的content和reasoning_content
                        if "choices" in data and len(data["choices"]) > 0:
                            choice = data["choices"][0]
                            if "delta" in choice:
                                delta = choice["delta"]
                                result = {}
                                
                                # 处理推理内容
                                if "reasoning_content" in delta and delta["reasoning_content"]:
                                    result["reasoning_content"] = delta["reasoning_content"]
                                
                                # 处理正文内容
                                if "content" in delta and delta["content"]:
                                    result["content"] = delta["content"]
                                
                                # 如果有任何内容，就返回
                                if result:
                                    yield json.dumps(result, ensure_ascii=False)
                                
                    except json.JSONDecodeError as e:
                        # 如果JSON解析失败，跳过这一行
                        continue
                    except Exception as e:
                        # 其他错误也跳过
                        continue
                        
    except requests.exceptions.RequestException as e:
        yield f"请求出错: {e}"
    
if __name__ == "__main__":
    api_key = os.environ.get("hunyuan_api_token_woa")
    
    # 测试多轮对话
    messages = [
        {"role": "user", "content": "你好"},
        {"role": "assistant", "content": "您好！有什么我可以帮助您的吗？"},
        {"role": "user", "content": "你是谁？"}
    ]
    
    for content in chat_with_hunyuan(api_key, "请介绍一下你自己", messages=messages):
        print(content, end="", flush=True)
    print() 