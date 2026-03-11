#!/usr/bin/env python3
"""
家庭智能中心启动脚本
"""
import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.api.main import main

if __name__ == "__main__":
    main()
