"""
快速测试OpenAI 1.0+ 新API
"""
import sys
import io
from openai import OpenAI

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 创建客户端
# OpenAI 1.0+ 会自动在base_url后添加/v1，所以base_url应该是根地址
client = OpenAI(
    api_key="dummy",
    base_url="http://localhost:1337/v1"
)

print("测试OpenAI 1.0+ 新API")
print("-" * 50)

# 测试基本对话
try:
    response = client.chat.completions.create(
        model="qwen3.5:0.8b",
        messages=[{"role": "user", "content": "你好"}]
    )
    
    print("Success: 基本对话成功")
    print(f"回复: {response.choices[0].message.content}")
    print(f"Tokens: {response.usage.total_tokens}")
except Exception as e:
    print(f"Failed: {e}")

print()
print("OpenAI 1.0+ 新API测试完成！")
