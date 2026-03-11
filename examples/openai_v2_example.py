"""
OpenAI 1.0+ 新API使用示例
家庭智能中心支持OpenAI 1.0+版本的客户端调用方式
"""
from openai import OpenAI

# 创建客户端（OpenAI 1.0+ 新API）
# 注意：OpenAI 1.0+ 会自动在base_url后添加/v1，所以base_url应该是根地址
client = OpenAI(
    api_key="dummy",  # 家庭智能中心不需要真实密钥，可以填任意值
    base_url="http://localhost:1337/v1"
)

print("=" * 70)
print("OpenAI 1.0+ 新API使用示例")
print("=" * 70)
print()

# 示例1: 基本对话
print("1️⃣ 基本对话示例")
print("-" * 70)

response = client.chat.completions.create(
    model="qwen3.5:0.8b",
    messages=[
        {"role": "user", "content": "你好，请介绍一下你自己"}
    ]
)

print(f"模型: {response.model}")
print(f"回复: {response.choices[0].message.content}")
print(f"Provider: {response.provider if hasattr(response, 'provider') else 'N/A'}")
print(f"Token使用: {response.usage.total_tokens}")
print()

# 示例2: 使用provider参数
print("2️⃣ 使用Provider参数")
print("-" * 70)

response = client.chat.completions.create(
    model="qwen3.5:0.8b",
    messages=[
        {"role": "user", "content": "你好"}
    ],
    provider="ollama"  # 指定使用ollama provider
)

print(f"回复: {response.choices[0].message.content}")
print()

# 示例3: 流式输出
print("3️⃣ 流式输出示例")
print("-" * 70)

completion = client.chat.completions.create(
    model="qwen3.5:0.8b",
    messages=[
        {"role": "user", "content": "请用一句话介绍人工智能"}
    ],
    stream=True
)

print("流式输出: ", end="", flush=True)
for chunk in completion:
    if chunk.choices[0].delta.content is not None:
        print(chunk.choices[0].delta.content, end="", flush=True)
print()
print()

# 示例4: 多轮对话
print("4️⃣ 多轮对话示例")
print("-" * 70)

messages = [
    {"role": "system", "content": "你是一个有用的助手。"},
    {"role": "user", "content": "我的名字叫小明"}
]

response = client.chat.completions.create(
    model="qwen3.5:0.8b",
    messages=messages
)

print(f"AI: {response.choices[0].message.content}")

# 继续对话
messages.append({"role": "assistant", "content": response.choices[0].message.content})
messages.append({"role": "user", "content": "你记得我的名字吗？"})

response = client.chat.completions.create(
    model="qwen3.5:0.8b",
    messages=messages
)

print(f"AI: {response.choices[0].message.content}")
print()

# 示例5: 带参数的对话
print("5️⃣ 带参数的对话")
print("-" * 70)

response = client.chat.completions.create(
    model="qwen3.5:0.8b",
    messages=[
        {"role": "user", "content": "请用一句话介绍人工智能"}
    ],
    temperature=0.7,
    max_tokens=100,
    provider="ollama"
)

print(f"回复: {response.choices[0].message.content}")
print(f"Temperature: {response.usage.prompt_tokens}")
print(f"Max Tokens: {response.usage.completion_tokens}")
print()

# 示例6: 列出可用模型
print("6️⃣ 列出可用模型")
print("-" * 70)

models = client.models.list()
print(f"总模型数: {len(models.data)}")
print("\n前10个模型:")
for i, model in enumerate(models.data[:10], 1):
    print(f"{i}. {model.id} - {model.owned_by}")
print()

# 示例7: 按provider过滤模型
print("7️⃣ 按Provider过滤模型")
print("-" * 70)

# 注意：OpenAI SDK本身不支持provider参数过滤，需要使用HTTP API
# 这里展示如何使用HTTP请求
import httpx

async def filter_models_by_provider(provider_name):
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"http://localhost:1337/v1/models?provider={provider_name}"
        )
        return response.json()

import asyncio

ollama_models = asyncio.run(filter_models_by_provider("ollama"))
print(f"Ollama模型数: {len(ollama_models['data'])}")
for model in ollama_models['data']:
    print(f"  - {model['id']}")
print()

# 示例8: 错误处理
print("8️⃣ 错误处理")
print("-" * 70)

try:
    response = client.chat.completions.create(
        model="non-existent-model",
        messages=[{"role": "user", "content": "你好"}]
    )
except Exception as e:
    print(f"错误类型: {type(e).__name__}")
    print(f"错误信息: {e}")
print()

print("=" * 70)
print("🎉 所有示例完成！")
print("=" * 70)
print()
print("主要变化:")
print("  ❌ 旧API: openai.ChatCompletion.create()")
print("  ✅ 新API: client.chat.completions.create()")
print()
print("  ❌ 旧API: openai.api_base = '...'")
print("  ✅ 新API: OpenAI(base_url='...')")
print()
print("  ❌ 旧API: response['choices'][0]['message']['content']")
print("  ✅ 新API: response.choices[0].message.content")
print()
print("详细文档:")
print("  - OpenAI官方: https://github.com/openai/openai-python")
print("  - 家庭智能中心: PROVIDER_GUIDE.md")
print("=" * 70)
