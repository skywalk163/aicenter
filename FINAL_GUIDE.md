# 家庭智能中心 - 最终使用指南

## 🎉 功能完成

家庭智能中心已完成所有功能开发和bug修复，现在可以正常使用了！

---

## 📦 安装包

最新的安装包位于 `dist/` 目录：
- `home_intelligence_center-1.0.0-py3-none-any.whl` (39 KB)
- `home_intelligence_center-1.0.0.tar.gz` (34 KB)

---

## 🚀 快速开始

### 1. 安装

```bash
# 卸载旧版本（如果已安装）
pip uninstall home-intelligence-center

# 安装新版本
pip install dist/home_intelligence_center-1.0.0-py3-none-any.whl
```

### 2. 配置Provider

```bash
# 添加OpenAI Provider
home-intelligence-center config add openai \
  --type cloud \
  --model gpt-3.5-turbo \
  --api-key your-api-key \
  --base-url https://api.openai.com/v1 \
  --priority 1

# 查看所有Provider
home-intelligence-center config list
```

### 3. 启动服务

```bash
# 启动服务
home-intelligence-center
```

服务将在 `http://0.0.0.0:1337` 启动。

---

## 🎯 配置命令

### 列出所有Provider
```bash
home-intelligence-center config list
```

### 添加Provider
```bash
home-intelligence-center config add <name> --type <cloud|local> [options]
```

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

# 禁用Provider
home-intelligence-center config update openai --disabled
```

### 删除Provider
```bash
home-intelligence-center config remove <name>
```

### 查看Provider详情
```bash
home-intelligence-center config show <name>
```

### 获取帮助
```bash
home-intelligence-center config --help
home-intelligence-center config add --help
```

---

## 🔧 配置文件位置

**Windows:**
```
C:\Users\[用户名]\AppData\Roaming\home-intelligence-center\config\llm.yaml
```

**Linux/Mac:**
```
~/.home-intelligence-center/config/llm.yaml
```

---

## 🌐 API使用

### LLM对话

**基本请求：**
```bash
curl -X POST http://localhost:1337/api/v1/llm/chat \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [{"role": "user", "content": "你好"}]
  }'
```

**智能路由（推荐）：**
```bash
curl -X POST http://localhost:1337/api/v1/llm/chat \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [{"role": "user", "content": "你好"}],
    "model": "gpt-3.5-turbo"
  }'
```

**显式指定引擎：**
```bash
curl -X POST http://localhost:1337/api/v1/llm/chat \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [{"role": "user", "content": "你好"}],
    "engine": "openai"
  }'
```

### OpenAI兼容API

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:1337/v1",
    api_key="dummy"
)

response = client.chat.completions.create(
    model="gpt-3.5-turbo",
    messages=[{"role": "user", "content": "你好"}]
)

print(response.choices[0].message.content)
```

### 语音识别

```bash
curl -X POST http://localhost:1337/api/v1/asr/transcribe \
  -F "audio=@test.wav"
```

### 语音合成

```bash
curl -X POST http://localhost:1337/api/v1/tts/synthesize \
  -H "Content-Type: application/json" \
  -d '{"text": "你好，欢迎使用家庭智能中心"}' \
  --output output.mp3
```

---

## 📚 文档

- **README.md** - 项目说明和快速开始
- **INSTALL.md** - 详细安装指南
- **CLI_GUIDE.md** - 配置命令详细使用指南
- **CLI_QUICKREF.md** - 配置命令快速参考
- **DEPLOYMENT_CHECKLIST.md** - 部署检查清单
- **CONFIG_FIX.md** - 配置文件自动创建修复说明
- **CLI_FIX.md** - CLI命令修复说明
- **CONFIG_COMMAND_UPDATE.md** - 配置命令功能更新说明

---

## ✨ 核心功能

### 1. 智能模型路由
- ✅ 基于模型名称自动选择引擎
- ✅ 优先级排序机制
- ✅ 自动降级到次优引擎
- ✅ 向后兼容性保证

### 2. 配置管理
- ✅ 命令行工具管理Provider
- ✅ 自动创建配置文件
- ✅ 支持自定义配置位置
- ✅ 详细日志输出

### 3. OpenAI兼容
- ✅ 完全兼容OpenAI API格式
- ✅ 支持现有OpenAI客户端
- ✅ 支持provider参数

### 4. pip安装
- ✅ 标准Python包
- ✅ 跨平台支持
- ✅ 命令行工具集成

---

## 🔍 故障排查

### 问题1: 配置文件未自动创建

**症状：** 启动时没有创建配置文件

**解决：**
1. 确认使用最新版本的安装包
2. 检查是否有写入权限到 `%APPDATA%` 目录
3. 查看启动日志中的错误信息

### 问题2: CLI命令不工作

**症状：** `home-intelligence-center config list` 直接启动服务器

**解决：**
1. 确认使用最新版本的安装包
2. 卸载旧版本：`pip uninstall home-intelligence-center`
3. 安装新版本：`pip install dist/home_intelligence_center-1.0.0-py3-none-any.whl`

### 问题3: API返回错误

**症状：** API请求返回错误

**解决：**
1. 检查Provider配置是否正确
2. 验证API密钥是否有效
3. 查看服务日志中的错误信息

---

## 📊 项目统计

- **总文件数**: 50+
- **代码行数**: ~4000行
- **测试用例**: 20+
- **文档文件**: 10+
- **安装包大小**: ~73KB

---

## 🎓 技术栈

- **后端框架**: FastAPI 0.104+
- **服务器**: Uvicorn 0.24+
- **HTTP客户端**: httpx 0.25+
- **配置管理**: PyYAML 6.0+
- **测试框架**: pytest 7.4+

---

## 🤝 贡献

欢迎贡献代码！请遵循以下步骤：

1. Fork项目
2. 创建特性分支
3. 提交更改
4. 推送到分支
5. 开启Pull Request

---

## 📄 许可证

MIT License

---

## 📞 联系方式

- 项目主页: https://github.com/yourusername/home-intelligence-center
- 问题反馈: https://github.com/yourusername/home-intelligence-center/issues

---

## 🙏 致谢

感谢以下开源项目：
- FastAPI
- OpenAI
- Uvicorn
- pytest

感谢CodeArts提供AI编程支持！

---

**家庭智能中心已准备就绪，可以开始使用了！** 🎉

如有任何问题，请查看相关文档或提交Issue。祝使用愉快！🎯
