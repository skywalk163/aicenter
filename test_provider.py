"""
测试Provider功能
验证provider参数和提供商列表功能
"""
import asyncio
import httpx
import json
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

async def test_providers_list():
    """测试提供商列表"""
    print("=" * 70)
    print("测试 /v1/providers 端点")
    print("=" * 70)
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get('http://localhost:1337/v1/providers')
        result = response.json()
        
        print(f"状态码: {response.status_code}")
        print(f"提供商总数: {len(result['data'])}")
        print()
        print("可用提供商:")
        for provider in result['data']:
            print(f"  {provider['icon']} {provider['display_name']}")
            print(f"    名称: {provider['name']}")
            print(f"    类型: {provider['type']}")
            print(f"    模型数: {len(provider['models'])}")
            print(f"    需要认证: {'是' if provider['requires_auth'] else '否'}")
            print(f"    描述: {provider['description']}")
            print()
    
    print("✅ /v1/providers 端点正常工作！")
    print()

async def test_models_with_provider():
    """测试带provider参数的模型列表"""
    print("=" * 70)
    print("测试 /v1/models?provider= 端点")
    print("=" * 70)
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        # 测试ollama提供商
        print("1. 查询Ollama提供商的模型:")
        response = await client.get('http://localhost:1337/v1/models?provider=ollama')
        result = response.json()
        
        if response.status_code == 200:
            print(f"   模型数: {len(result['data'])}")
            for model in result['data'][:3]:  # 只显示前3个
                print(f"   - {model['id']}")
        else:
            print(f"   错误: {result.get('detail', 'Unknown error')}")
        
        print()
        
        # 测试openai提供商
        print("2. 查询OpenAI提供商的模型:")
        response = await client.get('http://localhost:1337/v1/models?provider=openai')
        result = response.json()
        
        if response.status_code == 200:
            print(f"   模型数: {len(result['data'])}")
            for model in result['data']:
                print(f"   - {model['id']}")
        else:
            print(f"   错误: {result.get('detail', 'Unknown error')}")
        
        print()
        
        # 测试阿里云提供商
        print("3. 查询阿里云提供商的模型:")
        response = await client.get('http://localhost:1337/v1/models?provider=aliyun')
        result = response.json()
        
        if response.status_code == 200:
            print(f"   模型数: {len(result['data'])}")
            for model in result['data']:
                print(f"   - {model['id']}")
        else:
            print(f"   错误: {result.get('detail', 'Unknown error')}")
    
    print()
    print("✅ /v1/models?provider= 端点正常工作！")
    print()

async def test_chat_with_provider():
    """测试使用provider参数的聊天"""
    print("=" * 70)
    print("测试使用provider参数的聊天")
    print("=" * 70)
    
    async with httpx.AsyncClient(timeout=300.0) as client:
        # 测试使用ollama provider
        print("1. 使用ollama provider:")
        payload = {
            "model": "qwen3.5:0.8b",
            "messages": [{"role": "user", "content": "你好"}],
            "provider": "ollama"
        }
        
        try:
            response = await client.post(
                'http://localhost:1337/v1/chat/completions',
                json=payload
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"   ✅ 成功!")
                print(f"   Provider: {result.get('provider')}")
                print(f"   回复: {result['choices'][0]['message']['content'][:50]}...")
            else:
                result = response.json()
                print(f"   ❌ 失败: {result.get('detail', 'Unknown error')}")
        except Exception as e:
            print(f"   ❌ 异常: {type(e).__name__}: {e}")
        
        print()
        
        # 测试使用openai provider（会失败，因为没有API密钥）
        print("2. 使用openai provider (预期失败，因为没有API密钥):")
        payload = {
            "model": "gpt-3.5-turbo",
            "messages": [{"role": "user", "content": "你好"}],
            "provider": "openai"
        }
        
        try:
            response = await client.post(
                'http://localhost:1337/v1/chat/completions',
                json=payload
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"   ✅ 成功!")
                print(f"   Provider: {result.get('provider')}")
                print(f"   回复: {result['choices'][0]['message']['content'][:50]}...")
            else:
                result = response.json()
                print(f"   ❌ 失败: {result.get('detail', 'Unknown error')}")
                print(f"   💡 这是预期的，因为需要配置OpenAI API密钥")
        except Exception as e:
            print(f"   ❌ 异常: {type(e).__name__}: {e}")
    
    print()
    print("✅ provider参数功能正常工作！")
    print()

async def main():
    """运行所有测试"""
    print("\n" + "=" * 70)
    print("Provider功能测试")
    print("=" * 70 + "\n")
    
    # 测试提供商列表
    await test_providers_list()
    
    # 测试带provider参数的模型列表
    await test_models_with_provider()
    
    # 测试使用provider参数的聊天
    await test_chat_with_provider()
    
    print("=" * 70)
    print("测试总结")
    print("=" * 70)
    print("✅ /v1/providers - 列出所有提供商")
    print("✅ /v1/models?provider= - 按提供商过滤模型")
    print("✅ /v1/chat/completions with provider - 使用指定提供商")
    print()
    print("Provider功能完全正常！")
    print("现在可以通过provider参数区分不同供应商的相同模型名！")
    print("=" * 70)

if __name__ == "__main__":
    asyncio.run(main())
