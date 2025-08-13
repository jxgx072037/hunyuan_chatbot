# Hunyuan PE 工具调试看板

这是一个基于Flask的混元API调试工具，提供可视化的对话界面和配置管理功能。

## 功能特性

- 🎯 **左右分栏设计**：左侧配置面板，右侧对话窗口
- 🔧 **灵活配置**：支持自定义API Key、模型和System Prompt
- 💬 **多轮对话**：支持完整的对话历史记录
- 🚀 **流式输出**：实时显示AI回复内容
- 🧹 **会话管理**：支持清空对话历史

## 安装和运行

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 设置环境变量（可选）

```bash
# Windows PowerShell
$env:hunyuan_api_token_woa="your_api_key_here"

# 或者直接在代码中设置
```

### 3. 运行应用

```bash
python app.py
```

应用将在 `http://localhost:5000` 启动。

## 使用说明

### 左侧配置面板

1. **API Key**：输入您的混元API Key
   - 如果留空，将使用环境变量中的API Key
   - 如果都没有设置，会提示错误信息

2. **输入模型**：选择要使用的模型
   - 默认为 `hunyuan-turbos-latest`
   - 可以自定义其他模型名称

3. **System Prompt**：设置系统提示词
   - 可选的多行文本输入
   - 用于定义AI的行为和角色

### 右侧对话窗口

- 在输入框中输入消息
- 按Enter键或点击发送按钮
- 支持实时流式输出
- 点击"清空对话"按钮清除历史记录

## 配置说明

### API Key获取

访问 [混元API申请页面](https://hunyuan.woa.com/portal/userApi/applyList) 申请API Key。

### 支持的模型

- `hunyuan-turbos-latest`（默认）
- 其他自定义模型名称

## 技术架构

- **后端**：Flask + Python
- **前端**：原生HTML/CSS/JavaScript
- **API**：混元开放API
- **通信**：Server-Sent Events (SSE) 流式输出

## 文件结构

```
hunyuan_chatbot/
├── app.py              # Flask主应用
├── main.py             # 混元API调用逻辑
├── requirements.txt    # Python依赖
├── templates/
│   └── index.html      # 前端界面
└── README.md           # 说明文档
```

## 注意事项

1. 确保网络连接正常，能够访问混元API
2. API Key需要有效且有足够的配额
3. 建议在虚拟环境中运行项目
4. 生产环境部署时请修改Flask的secret_key

## 故障排除

### 常见问题

1. **API Key无效**
   - 检查API Key是否正确
   - 确认API Key是否已激活

2. **网络连接问题**
   - 检查防火墙设置
   - 确认能够访问 `hunyuanapi.woa.com`

3. **依赖安装失败**
   - 使用虚拟环境
   - 升级pip版本

## 许可证

本项目仅供内部调试使用。 