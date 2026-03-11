# 配置命令功能更新说明

## 版本信息
- **版本**: v1.0.0
- **更新日期**: 2026-03-11
- **更新类型**: 新功能

---

## 🎯 更新内容

### 新增功能：配置命令行工具

添加了 `home-intelligence-center config` 命令，用于管理AI服务提供商（Provider）配置。

---

## 📦 新增文件

1. **src/cli.py** - 命令行工具主模块
   - 配置命令实现
   - Provider管理功能
   - 配置文件读写

2. **CLI_GUIDE.md** - 配置命令详细使用指南
   - 完整命令说明
   - 使用示例
   - 常见问题解答

3. **CLI_QUICKREF.md** - 配置命令快速参考
   - 常用命令速查
   - 简洁示例

---

## 🔧 修改文件

1. **setup.py**
   - 更新入口点：`src.cli:main`

2. **pyproject.toml**
   - 更新脚本入口：`src.cli:main`

3. **README.md**
   - 添加配置命令说明
   - 更新快速开始指南

---

## 🚀 新的安装包

```
dist/home_intelligence_center-1.0.0-py3-none-any.whl (36.8 KB)
dist/home_intelligence_center-1.0.0.tar.gz (31.9 KB)
```

---

## 💡 使用方法

### 1. 安装新版本

```bash
# 卸载旧版本
pip uninstall home-intelligence-center

# 安装新版本
pip install dist/home_intelligence_center-1.0.0-py3-none-any.whl
```

### 2. 使用配置命令

#### 查看所有Provider
```bash
home-intelligence-center config list
```

#### 添加Provider
```bash
home-intelligence-center config add openai \
  --type cloud \
  --model gpt-3.5-turbo \
  --api-key sk-xxx \
  --base-url https://api.openai.com/v1 \
  --priority 1
```

#### 更新Provider
```bash
home-intelligence-center config update openai --priority 1
```

#### 删除Provider
```bash
home-intelligence-center config remove old-provider
```

#### 查看Provider详情
```bash
home-intelligence-center config show openai
```

### 3. 启动服务

```bash
home-intelligence-center
```

---

## 📋 命令详情

### config list
列出所有已配置的Provider及其详细信息。

### config add
添加新的Provider配置。

**必需参数：**
- `name` - Provider名称
- `--type` - Provider类型（cloud 或 local）

**可选参数：**
- `--model` - 模型名称
- `--api-key` - API密钥
- `--base-url` - API基础URL
- `--priority` - 优先级（默认999）
- `--enabled` - 启用
- `--disabled` - 禁用
- `--extra-params` - 额外配置（YAML格式）

### config update
更新已存在Provider的配置。

支持与 `add` 命令相同的可选参数。

### config remove
删除指定的Provider。

### config show
显示Provider的详细配置信息。

---

## ✨ 功能特性

1. **简单易用**: 直观的命令行界面
2. **参数验证**: 自动验证参数有效性
3. **错误提示**: 清晰的错误信息
4. **配置持久化**: 自动保存到配置文件
5. **跨平台**: 支持Windows、Linux、Mac

---

## 📖 文档

- **CLI_GUIDE.md** - 详细使用指南
- **CLI_QUICKREF.md** - 快速参考
- **README.md** - 项目说明（已更新）

---

## 🔍 配置文件

配置文件保存在：
- **Windows**: `%APPDATA%\home-intelligence-center\config\llm.yaml`
- **Linux/Mac**: `~/.home-intelligence-center/config/llm.yaml`

配置文件采用YAML格式，支持手动编辑和命令行管理两种方式。

---

## 🎨 使用示例

### 场景1：首次配置

```bash
# 添加OpenAI
home-intelligence-center config add openai \
  --type cloud \
  --model gpt-3.5-turbo \
  --api-key sk-xxx \
  --base-url https://api.openai.com/v1 \
  --priority 1

# 添加Ollama作为备用
home-intelligence-center config add ollama \
  --type local \
  --model gpt-3.5-turbo \
  --base-url http://localhost:11434 \
  --priority 2

# 查看配置
home-intelligence-center config list
```

### 场景2：修改配置

```bash
# 调整优先级
home-intelligence-center config update openai --priority 1
home-intelligence-center config update ollama --priority 2

# 禁用某个Provider
home-intelligence-center config update old-provider --disabled
```

### 场景3：删除配置

```bash
# 删除不需要的Provider
home-intelligence-center config remove unused-provider
```

---

## ⚙️ 技术实现

### 命令行解析
使用Python的`argparse`模块实现参数解析和子命令管理。

### 配置管理
- 使用PyYAML读写配置文件
- 支持配置文件的自动创建和验证
- 配置修改即时生效

### 入口点
通过setuptools的`entry_points`配置命令行工具入口。

---

## 🐛 已知限制

1. API密钥以明文存储在配置文件中
2. 不支持配置文件的批量导入/导出（可通过文件复制实现）
3. 不支持配置文件的版本管理

---

## 🚧 未来计划

1. 添加配置文件的加密支持
2. 支持配置文件的批量操作
3. 添加配置验证和测试功能
4. 支持配置文件的导入/导出
5. 添加配置模板功能

---

## 📞 支持

如有问题或建议，请：
- 查看详细文档：CLI_GUIDE.md
- 提交Issue：https://github.com/yourusername/home-intelligence-center/issues

---

**配置命令功能已添加！现在可以轻松管理Provider配置了！** 🎉

## 🎯 升级步骤

```bash
# 1. 备份现有配置（可选）
Copy-Item "$env:APPDATA\home-intelligence-center\config\llm.yaml" "llm.yaml.backup"

# 2. 卸载旧版本
pip uninstall home-intelligence-center

# 3. 安装新版本
pip install dist/home_intelligence_center-1.0.0-py3-none-any.whl

# 4. 验证安装
home-intelligence-center config --help

# 5. 测试配置命令
home-intelligence-center config list
```
