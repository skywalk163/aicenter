import asyncio
import httpx
import json
import sys
import io

# 设置UTF-8输出
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

async def test_openai():
    """测试OpenAI引擎"""
    print("=" * 60)
    print("测试 OpenAI 引擎 (需要配置OPENAI_API_KEY)")
    print("=" * 60)
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        payload = {
            'messages': [{'role': 'user', 'content': '你好，请介绍一下你自己'}],
            'engine': 'openai',
            'model': 'gpt-3.5-turbo'
        }
        
        try:
            print("正在发送请求到家庭智能中心...")
            print(f"URL: http://localhost:1337/api/v1/llm/chat")
            print(f"Payload: {json.dumps(payload, ensure_ascii=False, indent=2)}")
            print()
            
            response = await client.post('http://localhost:1337/api/v1/llm/chat', json=payload)
            print(f'Status: {response.status_code}')
            
            if response.status_code == 200:
                result = response.json()
                print(f'\n✅ 成功!')
                print(f'Success: {result.get("success")}')
                print(f'Response: {result.get("response", "")}')
                print(f'Engine: {result.get("engine")}')
                print(f'Model: {result.get("model", "")}')
                if 'usage' in result:
                    print(f'Usage: {result["usage"]}')
            else:
                result = response.json()
                print(f'\n❌ 失败!')
                print(f'Error: {result.get("detail", "Unknown error")}')
                print('\n提示: 请确保已配置OPENAI_API_KEY环境变量或在config/llm.yaml中配置API密钥')
        except httpx.TimeoutException:
            print('\n⏱️ 超时!')
            print('OpenAI响应超时')
        except Exception as e:
            print(f'\n❌ 异常!')
            print(f'Exception: {type(e).__name__}: {e}')
            print('\n提示: 请确保已配置OPENAI_API_KEY环境变量或在config/llm.yaml中配置API密钥')
    
    print()

if __name__ == "__main__":
    asyncio.run(test_openai())
