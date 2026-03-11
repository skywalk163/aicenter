# CLI命令修复说明

## 问题描述

使用 `home-intelligence-center config list` 命令时，直接启动了服务器，而不是执行配置管理功能。

## 问题原因

在 `config_command()` 函数中，argparse解析参数时没有正确处理 `config` 子命令，导致参数解析失败，程序回退到启动服务器的逻辑。

## 修复方案

### 1. 修改参数传递逻辑

在 `config_command()` 函数中，明确处理 `config` 参数：

```python
def config_command():
    """配置命令入口"""
    # 移除第一个参数（'config'），让argparse处理剩余的参数
    if len(sys.argv) > 1 and sys.argv[1] == 'config':
        cli_args = sys.argv[2:]  # 跳过 'config'
    else:
        cli_args = sys.argv[1:]

    # 使用修改后的参数列表进行解析
    args = parser.parse_args(cli_args)
    # ...
```

### 2. 简化enabled/disabled参数处理

移除了复杂的参数解析重写逻辑，改为在执行前统一处理：

```python
# 处理enabled/disabled参数
if hasattr(args, 'disabled') and args.disabled:
    args.enabled = False
```

### 3. 添加SystemExit处理

在 `main()` 函数中捕获 `SystemExit` 异常，避免argparse的退出行为影响程序：

```python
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
```

## 修复内容

### 修改的文件

1. **src/cli.py**
   - 修改 `config_command()` 函数的参数处理逻辑
   - 简化enabled/disabled参数处理
   - 修改 `main()` 函数添加SystemExit处理

### 重新构建的安装包

```
dist/home_intelligence_center-1.0.0-py3-none-any.whl
dist/home_intelligence_center-1.0.0.tar.gz
```

## 测试验证

### 测试命令

```bash
# 测试list命令
home-intelligence-center config list

# 测试help命令
home-intelligence-center config --help

# 测试add命令
home-intelligence-center config add test --type cloud --model test-model

# 测试show命令
home-intelligence-center config show test

# 测试update命令
home-intelligence-center config update test --priority 1

# 测试remove命令
home-intelligence-center config remove test
```

### 预期输出

#### list命令
```
============================================================
已配置的Provider列表
============================================================

1. openai
   状态: ✅ 启用
   优先级: 1
   类型: cloud
   模型: gpt-3.5-turbo
```

#### help命令
```
usage: home-intelligence-center config [-h] {list,add,update,remove,show} ...

家庭智能中心 - 配置管理工具

options:
  -h, --help  show this help message and exit

subcommands:
  {list,add,update,remove,show}
                        可用命令
```

## 升级步骤

```bash
# 1. 卸载旧版本
pip uninstall home-intelligence-center

# 2. 安装修复版本
pip install dist/home_intelligence_center-1.0.0-py3-none-any.whl

# 3. 验证修复
home-intelligence-center config list
```

## 修复验证

修复后，以下命令应该正常工作：

```bash
# ✅ 列出所有provider
home-intelligence-center config list

# ✅ 查看帮助
home-intelligence-center config --help
home-intelligence-center config add --help

# ✅ 添加provider
home-intelligence-center config add my-provider --type cloud --model gpt-4

# ✅ 更新provider
home-intelligence-center config update my-provider --priority 1

# ✅ 删除provider
home-intelligence-center config remove my-provider

# ✅ 查看详情
home-intelligence-center config show openai

# ✅ 启动服务（不带config参数）
home-intelligence-center
```

---

**修复完成！现在 `home-intelligence-center config` 命令应该可以正常工作了。** 🎉

请卸载旧版本并安装新版本以应用此修复。
