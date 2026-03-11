# 配置命令快速参考

## 基本语法

```bash
home-intelligence-center config <command> [options]
```

## 命令列表

### 列出所有Provider
```bash
home-intelligence-center config list
```

### 添加Provider
```bash
home-intelligence-center config add <name> --type <cloud|local> [options]
```

**常用选项：**
- `--model <模型名>` - 模型名称
- `--api-key <密钥>` - API密钥
- `--base-url <URL>` - API基础URL
- `--priority <数字>` - 优先级（越小越高）
- `--enabled` - 启用（默认）
- `--disabled` - 禁用

**示例：**
```bash
# OpenAI
home-intelligence-center config add openai \
  --type cloud \
  --model gpt-3.5-turbo \
  --api-key sk-xxx \
  --base-url https://api.openai.com/v1 \
  --priority 1

# Ollama
home-intelligence-center config add ollama \
  --type local \
  --model gpt-3.5-turbo \
  --base-url http://localhost:11434 \
  --priority 2
```

### 更新Provider
```bash
home-intelligence-center config update <name> [options]
```

**示例：**
```bash
# 更新优先级
home-intelligence-center config update openai --priority 1

# 更新API密钥
home-intelligence-center config update openai --api-key new-key

# 禁用/启用
home-intelligence-center config update openai --disabled
home-intelligence-center config update openai --enabled
```

### 删除Provider
```bash
home-intelligence-center config remove <name>
```

### 查看Provider详情
```bash
home-intelligence-center config show <name>
```

## 获取帮助

```bash
home-intelligence-center config --help
home-intelligence-center config add --help
```

## 配置文件位置

**Windows:** `%APPDATA%\home-intelligence-center\config\llm.yaml`

**Linux/Mac:** `~/.home-intelligence-center/config/llm.yaml`
