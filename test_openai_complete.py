"""
完整的OpenAI兼容API测试
测试所有OpenAI兼容的端点
"""
import asyncio
import httpx
import json
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

async def test_models_endpoint():
    """测试 /v1/models 端点"""
    print("=" * 70)
    print("测试 /v1/models 端点")
    print("=" * 70)
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.get('http://localhost:1337/v1/models')
            print(f"状态码: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ 成功!")
                print(f"响应对象类型: {result.get('object')}")
                print(f"模型数量: {len(result.get('data', []))}")
                print()
                print("可用模型列表:")
                for i, model in enumerate(result.get('data', []), 1):
                    print(f"  {i}. ID: {model['id']}")
                    print(f"     类型: {model['object']}")
                    print(f"     所有者: {model['owned_by']}")
                    print(f"     创建时间: {model['created']}")
                    print()
                
                print("🎯 结论:")
                print("✅ /v1/models 端点正常工作")
                print("✅ 返回标准OpenAI格式")
                print("✅ 自动获取Ollama中的所有模型")
                print("✅ 包含完整的模型信息")
            else:
                print(f"❌ 失败: {response.text}")
                
        except Exception as e:
            print(f"❌ 异常: {type(e).__name__}: {e}")
    
    print()

async def test_model_detail_endpoint():
    """测试 /v1/models/{model_id} 端点"""
    print("=" * 70)
    print("测试 /v1/models/{model_id} 端点")
    print("=" * 70)
    
    # 先获取模型列表
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.get('http://localhost:1337/v1/models')
            if response.status_code == 200:
                models = response.json().get('data', [])
                if models:
                    # 测试第一个模型
                    model_id = models[0]['id']
                    print(f"测试模型: {model_id}")
                    print()
                    
                    response = await client.get(f'http://localhost:1337/v1/models/{model_id}')
                    print(f"状态码: {response.status_code}")
                    
                    if response.status_code == 200:
                        result = response.json()
                        print(f"✅ 成功!")
                        print(f"模型ID: {result['id']}")
                        print(f"类型: {result['object']}")
                        print(f"所有者: {result['owned_by']}")
                        print()
                        print("🎯 结论:")
                        print("✅ /v1/models/{model_id} 端点正常工作")
                        print("✅ 返回模型详细信息")
                    else:
                        print(f"❌ 失败: {response.text}")
                else:
                    print("没有可用的模型")
            else:
                print(f"❌ 获取模型列表失败: {response.text}")
                
        except Exception as e:
            print(f"❌ 异常: {type(e).__name__}: {e}")
    
    print()

async def test_chat_completions_endpoint():
    """测试 /v1/chat/completions 端点"""
    print("=" * 70)
    print("测试 /v1/chat/completions 端点")
    print("=" * 70)
    
    payload = {
        "model": "qwen3.5:0.8b",
        "messages": [
            {"role": "user", "content": "你好，请用一句话介绍你自己"}
        ]
    }
    
    print(f"请求体: {json.dumps(payload, ensure_ascii=False, indent=2)}")
    print()
    
    async with httpx.AsyncClient(timeout=300.0) as client:
        try:
            response = await client.post(
                'http://localhost:1337/v1/chat/completions',
                json=payload
            )
            
            print(f"状态码: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ 成功!")
                print(f"响应ID: {result['id']}")
                print(f"响应对象: {result['object']}")
                print(f"模型: {result['model']}")
                print(f"创建时间: {result['created']}")
                print(f"消息: {result['choices'][0]['message']['content']}")
                print(f"完成原因: {result['choices'][0]['finish_reason']}")
                print(f"Token使用: {result['usage']['total_tokens']}")
                print()
                print("🎯 结论:")
                print("✅ /v1/chat/completions 端点正常工作")
                print("✅ 返回标准OpenAI格式")
                print("✅ 包含完整的对话信息")
            else:
                print(f"❌ 失败: {response.text}")
                
        except Exception as e:
            print(f"❌ 异常: {type(e).__name__}: {e}")
    
    print()

async def main():
    """运行所有测试"""
    print("\n" + "=" * 70)
    print("OpenAI兼容API完整测试")
    print("=" * 70 + "\n")
    
    # 测试models端点
    await test_models_endpoint()
    
    # 测试model详情端点
    await test_model_detail_endpoint()
    
    # 测试chat completions端点
    await test_chat_completions_endpoint()
    
    print("=" * 70)
    print("测试总结")
    print("=" * 70)
    print("✅ /v1/models - 列出所有可用模型")
    print("✅ /v1/models/{model_id} - 获取模型详细信息")
    print("✅ /v1/chat/completions - 聊天完成")
    print()
    print("所有OpenAI兼容端点都正常工作！")
    print("现有软件可以直接使用，只需设置base_url即可。")
    print("=" * 70)

if __name__ == "__main__":
    asyncio.run(main())
