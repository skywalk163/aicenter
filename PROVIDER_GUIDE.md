# Provider功能指南

## 概述

家庭智能中心现在支持**Provider（供应商）机制**，这是参考OpenClaw、CherryStudio和aisuite等优秀工具设计的增强功能。

通过provider参数，你可以：
- 🎯 **精确区分**不同供应商提供的相同名称模型
- 🔀 **灵活切换**不同的AI服务提供商
- 🌐 **统一接口**访问国内外各种大模型
- 🏠 **本地优先**支持本地推理和云端服务

## 支持的供应商

### 本地供应商

| 图标 | 名称 | 类型 | 模型示例 | 认证 |
|------|------|------|----------|------|
| 🤖 | Ollama Local | 本地 | qwen3.5:0.8b, llama3.2:3b | 否 |

### 国内供应商

| 图标 | 名称 | 类型 | 模型示例 | 认证 |
|------|------|------|----------|------|
| 🔍 | 百度文心一言 | 云端 | ernie-bot-4, ernie-bot-turbo | 是 |
| ☁️ | 阿里通义千问 | 云端 | qwen-turbo, qwen-max | 是 |
| 🧠 | 智谱GLM | 云端 | glm-4, glm-4-flash | 是 |
| 🐧 | 腾讯混元 | 云端 | hunyuan-lite, hunyuan-pro | 是 |

### 国外供应商

| 图标 | 名称 | 类型 | 模型示例 | 认证 |
|------|------|------|----------|------|
| 🌐 | OpenAI | 云端 | gpt-3.5-turbo, gpt-4 | 是 |
| 🔮 | DeepSeek | 云端 | deepseek-chat, deepseek-coder | 是 |

## API端点

### 1. 列出所有提供商

```bash
GET /v1/providers
```

**响应示例：**
```json
{
  "object": "list",
  "data": [
    {
      "name": "ollama",
      "display_name": "Ollama Local",
      "type": "local",
      "models": ["qwen3.5:0.8b", "llama3.2:3b"],
      "requires_auth": false,
      "description": "本地Ollama推理服务",
      "icon": "🤖"
    },
    {
      "name": "baidu",
      "display_name": "百度文心一言",
      "type": "cloud",
      "models": ["ernie-bot-4", "ernie-bot-turbo"],
      "requires_auth": true,
      "description": "百度文心一言大模型",
      "icon": "🔍"
    }
  ]
}
```

### 2. 获取特定提供商信息

```bash
GET /v1/providers/{provider_name}
```

**示例：**
```bash
curl http://localhost:1337/v1/providers/ollama
```

### 3. 列出所有模型

```bash
GET /v1/models
```

### 4. 按提供商过滤模型

```bash
GET /v1/models?provider={provider_name}
```

**示例：**
```bash
# 只查看Ollama的模型
curl http://localhost:1337/v1/models?provider=ollama

# 只查看OpenAI的模型
curl http://localhost:1337/v1/models?provider=openai

# 只查看阿里云的模型
curl http://localhost:1337/v1/models?provider=aliyun
```

### 5. 使用Provider进行对话

```bash
POST /v1/chat/completions
```

**请求体：**
```json
{
  "model": "qwen3.5:0.8b",
  "messages": [
    {"role": "user", "content": "你好"}
  ],
  "provider": "ollama"
}
```

**Python示例：**
```python
from openai import OpenAI

# 创建客户端（OpenAI 1.0+ 新API）
client = OpenAI(
    api_key="dummy",  # 家庭智能中心不需要真实密钥
    base_url="http://localhost:1337"
)

# 使用Ollama provider
response = client.chat.completions.create(
    model="qwen3.5:0.8b",
    messages=[{"role": "user", "content": "你好"}],
    provider="ollama"  # 指定provider
)

print(response.choices[0].message.content)

# 使用阿里云provider
response = client.chat.completions.create(
    model="qwen-turbo",
    messages=[{"role": "user", "content": "你好"}],
    provider="aliyun"  # 指定provider
)

print(response.choices[0].message.content)

# 流式输出示例
completion = client.chat.completions.create(
    model="qwen3.5:0.8b",
    messages=[{"role": "user", "content": "你好"}],
    stream=True
)

for chunk in completion:
    if chunk.choices[0].delta.content is not None:
        print(chunk.choices[0].delta.content, end="")
```

## 使用场景

### 场景1：区分同名模型

不同供应商可能有相同名称的模型，通过provider可以精确指定：

```json
{
  "model": "gpt-3.5-turbo",
  "provider": "ollama"  // 使用Ollama本地模型
}

{
  "model": "gpt-3.5-turbo", 
  "provider": "openai"  // 使用OpenAI云端模型
}
```

### 场景2：按需切换供应商

根据需求灵活切换不同的供应商：

```python
# 本地推理（快速、免费）
response = chat("你好", provider="ollama")

# 需要更强能力时切换到云端
response = chat("复杂问题", provider="aliyun")
```

### 场景3：成本优化

优先使用本地模型，必要时才使用付费服务：

```python
def ask_question(question):
    # 先尝试本地模型
    try:
        return chat(question, provider="ollama")
    except:
        # 失败则使用云端模型
        return chat(question, provider="aliyun")
```

## 配置供应商

### 本地Ollama

已预配置，无需额外设置。

### 云端供应商

需要在配置文件中添加API密钥：

**config/llm.yaml**
```yaml
baidu:
  api_key: ${BAIDU_API_KEY}
  secret_key: ${BAIDU_SECRET_KEY}

aliyun:
  api_key: ${ALIYUN_ACCESS_KEY}

zhipu:
  api_key: ${ZHIPU_API_KEY}

tencent:
  api_key: ${TENCENT_API_KEY}
```

**.env文件**
```bash
BAIDU_API_KEY=your_baidu_api_key
BAIDU_SECRET_KEY=your_baidu_secret_key
ALIYUN_ACCESS_KEY=your_aliyun_access_key
ZHIPU_API_KEY=your_zhipu_api_key
TENCENT_API_KEY=your_tencent_api_key
```

## 与aisuite对比

家庭智能中心 vs 吴恩达的aisuite：

| 特性 | 家庭智能中心 | aisuite |
|------|--------------|---------|
| 本地推理 | ✅ Ollama支持 | ❌ 仅云端 |
| 国内模型 | ✅ 丰富支持 | ⚠️ 有限 |
| Provider机制 | ✅ 支持 | ✅ 支持 |
| OpenAI兼容 | ✅ 完全兼容 | ✅ 兼容 |
| 部署方式 | ✅ 自托管 | ⚠️ 云服务 |
| 隐私保护 | ✅ 本地优先 | ❌ 云端 |

## 最佳实践

1. **默认使用本地模型**：设置ollama为默认provider
2. **按需切换**：根据任务复杂度选择合适的provider
3. **成本控制**：监控云端API使用量
4. **容错机制**：本地失败时自动切换到云端
5. **缓存策略**：缓存常见问题的答案

## 故障排查

### Provider不存在

```bash
curl http://localhost:1337/v1/providers
```
检查provider是否在列表中。

### API密钥错误

检查.env文件中的API密钥配置是否正确。

### 模型不可用

```bash
curl http://localhost:1337/v1/models?provider={provider_name}
```
检查该provider是否支持指定模型。

## 总结

Provider机制使家庭智能中心成为一个强大的AI服务中继平台，可以：
- 🎯 精确控制使用哪个供应商的模型
- 🔄 灵活切换不同的AI服务
- 💰 优化成本（本地优先）
- 🌐 支持国内外各种大模型

这是对aisuite概念的本地化增强版本，更适合国内用户使用！
