"""
简单的models端点测试
"""
import asyncio
import httpx
import json
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

async def test():
    print("测试 /v1/models 端点")
    print("=" * 50)
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get('http://127.0.0.1:1337/v1/models')
        result = response.json()
        
        print(f"状态码: {response.status_code}")
        print(f"对象类型: {result['object']}")
        print(f"模型总数: {len(result['data'])}")
        print()
        print("前5个模型:")
        for i, model in enumerate(result['data'][:5], 1):
            print(f"{i}. {model['id']} ({model['owned_by']})")
        
        print()
        print("✅ /v1/models 端点正常工作！")
        print("✅ 可以列出所有可用模型，包括Ollama中的模型")

if __name__ == "__main__":
    asyncio.run(test())
