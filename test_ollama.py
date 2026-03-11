"""
测试Ollama集成
"""
import asyncio
import httpx
import json
import sys
import io

# 设置UTF-8输出
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

BASE_URL = "http://localhost:1337"

async def test_ollama():
    """测试Ollama模型"""
    async with httpx.AsyncClient(timeout=120.0) as client:
        # 测试数据
        payload = {
            "messages": [
                {"role": "user", "content": "你好，请用一句话介绍你自己"}
            ],
            "engine": "ollama",
            "model": "qwen3.5:0.8b",
            "temperature": 0.7,
            "max_tokens": 500
        }
        
        print("发送请求到家庭智能中心...")
        print(f"URL: {BASE_URL}/api/v1/llm/chat")
        print(f"Payload: {json.dumps(payload, ensure_ascii=False, indent=2)}")
        print("\n等待响应...\n")
        
        try:
            response = await client.post(
                f"{BASE_URL}/api/v1/llm/chat",
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            
            print(f"状态码: {response.status_code}")
            print(f"响应头: {dict(response.headers)}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"\n成功! 响应内容:")
                print(json.dumps(result, ensure_ascii=False, indent=2))
                
                if result.get("success"):
                    print(f"\nAI回复: {result['response']}")
                    print(f"使用引擎: {result['engine']}")
                    print(f"使用模型: {result['model']}")
                    if 'usage' in result:
                        print(f"Token使用: {result['usage']}")
                else:
                    print(f"\n请求失败: {result}")
            else:
                print(f"\n请求失败，状态码: {response.status_code}")
                print(f"错误信息: {response.text}")
                
        except httpx.TimeoutException:
            print("\n请求超时! Ollama模型响应时间较长，这是正常现象。")
        except Exception as e:
            print(f"\n发生错误: {type(e).__name__}: {e}")

async def test_direct_ollama():
    """直接测试Ollama服务"""
    async with httpx.AsyncClient(timeout=120.0) as client:
        payload = {
            "model": "qwen3.5:0.8b",
            "messages": [
                {"role": "user", "content": "你好"}
            ],
            "stream": False
        }
        
        print("\n直接测试Ollama服务...")
        print(f"URL: http://127.0.0.1:11434/api/chat")
        print(f"Payload: {json.dumps(payload, ensure_ascii=False, indent=2)}")
        print("\n等待响应...\n")
        
        try:
            response = await client.post(
                "http://127.0.0.1:11434/api/chat",
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            
            print(f"状态码: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"\n成功! Ollama响应:")
                print(json.dumps(result, ensure_ascii=False, indent=2))
                
                if 'message' in result:
                    print(f"\nAI回复: {result['message']['content']}")
            else:
                print(f"\n请求失败，状态码: {response.status_code}")
                print(f"错误信息: {response.text}")
                
        except httpx.TimeoutException:
            print("\n请求超时!")
        except Exception as e:
            print(f"\n发生错误: {type(e).__name__}: {e}")

if __name__ == "__main__":
    print("=" * 60)
    print("测试Ollama集成到家庭智能中心")
    print("=" * 60)
    
    # 先测试直接连接Ollama
    asyncio.run(test_direct_ollama())
    
    print("\n" + "=" * 60)
    print("通过家庭智能中心测试")
    print("=" * 60)
    
    # 再测试通过家庭智能中心
    asyncio.run(test_ollama())
