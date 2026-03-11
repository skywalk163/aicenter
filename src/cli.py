"""
家庭智能中心 - 命令行工具
"""
import sys
import os
from pathlib import Path
import argparse
import yaml
from typing import Dict, Any

# 设置UTF-8编码输出（Windows兼容）
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.detach())
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.detach())



def get_config_dir() -> Path:
    """获取配置目录"""
    if os.name == 'nt':  # Windows
        config_dir = Path(os.environ.get('APPDATA', Path.home())) / 'home-intelligence-center' / 'config'
    else:  # Linux/Mac
        config_dir = Path.home() / '.home-intelligence-center' / 'config'
    return config_dir


def ensure_config_dir() -> Path:
    """确保配置目录存在"""
    config_dir = get_config_dir()
    if not config_dir.exists():
        config_dir.mkdir(parents=True, exist_ok=True)
        print(f"✅ 已创建配置目录: {config_dir}")
    return config_dir


def list_providers(args):
    """列出所有provider"""
    config_dir = ensure_config_dir()

    llm_config_file = config_dir / "llm.yaml"
    if not llm_config_file.exists():
        print("❌ LLM配置文件不存在")
        print("   正在创建默认配置文件...")
        from src.utils.config_loader import ConfigManager

        # 创建ConfigManager实例，不传入config_dir，让它使用默认路径
        # 这样它会自动创建配置文件到正确的位置
        config_manager = ConfigManager()

        # 验证配置文件是否创建成功
        if not llm_config_file.exists():
            print("❌ 配置文件创建失败")
            return
        print("✅ 默认配置文件已创建")

    with open(llm_config_file, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)

    engines = config.get('engines', {})
    if not engines:
        print("❌ 没有配置任何provider")
        return

    print("\n" + "=" * 60)
    print("已配置的Provider列表")
    print("=" * 60 + "\n")

    for idx, (name, engine_config) in enumerate(engines.items(), 1):
        status = "✅ 启用" if engine_config.get('enabled', True) else "❌ 禁用"
        priority = engine_config.get('priority', 999)
        model = engine_config.get('model', 'N/A')
        engine_type = engine_config.get('type', 'N/A')

        print(f"{idx}. {name}")
        print(f"   状态: {status}")
        print(f"   优先级: {priority}")
        print(f"   类型: {engine_type}")
        print(f"   模型: {model}")
        print()


def add_provider(args):
    """添加新的provider"""
    config_dir = ensure_config_dir()

    llm_config_file = config_dir / "llm.yaml"
    if not llm_config_file.exists():
        print("❌ LLM配置文件不存在")
        print("   正在创建默认配置文件...")
        from src.utils.config_loader import ConfigManager
        ConfigManager()
        if not llm_config_file.exists():
            print("❌ 配置文件创建失败")
            return
        print("✅ 默认配置文件已创建")

    # 读取现有配置
    with open(llm_config_file, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)

    engines = config.get('engines', {})

    # 检查provider是否已存在
    if args.name in engines:
        print(f"❌ Provider '{args.name}' 已存在")
        print(f"   如需修改，请先使用删除命令删除现有配置")
        return

    # 构建新的provider配置
    new_provider = {
        'type': args.type,
        'enabled': args.enabled,
        'priority': args.priority,
    }

    # 添加模型
    if args.model:
        new_provider['model'] = args.model

    # 添加API密钥
    if args.api_key:
        new_provider['api_key'] = args.api_key

    # 添加base_url
    if args.base_url:
        new_provider['base_url'] = args.base_url

    # 添加其他参数
    if args.extra_params:
        try:
            extra = yaml.safe_load(args.extra_params)
            new_provider.update(extra)
        except Exception as e:
            print(f"❌ 额外参数格式错误: {e}")
            return

    # 添加到配置
    engines[args.name] = new_provider
    config['engines'] = engines

    # 保存配置
    with open(llm_config_file, 'w', encoding='utf-8') as f:
        yaml.dump(config, f, allow_unicode=True, default_flow_style=False, sort_keys=False)

    print(f"✅ 成功添加Provider: {args.name}")
    print(f"\n配置详情:")
    print(f"  名称: {args.name}")
    print(f"  类型: {args.type}")
    print(f"  优先级: {args.priority}")
    print(f"  状态: {'启用' if args.enabled else '禁用'}")
    if args.model:
        print(f"  模型: {args.model}")
    if args.base_url:
        print(f"  Base URL: {args.base_url}")


def remove_provider(args):
    """删除provider"""
    config_dir = ensure_config_dir()

    llm_config_file = config_dir / "llm.yaml"
    if not llm_config_file.exists():
        print("❌ LLM配置文件不存在")
        print("   正在创建默认配置文件...")
        from src.utils.config_loader import ConfigManager
        ConfigManager()
        if not llm_config_file.exists():
            print("❌ 配置文件创建失败")
            return
        print("✅ 默认配置文件已创建")

    # 读取现有配置
    with open(llm_config_file, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)

    engines = config.get('engines', {})

    # 检查provider是否存在
    if args.name not in engines:
        print(f"❌ Provider '{args.name}' 不存在")
        return

    # 删除provider
    removed_config = engines.pop(args.name)
    config['engines'] = engines

    # 保存配置
    with open(llm_config_file, 'w', encoding='utf-8') as f:
        yaml.dump(config, f, allow_unicode=True, default_flow_style=False, sort_keys=False)

    print(f"✅ 成功删除Provider: {args.name}")
    print(f"\n已删除的配置:")
    print(f"  名称: {args.name}")
    print(f"  类型: {removed_config.get('type', 'N/A')}")


def update_provider(args):
    """更新provider配置"""
    config_dir = ensure_config_dir()

    llm_config_file = config_dir / "llm.yaml"
    if not llm_config_file.exists():
        print("❌ LLM配置文件不存在")
        print("   正在创建默认配置文件...")
        from src.utils.config_loader import ConfigManager
        ConfigManager()
        if not llm_config_file.exists():
            print("❌ 配置文件创建失败")
            return
        print("✅ 默认配置文件已创建")

    # 读取现有配置
    with open(llm_config_file, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)

    engines = config.get('engines', {})

    # 检查provider是否存在
    if args.name not in engines:
        print(f"❌ Provider '{args.name}' 不存在")
        return

    provider = engines[args.name]

    # 更新配置
    if args.type is not None:
        provider['type'] = args.type
    if args.enabled is not None:
        provider['enabled'] = args.enabled
    if args.priority is not None:
        provider['priority'] = args.priority
    if args.model is not None:
        provider['model'] = args.model
    if args.api_key is not None:
        provider['api_key'] = args.api_key
    if args.base_url is not None:
        provider['base_url'] = args.base_url

    # 添加其他参数
    if args.extra_params:
        try:
            extra = yaml.safe_load(args.extra_params)
            provider.update(extra)
        except Exception as e:
            print(f"❌ 额外参数格式错误: {e}")
            return

    engines[args.name] = provider
    config['engines'] = engines

    # 保存配置
    with open(llm_config_file, 'w', encoding='utf-8') as f:
        yaml.dump(config, f, allow_unicode=True, default_flow_style=False, sort_keys=False)

    print(f"✅ 成功更新Provider: {args.name}")


def show_provider(args):
    """显示provider详细信息"""
    config_dir = ensure_config_dir()

    llm_config_file = config_dir / "llm.yaml"
    if not llm_config_file.exists():
        print("❌ LLM配置文件不存在")
        print("   正在创建默认配置文件...")
        from src.utils.config_loader import ConfigManager
        ConfigManager()
        if not llm_config_file.exists():
            print("❌ 配置文件创建失败")
            return
        print("✅ 默认配置文件已创建")

    # 读取配置
    with open(llm_config_file, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)

    engines = config.get('engines', {})

    # 检查provider是否存在
    if args.name not in engines:
        print(f"❌ Provider '{args.name}' 不存在")
        return

    provider = engines[args.name]

    print("\n" + "=" * 60)
    print(f"Provider详情: {args.name}")
    print("=" * 60 + "\n")

    for key, value in provider.items():
        if key == 'api_key' and value:
            # 隐藏API密钥
            masked = value[:8] + '...' if len(value) > 8 else '***'
            print(f"{key}: {masked}")
        else:
            print(f"{key}: {value}")

    print()


def config_command():
    """配置命令入口"""
    # 移除第一个参数（'config'），让argparse处理剩余的参数
    if len(sys.argv) > 1 and sys.argv[1] == 'config':
        cli_args = sys.argv[2:]  # 跳过 'config'
    else:
        cli_args = sys.argv[1:]

    parser = argparse.ArgumentParser(
        description='家庭智能中心 - 配置管理工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 列出所有provider
  home-intelligence-center config list

  # 添加新的provider
  home-intelligence-center config add my-openai --type cloud --model gpt-4 --api-key sk-xxx --base-url https://api.openai.com/v1 --priority 1

  # 更新provider
  home-intelligence-center config update my-openai --priority 2

  # 删除provider
  home-intelligence-center config remove my-openai

  # 查看provider详情
  home-intelligence-center config show my-openai
        """
    )

    subparsers = parser.add_subparsers(dest='command', help='可用命令')

    # list命令
    list_parser = subparsers.add_parser('list', help='列出所有provider')
    list_parser.set_defaults(func=list_providers)

    # add命令
    add_parser = subparsers.add_parser('add', help='添加新的provider')
    add_parser.add_argument('name', help='Provider名称')
    add_parser.add_argument('--type', required=True, choices=['cloud', 'local'], help='Provider类型')
    add_parser.add_argument('--model', help='模型名称')
    add_parser.add_argument('--api-key', help='API密钥')
    add_parser.add_argument('--base-url', help='API基础URL')
    add_parser.add_argument('--priority', type=int, default=999, help='优先级（数字越小优先级越高）')
    add_parser.add_argument('--enabled', action='store_true', default=True, help='是否启用（默认启用）')
    add_parser.add_argument('--disabled', action='store_true', help='禁用该provider')
    add_parser.add_argument('--extra-params', help='额外配置参数（YAML格式）')
    add_parser.set_defaults(func=add_provider)

    # remove命令
    remove_parser = subparsers.add_parser('remove', help='删除provider')
    remove_parser.add_argument('name', help='Provider名称')
    remove_parser.set_defaults(func=remove_provider)

    # update命令
    update_parser = subparsers.add_parser('update', help='更新provider配置')
    update_parser.add_argument('name', help='Provider名称')
    update_parser.add_argument('--type', choices=['cloud', 'local'], help='Provider类型')
    update_parser.add_argument('--model', help='模型名称')
    update_parser.add_argument('--api-key', help='API密钥')
    update_parser.add_argument('--base-url', help='API基础URL')
    update_parser.add_argument('--priority', type=int, help='优先级')
    update_parser.add_argument('--enabled', action='store_true', help='启用该provider')
    update_parser.add_argument('--disabled', action='store_true', help='禁用该provider')
    update_parser.add_argument('--extra-params', help='额外配置参数（YAML格式）')
    update_parser.set_defaults(func=update_provider)

    # show命令
    show_parser = subparsers.add_parser('show', help='显示provider详细信息')
    show_parser.add_argument('name', help='Provider名称')
    show_parser.set_defaults(func=show_provider)

    # 解析参数（使用修改后的参数列表）
    args = parser.parse_args(cli_args)

    if args.command is None:
        parser.print_help()
        return

    # 处理enabled/disabled参数
    if hasattr(args, 'disabled') and args.disabled:
        args.enabled = False

    # 执行命令
    try:
        args.func(args)
    except KeyboardInterrupt:
        print("\n\n操作已取消")
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()


def main():
    """主入口"""
    if len(sys.argv) > 1 and sys.argv[1] == 'config':
        try:
            config_command()
        except SystemExit:
            pass  # argparse会调用sys.exit()
    else:
        # 启动服务
        from src.api.main import main as start_server
        start_server()


if __name__ == '__main__':
    main()
