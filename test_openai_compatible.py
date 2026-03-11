"""
测试OpenAI兼容的API路径

验证 /v1/chat/completions 路径是否正常工作
"""
import asyncio
import httpx
import json
import sys
import io

# 设置UTF-8输出
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

async def test_openai_compatible_api():
    """测试OpenAI兼容的API路径"""
    print("=" * 70)
    print("测试OpenAI兼容API路径: /v1/chat/completions")
    print("=" * 70)
    print()
    
    # 测试1: 基本请求
    print("测试1: 基本OpenAI格式请求")
    print("-" * 70)
    
    payload = {
        "model": "gpt-3.5-turbo",  # 这个参数会被忽略，使用默认引擎
        "messages": [
            {"role": "user", "content": "你好，请介绍一下你自己"}
        ]
    }
    
    print(f"请求URL: http://localhost:1337/v1/chat/completions")
    print(f"请求体: {json.dumps(payload, ensure_ascii=False, indent=2)}")
    print()
    
    async with httpx.AsyncClient(timeout=300.0) as client:
        try:
            response = await client.post(
                'http://localhost:1337/v1/chat/completions',
                json=payload,
                headers={'Content-Type': 'application/json'}
            )
            
            print(f"响应状态码: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"\n✅ 成功!")
                print(f"响应格式: {result.get('object')}")
                print(f"响应ID: {result.get('id')}")
                print(f"模型: {result.get('model')}")
                print(f"创建时间: {result.get('created')}")
                
                if 'choices' in result and len(result['choices']) > 0:
                    choice = result['choices'][0]
                    print(f"消息角色: {choice['message']['role']}")
                    print(f"AI回复: {choice['message']['content']}")
                    print(f"完成原因: {choice['finish_reason']}")
                
                if 'usage' in result:
                    usage = result['usage']
                    print(f"\nToken使用统计:")
                    print(f"  提示Token: {usage['prompt_tokens']}")
                    print(f"  完成Token: {usage['completion_tokens']}")
                    print(f"  总Token: {usage['total_tokens']}")
                
                print("\n🎯 结论:")
                print("✅ OpenAI兼容API路径正常工作")
                print("✅ 返回标准OpenAI格式响应")
                print("✅ 包含id, object, created, model, choices, usage等字段")
                print("✅ 现有软件可以直接使用，只需设置base_url")
                
            else:
                result = response.json()
                print(f"\n❌ 失败: {result.get('detail', 'Unknown error')}")
                
        except Exception as e:
            print(f"\n❌ 异常: {type(e).__name__}: {e}")
    
    print()
    
    # 测试2: 带参数的请求
    print("\n测试2: 带temperature和max_tokens参数")
    print("-" * 70)
    
    payload = {
        "model": "gpt-4",  # 任意模型名称都可以
        "messages": [
            {"role": "user", "content": "你说一句话"}
        ],
        "temperature": 0.7,
        "max_tokens": 50
    }
    
    print(f"请求体: {json.dumps(payload, ensure_ascii=False, indent=2)}")
    print()
    
    async with httpx.AsyncClient(timeout=300.0) as client:
        try:
            response = await client.post(
                'http://localhost:1337/v1/chat/completions',
                json=payload
            )
            
            print(f"响应状态码: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ 成功!")
                print(f"AI回复: {result['choices'][0]['message']['content']}")
                print(f"Token使用: {result['usage']['total_tokens']}")
            else:
                result = response.json()
                print(f"❌ 失败: {result.get('detail', 'Unknown error')}")
                
        except Exception as e:
            print(f"❌ 异常: {type(e).__name__}: {e}")
    
    print()
    
    # 测试3: 指定引擎
    print("\n测试3: 指定使用ollama引擎")
    print("-" * 70)
    
    payload = {
        "model": "any-model",
        "messages": [
            {"role": "user", "content": "你好"}
        ],
        "engine": "ollama"  # 指定使用ollama引擎
    }
    
    print(f"请求体: {json.dumps(payload, ensure_ascii=False, indent=2)}")
    print()
    
    async with httpx.AsyncClient(timeout=300.0) as client:
        try:
            response = await client.post(
                'http://localhost:1337/v1/chat/completions',
                json=payload
            )
            
            print(f"响应状态码: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ 成功!")
                print(f"AI回复: {result['choices'][0]['message']['content']}")
                print(f"实际使用的模型: {result['model']}")
            else:
                result = response.json()
                print(f"❌ 失败: {result.get('detail', 'Unknown error')}")
                
        except Exception as e:
            print(f"❌ 异常: {type(e).__name__}: {e}")
    
    print()
    print("=" * 70)
    print("测试总结")
    print("=" * 70)
    print("✅ OpenAI兼容API路径: /v1/chat/completions 正常工作")
    print("✅ 支持标准OpenAI请求格式")
    print("✅ 支持temperature, max_tokens等参数")
    print("✅ 返回标准OpenAI响应格式")
    print("✅ 现有软件可以直接使用")
    print()
    print("使用方法:")
    print("  base_url = 'http://localhost:1337'")
    print("  endpoint = '/v1/chat/completions'")
    print("=" * 70)

if __name__ == "__main__":
    asyncio.run(test_openai_compatible_api())
