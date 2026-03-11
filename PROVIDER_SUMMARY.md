# 家庭智能中心 - Provider功能实现总结

## 🎯 项目定位

家庭智能中心现在是**类似吴恩达aisuite的国内增强版本**，提供：

- ✅ **Provider机制** - 精确区分不同供应商的相同模型名
- ✅ **国内模型支持** - 百度文心、阿里通义、智谱GLM、腾讯混元等
- ✅ **本地推理** - Ollama本地推理支持
- ✅ **OpenAI兼容** - 完全兼容OpenAI API格式
- ✅ **统一接口** - 一个地址访问所有AI服务

## 📊 支持的供应商

### 本地供应商 (1个)
- 🤖 **Ollama Local** - 本地推理，无需API密钥

### 国内供应商 (4个)
- 🔍 **百度文心一言** - ernie-bot系列
- ☁️ **阿里通义千问** - qwen系列
- 🧠 **智谱GLM** - glm系列
- 🐧 **腾讯混元** - hunyuan系列

### 国外供应商 (2个)
- 🌐 **OpenAI** - gpt系列
- 🔮 **DeepSeek** - deepseek系列

**总计：7个供应商，29个模型**

## 🔧 核心功能

### 1. Provider列表API
```bash
GET /v1/providers
```
返回所有可用的AI服务提供商信息。

### 2. 按Provider过滤模型
```bash
GET /v1/models?provider={provider_name}
```
只返回指定提供商的模型。

### 3. 使用Provider进行对话
```bash
POST /v1/chat/completions
```
在请求中添加`provider`参数指定使用的供应商。

## 💡 使用示例

### Python示例
```python
from openai import OpenAI

# 创建客户端（OpenAI 1.0+ 新API）
client = OpenAI(
    api_key="dummy",  # 家庭智能中心不需要真实密钥
    base_url="http://localhost:1337"
)

# 使用本地Ollama
response = client.chat.completions.create(
    model="qwen3.5:0.8b",
    messages=[{"role": "user", "content": "你好"}],
    provider="ollama"
)

print(response.choices[0].message.content)

# 使用阿里云通义千问
response = client.chat.completions.create(
    model="qwen-turbo",
    messages=[{"role": "user", "content": "你好"}],
    provider="aliyun"
)

print(response.choices[0].message.content)

# 使用百度文心一言
response = client.chat.completions.create(
    model="ernie-bot-turbo",
    messages=[{"role": "user", "content": "你好"}],
    provider="baidu"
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

### curl示例
```bash
# 查看所有提供商
curl http://localhost:1337/v1/providers

# 查看Ollama的模型
curl http://localhost:1337/v1/models?provider=ollama

# 使用Ollama进行对话
curl http://localhost:1337/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen3.5:0.8b",
    "messages": [{"role": "user", "content": "你好"}],
    "provider": "ollama"
  }'
```

## 🆚 与aisuite对比

| 特性 | 家庭智能中心 | aisuite |
|------|--------------|---------|
| 本地推理 | ✅ Ollama支持 | ❌ 仅云端 |
| 国内模型 | ✅ 丰富支持 | ⚠️ 有限 |
| Provider机制 | ✅ 支持 | ✅ 支持 |
| OpenAI兼容 | ✅ 完全兼容 | ✅ 兼容 |
| 部署方式 | ✅ 自托管 | ⚠️ 云服务 |
| 隐私保护 | ✅ 本地优先 | ❌ 云端 |
| 中文优化 | ✅ 针对国内 | ⚠️ 通用 |

## 🎨 架构设计

### Provider注册表
```python
class ProviderRegistry:
    - register()  # 注册提供商
    - get()       # 获取提供商信息
    - list_all()  # 列出所有提供商
    - find_provider_for_model()  # 查找支持模型的提供商
```

### Provider路由
```
/v1/providers           # 列出所有提供商
/v1/providers/{name}    # 获取特定提供商信息
/v1/models?provider=    # 按提供商过滤模型
/v1/chat/completions    # 支持provider参数
```

### 模型映射
- 自动将OpenAI模型名映射到本地模型
- 支持通过provider精确指定供应商
- 智能选择最合适的提供商

## 🚀 优势

1. **统一接口** - 一个地址访问所有AI服务
2. **灵活切换** - 轻松切换不同供应商
3. **成本优化** - 本地优先，云端备份
4. **隐私保护** - 数据不离开本地网络
5. **国内友好** - 支持国内主流大模型
6. **易于集成** - 现有软件无需修改

## 📝 配置供应商

### 本地Ollama
已预配置，无需额外设置。

### 云端供应商
在`config/llm.yaml`中配置API密钥：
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

## 🎯 使用场景

### 场景1：区分同名模型
```json
{
  "model": "gpt-3.5-turbo",
  "provider": "ollama"  // 使用本地模型
}

{
  "model": "gpt-3.5-turbo", 
  "provider": "openai"  // 使用OpenAI云端模型
}
```

### 场景2：成本优化
```python
def ask_question(question):
    try:
        # 先尝试本地模型（免费）
        return chat(question, provider="ollama")
    except:
        # 失败则使用云端模型（付费）
        return chat(question, provider="aliyun")
```

### 场景3：按需切换
```python
# 简单问题用本地模型
simple_response = chat("你好", provider="ollama")

# 复杂问题用云端模型
complex_response = chat("复杂问题", provider="aliyun")
```

## ✅ 测试结果

所有功能测试通过：
- ✅ /v1/providers - 列出所有提供商
- ✅ /v1/models?provider= - 按提供商过滤模型
- ✅ /v1/chat/completions with provider - 使用指定提供商
- ✅ 自动模型映射 - OpenAI模型名自动映射到本地
- ✅ 响应格式 - 返回标准OpenAI格式

## 📚 文档

- **PROVIDER_GUIDE.md** - Provider功能详细指南
- **README.md** - 项目总体介绍
- **demo_provider.py** - 功能演示脚本
- **test_provider.py** - 功能测试脚本

## 🎉 总结

家庭智能中心现在是一个功能强大的AI服务中继平台：

1. **Provider机制** - 精确控制使用的供应商
2. **丰富模型支持** - 国内外主流大模型
3. **本地优先** - 隐私保护，成本优化
4. **统一接口** - OpenAI完全兼容
5. **易于使用** - 现有软件无需修改

这是对aisuite概念的**本地化增强版本**，更适合国内用户使用！
