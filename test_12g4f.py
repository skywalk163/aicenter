"""
测试12g4f provider的gpt-4o-mini模型
"""
import asyncio
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from src.utils.config_loader import ConfigManager
from src.engines.llm.factory import LLMEngineFactory

async def test_12g4f():
    """测试12g4f provider"""
    print("=" * 60)
    print("测试 12g4f Provider - gpt-4o-mini 模型")
    print("=" * 60)

    # 加载配置
    config_manager = ConfigManager()
    llm_config = config_manager.get_config('llm')

    # 检查12g4f配置
    if '12g4f' not in llm_config.get('engines', {}):
        print("❌ 错误: 12g4f provider 不存在")
        return

    engine_config = llm_config['engines']['12g4f']
    print(f"\n📋 Provider配置:")
    print(f"  类型: {engine_config['type']}")
    print(f"  状态: {'✅ 启用' if engine_config['enabled'] else '❌ 禁用'}")
    print(f"  优先级: {engine_config['priority']}")
    print(f"  模型: {engine_config['model']}")
    print(f"  Base URL: {engine_config['base_url']}")

    if not engine_config['enabled']:
        print("\n❌ 错误: 12g4f provider 未启用")
        return

    print(f"\n🔄 正在创建引擎实例...")
    try:
        engine = LLMEngineFactory.create_engine('12g4f', engine_config)
        print(f"✅ 引擎创建成功: {type(engine).__name__}")
    except Exception as e:
        print(f"❌ 引擎创建失败: {e}")
        return

    # 准备测试消息
    messages = [
        {"role": "system", "content": "你是一个有用的助手。"},
        {"role": "user", "content": "你好！请用一句话介绍你自己。"}
    ]

    print(f"\n📝 测试消息:")
    for msg in messages:
        print(f"  {msg['role']}: {msg['content']}")

    print(f"\n🚀 正在调用模型...")
    try:
        result = await engine.chat(
            messages=messages,
            max_tokens=100,
            temperature=0.7
        )

        print(f"\n✅ 调用成功！")
        print(f"\n📊 响应信息:")
        print(f"  模型: {result.get('model', 'N/A')}")
        print(f"  使用的tokens: {result.get('usage', {}).get('total_tokens', 'N/A')}")

        print(f"\n💬 模型回复:")
        content = result.get('content', result.get('choices', [{}])[0].get('message', {}).get('content', ''))
        print(f"  {content}")

        print(f"\n🎉 测试成功！12g4f provider 的 gpt-4o-mini 模型工作正常！")

    except Exception as e:
        print(f"\n❌ 调用失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_12g4f())
