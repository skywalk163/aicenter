"""
家庭智能中心 - 完整功能演示
展示Provider机制和OpenAI兼容API的所有功能
"""
import asyncio
import httpx
import json
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

BASE_URL = "http://localhost:1337"

async def demo():
    print("=" * 70)
    print("家庭智能中心 - 完整功能演示")
    print("类似aisuite的国内增强版本")
    print("=" * 70)
    print()
    
    async with httpx.AsyncClient(timeout=300.0) as client:
        
        # 1. 展示所有提供商
        print("1️⃣ 查看所有可用的AI服务提供商")
        print("-" * 70)
        response = await client.get(f"{BASE_URL}/v1/providers")
        providers = response.json()['data']
        
        print(f"共支持 {len(providers)} 个提供商:")
        for p in providers:
            auth_status = "✅" if not p['requires_auth'] else "🔑"
            print(f"  {p['icon']} {p['display_name']} ({p['type']}) {auth_status}")
            print(f"     {p['description']}")
            print(f"     模型: {', '.join(p['models'][:3])}...")
        print()
        
        # 2. 展示模型列表
        print("2️⃣ 查看所有可用模型")
        print("-" * 70)
        response = await client.get(f"{BASE_URL}/v1/models")
        models = response.json()['data']
        
        print(f"共支持 {len(models)} 个模型")
        print("按提供商分类:")
        
        # 按provider分组
        from collections import defaultdict
        models_by_provider = defaultdict(list)
        for model in models:
            models_by_provider[model['provider']].append(model['id'])
        
        for provider_name, model_list in models_by_provider.items():
            provider = next(p for p in providers if p['name'] == provider_name)
            print(f"  {provider['icon']} {provider['display_name']}:")
            print(f"     {', '.join(model_list[:5])}...")
        print()
        
        # 3. 按提供商过滤模型
        print("3️⃣ 按提供商过滤模型")
        print("-" * 70)
        
        for provider_name in ['ollama', 'openai', 'aliyun']:
            response = await client.get(f"{BASE_URL}/v1/models?provider={provider_name}")
            models = response.json()['data']
            provider = next(p for p in providers if p['name'] == provider_name)
            
            model_names = [m['id'] for m in models]
            print(f"{provider['icon']} {provider['display_name']}: {len(models)} 个模型")
            print(f"   {', '.join(model_names)}")
        print()
        
        # 4. 使用provider进行对话
        print("4️⃣ 使用Provider进行对话")
        print("-" * 70)
        
        test_cases = [
            {
                "name": "本地Ollama推理",
                "payload": {
                    "model": "qwen3.5:0.8b",
                    "messages": [{"role": "user", "content": "你好，请用一句话介绍你自己"}],
                    "provider": "ollama"
                }
            },
            {
                "name": "使用OpenAI兼容格式（自动选择Ollama）",
                "payload": {
                    "model": "qwen3.5:0.8b",
                    "messages": [{"role": "user", "content": "你好"}]
                }
            }
        ]
        
        for test_case in test_cases:
            print(f"📝 {test_case['name']}:")
            
            try:
                response = await client.post(
                    f"{BASE_URL}/v1/chat/completions",
                    json=test_case['payload']
                )
                
                if response.status_code == 200:
                    result = response.json()
                    content = result['choices'][0]['message']['content']
                    provider_used = result.get('provider', 'unknown')
                    
                    print(f"   ✅ 成功!")
                    print(f"   📊 Provider: {provider_used}")
                    print(f"   💬 回复: {content[:80]}...")
                    print(f"   🔢 Tokens: {result['usage']['total_tokens']}")
                else:
                    result = response.json()
                    print(f"   ❌ 失败: {result.get('detail', 'Unknown error')}")
            except Exception as e:
                print(f"   ❌ 异常: {type(e).__name__}: {e}")
            
            print()
        
        # 5. 对比不同provider
        print("5️⃣ Provider机制的优势")
        print("-" * 70)
        print("通过provider参数，你可以:")
        print()
        print("  🎯 精确指定使用哪个供应商的模型")
        print("  🔄 灵活切换不同的AI服务")
        print("  💰 优化成本（本地优先，云端备份）")
        print("  🌐 统一接口访问国内外各种大模型")
        print("  🔒 保护隐私（本地推理）")
        print()
        
        # 6. 使用示例
        print("6️⃣ 使用示例")
        print("-" * 70)
        print()
        
        print("Python代码示例:")
        print("""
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
    provider="ollama"  # 指定provider
)

# 使用阿里云通义千问
response = client.chat.completions.create(
    model="qwen-turbo",
    messages=[{"role": "user", "content": "你好"}],
    provider="aliyun"  # 指定provider
)

# 使用百度文心一言
response = client.chat.completions.create(
    model="ernie-bot-turbo",
    messages=[{"role": "user", "content": "你好"}],
    provider="baidu"  # 指定provider
)

# 流式输出示例
completion = client.chat.completions.create(
    model="qwen3.5:0.8b",
    messages=[{"role": "user", "content": "你好"}],
    stream=True
)

for chunk in completion:
    if chunk.choices[0].delta.content is not None:
        print(chunk.choices[0].delta.content, end="")
        """)
        
        print("curl命令示例:")
        print("""
# 查看所有提供商
curl http://localhost:1337/v1/providers

# 查看特定提供商的模型
curl http://localhost:1337/v1/models?provider=ollama

# 使用指定provider进行对话
curl http://localhost:1337/v1/chat/completions \\
  -H "Content-Type: application/json" \\
  -d '{
    "model": "qwen3.5:0.8b",
    "messages": [{"role": "user", "content": "你好"}],
    "provider": "ollama"
  }'
        """)
    
    print()
    print("=" * 70)
    print("🎉 演示完成！")
    print("=" * 70)
    print()
    print("家庭智能中心 - 类似aisuite的国内增强版本")
    print("✅ 支持Provider机制区分不同供应商")
    print("✅ 支持国内外各种大模型")
    print("✅ 本地优先，隐私保护")
    print("✅ OpenAI完全兼容")
    print("✅ 统一接口，易于使用")
    print()
    print("📚 详细文档请查看: PROVIDER_GUIDE.md")
    print("=" * 70)

if __name__ == "__main__":
    asyncio.run(demo())
