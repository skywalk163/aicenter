import asyncio
import httpx
import json
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

async def quick_test():
    """快速测试OpenAI兼容API"""
    print("测试OpenAI兼容API: /v1/chat/completions")
    print("-" * 50)
    
    payload = {
        "model": "gpt-3.5-turbo",
        "messages": [{"role": "user", "content": "你好"}]
    }
    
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
                print(f"响应格式: {result.get('object')}")
                print(f"AI回复: {result['choices'][0]['message']['content']}")
                print(f"Token使用: {result['usage']['total_tokens']}")
            else:
                print(f"❌ 失败: {response.text}")
                
        except Exception as e:
            print(f"❌ 异常: {e}")

if __name__ == "__main__":
    asyncio.run(quick_test())
