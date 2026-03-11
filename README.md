# 家庭智能中心 (Home Intelligence Center)

家庭智能中心是一个统一的AI服务中继平台，支持LLM对话、语音识别（ASR）和语音合成（TTS）。通过一个简单的HTTP接口，你可以轻松使用各种AI服务，无需为每个服务单独配置API密钥。

## 特性

- 🤖 **统一接口**: 一个base_url支持所有AI服务
- 🔌 **多引擎支持**: 支持OpenAI、Ollama、百度、阿里云等多种引擎
- 🎯 **智能模型路由**: 自动根据优先级选择引擎，支持自动降级
- 🔄 **智能中继**: 自动转发请求到配置的AI服务
- 🎤 **语音处理**: 支持语音识别和语音合成
- 💬 **LLM对话**: 支持流式和非流式对话
- ⚙️ **灵活配置**: 通过配置文件轻松管理所有引擎
- 🚀 **快速部署**: 简单的安装和启动流程

## 快速开始

### 方法1: 使用pip安装（推荐）

```bash
# 安装wheel包
pip install home_intelligence_center-1.0.0-py3-none-any.whl

# 配置Provider（可选）
home-intelligence-center config add openai --type cloud --model gpt-3.5-turbo --api-key sk-xxx --base-url https://api.openai.com/v1 --priority 1

# 启动服务
home-intelligence-center

# 或使用python模块
python -m src.api.main
```

**配置命令说明：**
- `home-intelligence-center config list` - 列出所有Provider
- `home-intelligence-center config add <name>` - 添加Provider
- `home-intelligence-center config update <name>` - 更新Provider
- `home-intelligence-center config remove <name>` - 删除Provider
- `home-intelligence-center config show <name>` - 查看Provider详情

详细配置说明请查看 [CLI_GUIDE.md](CLI_GUIDE.md)

详细安装说明请查看 [INSTALL.md](INSTALL.md)

### 方法2: 从源码运行

#### 1. 安装依赖

```bash
cd home-intelligence-center
pip install -r requirements.txt
```

#### 2. 配置Provider

```bash
# 使用配置命令管理Provider
home-intelligence-center config add openai --type cloud --model gpt-3.5-turbo --api-key sk-xxx --base-url https://api.openai.com/v1 --priority 1
```

### 3. 启动服务

复制环境变量示例文件：

```bash
cp .env.example .env
```

编辑 `.env` 文件，填入你的API密钥：

```bash
OPENAI_API_KEY=your_openai_api_key_here
BAIDU_API_KEY=your_baidu_api_key_here
BAIDU_SECRET_KEY=your_baidu_secret_key_here
```

### 3. 启动服务

```bash
python -m src.api.main
```

服务将在 `http://0.0.0.0:1337` 启动。

### 4. 测试API

#### LLM对话

**使用默认引擎：**
```bash
curl -X POST http://localhost:1337/api/v1/llm/chat \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [{"role": "user", "content": "你好"}]
  }'
```

**智能路由（根据模型名称自动选择优先级最高的引擎）：**
```bash
curl -X POST http://localhost:1337/api/v1/llm/chat \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [{"role": "user", "content": "你好"}],
    "model": "gpt-3.5-turbo"
  }'
```

**显式指定引擎：**
```bash
curl -X POST http://localhost:1337/api/v1/llm/chat \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [{"role": "user", "content": "你好"}],
    "engine": "openai"
  }'
```

#### 语音识别

```bash
curl -X POST http://localhost:1337/api/v1/asr/transcribe \
  -F "audio=@test.wav"
```

#### 语音合成

```bash
curl -X POST http://localhost:1337/api/v1/tts/synthesize \
  -H "Content-Type: application/json" \
  -d '{
    "text": "你好，欢迎使用家庭智能中心"
  }'
```

## API文档

启动服务后，访问以下地址查看完整的API文档：

- Swagger UI: http://localhost:1337/docs
- ReDoc: http://localhost:1337/redoc

## 配置说明

配置文件位于 `config/` 目录下：

### LLM配置 (config/llm.yaml)

```yaml
default_engine: openai
engines:
  openai:
    type: cloud
    enabled: true
    priority: 1  # 优先级，数值越小优先级越高
    model: gpt-3.5-turbo
    api_key: ${OPENAI_API_KEY}
    base_url: https://api.openai.com/v1
  ollama:
    type: local
    enabled: false
    priority: 2  # 优先级，数值越小优先级越高
    model: gpt-3.5-turbo  # 可以与openai使用相同的模型
    base_url: http://localhost:11434
```

**配置说明：**
- `priority`: 引擎优先级，数值越小优先级越高。当省略`engine`参数但指定`model`参数时，系统会自动选择优先级最高的引擎
- `model`: 引擎支持的模型名称。多个引擎可以配置相同的模型名称，实现智能路由和自动降级
- `enabled`: 是否启用该引擎。只有启用的引擎才会参与路由选择

### ASR配置 (config/asr.yaml)

```yaml
default_engine: openai
engines:
  openai:
    type: cloud
    enabled: true
    priority: 1
    model: whisper-1
    api_key: ${OPENAI_API_KEY}
    language: zh
  baidu:
    type: cloud
    enabled: false
    priority: 2
    api_key: ${BAIDU_API_KEY}
    secret_key: ${BAIDU_SECRET_KEY}
    language: zh-CN
```

### TTS配置 (config/tts.yaml)

```yaml
default_engine: openai
engines:
  openai:
    type: cloud
    enabled: true
    priority: 1
    voice: alloy
    api_key: ${OPENAI_API_KEY}
  edge:
    type: local
    enabled: false
    priority: 2
    voice: zh-CN-XiaoxiaoNeural
```

### 服务器配置 (config/server.yaml)

```yaml
host: 0.0.0.0
port: 1337
debug: false
cors_origins:
  - '*'
auth:
  enabled: false
  token: your-secure-token-here
```

## 支持的引擎

### LLM引擎
- OpenAI (GPT-3.5, GPT-4)
- Anthropic (Claude)
- Ollama (本地推理)

### ASR引擎
- OpenAI Whisper
- 百度语音识别
- 阿里云语音识别

### TTS引擎
- OpenAI TTS
- Microsoft Edge TTS (免费)
- 百度语音合成

## 项目结构

```
home-intelligence-center/
├── config/              # 配置文件
│   ├── llm.yaml
│   ├── asr.yaml
│   ├── tts.yaml
│   └── server.yaml
├── src/
│   ├── api/            # API主应用
│   │   └── main.py
│   ├── routes/         # API路由
│   │   ├── llm.py
│   │   ├── asr.py
│   │   └── tts.py
│   ├── engines/        # 引擎实现
│   │   ├── llm/
│   │   ├── asr/
│   │   └── tts/
│   └── utils/          # 工具模块
├── models/             # 本地模型存储
├── logs/               # 日志文件
└── requirements.txt    # 依赖文件
```

## ESP32集成

ESP32语音助手可以通过简单的HTTP请求与智能中心通信：

```cpp
// LLM对话
HTTPClient http;
http.begin("http://192.168.1.100:1337/api/v1/llm/chat");
http.addHeader("Content-Type", "application/json");
String json = "{\"messages\":[{\"role\":\"user\",\"content\":\"你好\"}]}";
int httpCode = http.POST(json);
String response = http.getString();
```

## 开发

### 运行测试

```bash
pytest tests/
```

### 代码格式化

```bash
black src/
```

### 代码检查

```bash
flake8 src/
```

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request！

## 联系方式

如有问题，请提交Issue或联系开发者。

## 致谢
感谢CodeArts提供AI编程支持！