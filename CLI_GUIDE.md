# 家庭智能中心 - 配置命令使用指南

## 概述

`home-intelligence-center config` 命令用于管理AI服务提供商（Provider）的配置。

## 命令格式

```bash
home-intelligence-center config <子命令> [参数]
```

## 可用子命令

### 1. list - 列出所有Provider

列出所有已配置的Provider及其详细信息。

**语法：**
```bash
home-intelligence-center config list
```

**示例：**
```bash
home-intelligence-center config list
```

**输出：**
```
============================================================
已配置的Provider列表
============================================================

1. openai
   状态: ✅ 启用
   优先级: 1
   类型: cloud
   模型: gpt-3.5-turbo

2. ollama
   状态: ✅ 启用
   优先级: 2
   类型: local
   模型: gpt-3.5-turbo
```

---

### 2. add - 添加新的Provider

添加一个新的AI服务提供商配置。

**语法：**
```bash
home-intelligence-center config add <名称> --type <类型> [选项]
```

**必需参数：**
- `name`: Provider名称（唯一标识）
- `--type`: Provider类型（cloud 或 local）

**可选参数：**
- `--model`: 模型名称
- `--api-key`: API密钥
- `--base-url`: API基础URL
- `--priority`: 优先级（数字越小优先级越高，默认999）
- `--enabled`: 启用该provider（默认启用）
- `--disabled`: 禁用该provider
- `--extra-params`: 额外配置参数（YAML格式）

**示例：**

#### 添加OpenAI Provider
```bash
home-intelligence-center config add openai \
  --type cloud \
  --model gpt-3.5-turbo \
  --api-key sk-xxx \
  --base-url https://api.openai.com/v1 \
  --priority 1
```

#### 添加Ollama Provider
```bash
home-intelligence-center config add ollama \
  --type local \
  --model gpt-3.5-turbo \
  --base-url http://localhost:11434 \
  --priority 2
```

#### 添加自定义Provider（带额外参数）
```bash
home-intelligence-center config add custom-llm \
  --type cloud \
  --model custom-model \
  --api-key custom-key \
  --base-url https://api.custom.com/v1 \
  --priority 3 \
  --extra-params "max_tokens: 4000, temperature: 0.8"
```

#### 添加禁用的Provider
```bash
home-intelligence-center config add future-provider \
  --type cloud \
  --model new-model \
  --disabled
```

---

### 3. remove - 删除Provider

删除已存在的Provider配置。

**语法：**
```bash
home-intelligence-center config remove <名称>
```

**示例：**
```bash
home-intelligence-center config remove old-provider
```

**输出：**
```
✅ 成功删除Provider: old-provider

已删除的配置:
  名称: old-provider
  类型: cloud
```

---

### 4. update - 更新Provider配置

更新已存在Provider的配置。

**语法：**
```bash
home-intelligence-center config update <名称> [选项]
```

**可选参数：**
- `--type`: Provider类型（cloud 或 local）
- `--model`: 模型名称
- `--api-key`: API密钥
- `--base-url`: API基础URL
- `--priority`: 优先级
- `--enabled`: 启用该provider
- `--disabled`: 禁用该provider
- `--extra-params`: 额外配置参数（YAML格式）

**示例：**

#### 更新优先级
```bash
home-intelligence-center config update openai --priority 1
```

#### 更新API密钥
```bash
home-intelligence-center config update openai --api-key new-sk-xxx
```

#### 更新模型
```bash
home-intelligence-center config update openai --model gpt-4
```

#### 禁用Provider
```bash
home-intelligence-center config update openai --disabled
```

#### 启用Provider
```bash
home-intelligence-center config update openai --enabled
```

#### 更新多个配置
```bash
home-intelligence-center config update openai \
  --model gpt-4 \
  --priority 1 \
  --base-url https://api.openai.com/v1
```

---

### 5. show - 显示Provider详细信息

显示指定Provider的完整配置信息。

**语法：**
```bash
home-intelligence-center config show <名称>
```

**示例：**
```bash
home-intelligence-center config show openai
```

**输出：**
```
============================================================
Provider详情: openai
============================================================

type: cloud
enabled: true
priority: 1
model: gpt-3.5-turbo
api_key: sk-xxxxxx...
base_url: https://api.openai.com/v1
max_tokens: 2000
temperature: 0.7
```

---

## 完整使用流程示例

### 场景1：首次配置

```bash
# 1. 查看当前配置（应为空）
home-intelligence-center config list

# 2. 添加OpenAI Provider
home-intelligence-center config add openai \
  --type cloud \
  --model gpt-3.5-turbo \
  --api-key sk-your-api-key \
  --base-url https://api.openai.com/v1 \
  --priority 1

# 3. 添加Ollama Provider作为备用
home-intelligence-center config add ollama \
  --type local \
  --model gpt-3.5-turbo \
  --base-url http://localhost:11434 \
  --priority 2

# 4. 验证配置
home-intelligence-center config list

# 5. 启动服务
home-intelligence-center
```

### 场景2：修改配置

```bash
# 1. 查看当前配置
home-intelligence-center config list

# 2. 更新OpenAI的优先级为1
home-intelligence-center config update openai --priority 1

# 3. 更新Ollama的优先级为2
home-intelligence-center config update ollama --priority 2

# 4. 添加新的Claude Provider
home-intelligence-center config add claude \
  --type cloud \
  --model claude-3-sonnet-20240229 \
  --api-key sk-ant-xxx \
  --base-url https://api.anthropic.com/v1 \
  --priority 3

# 5. 验证配置
home-intelligence-center config list
```

### 场景3：删除不需要的Provider

```bash
# 1. 查看当前配置
home-intelligence-center config list

# 2. 删除不需要的Provider
home-intelligence-center config remove old-provider

# 3. 验证删除
home-intelligence-center config list
```

---

## 配置文件位置

配置文件会保存在以下位置：

**Windows:**
```
C:\Users\[用户名]\AppData\Roaming\home-intelligence-center\config\llm.yaml
```

**Linux/Mac:**
```
~/.home-intelligence-center/config/llm.yaml
```

---

## 配置优先级

1. **数字越小，优先级越高**
2. 当省略provider参数时，系统会自动选择优先级最高的可用引擎
3. 如果优先级高的引擎失败，会自动降级到次优引擎

**示例配置：**
```yaml
engines:
  openai:
    priority: 1  # 最高优先级
    enabled: true
  ollama:
    priority: 2  # 次优先级
    enabled: true
  claude:
    priority: 3  # 第三优先级
    enabled: true
```

---

## 常见问题

### Q: 如何查看所有可用命令？
```bash
home-intelligence-center config --help
```

### Q: 如何查看特定子命令的帮助？
```bash
home-intelligence-center config add --help
home-intelligence-center config update --help
```

### Q: 配置修改后如何生效？
配置修改后立即生效，无需重启服务。

### Q: API密钥会以明文存储吗？
是的，API密钥会以明文存储在配置文件中。请确保配置文件的访问权限设置正确。

### Q: 如何备份配置？
```bash
# Windows
Copy-Item "$env:APPDATA\home-intelligence-center\config\llm.yaml" "llm.yaml.backup"

# Linux/Mac
cp ~/.home-intelligence-center/config/llm.yaml llm.yaml.backup
```

### Q: 支持哪些Provider类型？
- `cloud`: 云端API服务（如OpenAI、Anthropic、百度等）
- `local`: 本地服务（如Ollama）

### Q: 如何禁用某个Provider而不删除？
```bash
home-intelligence-center config update provider-name --disabled
```

### Q: 额外参数如何使用？
使用YAML格式传入额外参数：
```bash
home-intelligence-center config add my-provider \
  --type cloud \
  --model my-model \
  --extra-params "max_tokens: 4000, temperature: 0.8, top_p: 0.9"
```

---

## 高级用法

### 批量添加Provider

创建一个批处理脚本：

**Windows (batch):**
```batch
@echo off
home-intelligence-center config add openai --type cloud --model gpt-3.5-turbo --api-key sk-xxx --base-url https://api.openai.com/v1 --priority 1
home-intelligence-center config add ollama --type local --model gpt-3.5-turbo --base-url http://localhost:11434 --priority 2
home-intelligence-center config add claude --type cloud --model claude-3-sonnet-20240229 --api-key sk-ant-xxx --base-url https://api.anthropic.com/v1 --priority 3
echo 所有Provider已添加完成
```

**Linux/Mac (shell):**
```bash
#!/bin/bash
home-intelligence-center config add openai --type cloud --model gpt-3.5-turbo --api-key sk-xxx --base-url https://api.openai.com/v1 --priority 1
home-intelligence-center config add ollama --type local --model gpt-3.5-turbo --base-url http://localhost:11434 --priority 2
home-intelligence-center config add claude --type cloud --model claude-3-sonnet-20240229 --api-key sk-ant-xxx --base-url https://api.anthropic.com/v1 --priority 3
echo "所有Provider已添加完成"
```

### 导出配置

```bash
# Windows
type "$env:APPDATA\home-intelligence-center\config\llm.yaml" > llm_export.yaml

# Linux/Mac
cat ~/.home-intelligence-center/config/llm.yaml > llm_export.yaml
```

### 导入配置

```bash
# Windows
Copy-Item llm_export.yaml "$env:APPDATA\home-intelligence-center\config\llm.yaml"

# Linux/Mac
cp llm_export.yaml ~/.home-intelligence-center/config/llm.yaml
```

---

## 注意事项

1. **Provider名称唯一性**: Provider名称必须唯一，不能重复
2. **优先级范围**: 建议使用1-999之间的数字
3. **API密钥安全**: 妥善保管API密钥，不要泄露
4. **配置备份**: 定期备份配置文件
5. **启用状态**: 只有enabled为true的Provider才会被使用

---

**配置命令让Provider管理变得简单快捷！** 🎉
