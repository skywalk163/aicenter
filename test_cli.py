"""
测试CLI命令
"""
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 测试argv
print("测试1: 模拟 'home-intelligence-center config list'")
sys.argv = ['home-intelligence-center', 'config', 'list']
print(f"sys.argv = {sys.argv}")
print(f"sys.argv[1] = {sys.argv[1]}")
print(f"条件判断: {len(sys.argv) > 1 and sys.argv[1] == 'config'}")

from src.cli import main
print("\n执行main()...")
try:
    main()
except Exception as e:
    print(f"错误: {e}")
    import traceback
    traceback.print_exc()
