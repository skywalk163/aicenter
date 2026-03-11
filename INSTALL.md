# 家庭智能中心 - pip安装指南

## 安装包信息

已生成的pip安装包：
- **Wheel包**: `home_intelligence_center-1.0.0-py3-none-any.whl` (36KB)
- **源码包**: `home_intelligence_center-1.0.0.tar.gz` (31KB)

## 安装方法

### 方法1: 从本地安装

```bash
# 进入项目目录
cd home-intelligence-center

# 安装wheel包（推荐）
pip install dist/home_intelligence_center-1.0.0-py3-none-any.whl

# 或安装源码包
pip install dist/home_intelligence_center-1.0.0.tar.gz
```

### 方法2: 开发模式安装

```bash
# 进入项目目录
cd home-intelligence-center

# 开发模式安装（可编辑代码）
pip install -e .
```

### 方法3: 从PyPI安装（如果已上传）

```bash
# 直接从PyPI安装
pip install home-intelligence-center

# 或指定版本
pip install home-intelligence-center==1.0.0
```

## 安装后配置

### 1. 配置API密钥

创建环境变量文件或设置系统环境变量：

**Linux/Mac:**
```bash
export OPENAI_API_KEY="your_openai_api_key"
export BAIDU_API_KEY="your_baidu_api_key"
export BAIDU_SECRET_KEY="your_baidu_secret_key"
```

**Windows (PowerShell):**
```powershell
$env:OPENAI_API_KEY="your_openai_api_key"
$env:BAIDU_API_KEY="your_baidu_api_key"
$env:BAIDU_SECRET_KEY="your_baidu_secret_key"
```

**Windows (CMD):**
```cmd
set OPENAI_API_KEY=your_openai_api_key
set BAIDU_API_KEY=your_baidu_api_key
set BAIDU_SECRET_KEY=your_baidu_secret_key
```

### 2. 配置文件位置

安装后，配置文件会自动创建在以下位置：
- **Linux/Mac**: `~/.home-intelligence-center/config/`
- **Windows**: `%APPDATA%\home-intelligence-center\config\`

首次启动时会自动创建默认配置文件。启动时会显示配置目录和文件加载信息：

```
配置目录: C:\Users\Admin\AppData\Roaming\home-intelligence-center\config
配置目录不存在，正在创建: C:\Users\Admin\AppData\Roaming\home-intelligence-center\config
正在创建默认配置文件...
默认配置文件创建完成！
找到配置文件: 4 个
  ✓ 已加载: llm
  ✓ 已加载: asr
  ✓ 已加载: tts
  ✓ 已加载: server
```

**验证配置文件：**

Windows PowerShell:
```powershell
Test-Path "$env:APPDATA\home-intelligence-center\config\llm.yaml"
Get-ChildItem "$env:APPDATA\home-intelligence-center\config\"
```

Linux/Mac:
```bash
ls -la ~/.home-intelligence-center/config/
```

### 3. 自定义配置位置（可选）

如果需要使用自定义配置目录，设置环境变量：

**Windows PowerShell:**
```powershell
$env:HOME_INTELLIGENCE_CENTER_CONFIG_DIR="D:\myconfigs"
```

**Windows CMD:**
```cmd
set HOME_INTELLIGENCE_CENTER_CONFIG_DIR=D:\myconfigs
```

**Linux/Mac:**
```bash
export HOME_INTELLIGENCE_CENTER_CONFIG_DIR=/path/to/configs
```

### 4. 修改配置文件

编辑配置文件以启用所需的引擎：

**LLM配置 (llm.yaml):**
```yaml
default_engine: openai
engines:
  openai:
    type: cloud
    enabled: true
    priority: 1
    model: gpt-3.5-turbo
    api_key: ${OPENAI_API_KEY}
    base_url: https://api.openai.com/v1
  ollama:
    type: local
    enabled: false  # 设置为true启用
    priority: 2
    model: gpt-3.5-turbo
    base_url: http://localhost:11434
```

## 启动服务

### 方法1: 使用命令行工具

```bash
# 直接启动
home-intelligence-center

# 或使用python模块
python -m src.api.main
```

### 方法2: 使用uvicorn

```bash
# 指定端口启动
uvicorn src.api.main:app --host 0.0.0.0 --port 1337

# 开发模式（支持热重载）
uvicorn src.api.main:app --host 0.0.0.0 --port 1337 --reload
```

### 方法3: 作为系统服务运行

**Linux (systemd):**
```bash
# 创建服务文件
sudo nano /etc/systemd/system/home-intelligence-center.service

# 添加以下内容
[Unit]
Description=Home Intelligence Center
After=network.target

[Service]
Type=simple
User=yourusername
WorkingDirectory=/path/to/home-intelligence-center
ExecStart=/usr/bin/python -m src.api.main
Restart=always

[Install]
WantedBy=multi-user.target

# 启动服务
sudo systemctl start home-intelligence-center
sudo systemctl enable home-intelligence-center
```

**Windows (作为服务):**
使用NSSM或pywin32将应用注册为Windows服务。

## 验证安装

### 1. 检查服务状态

```bash
# 健康检查
curl http://localhost:1337/health

# 查看API信息
curl http://localhost:1337/
```

### 2. 测试LLM对话

```bash
# 基本测试
curl -X POST http://localhost:1337/api/v1/llm/chat \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [{"role": "user", "content": "你好"}]
  }'

# 智能路由测试
curl -X POST http://localhost:1337/api/v1/llm/chat \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [{"role": "user", "content": "你好"}],
    "model": "gpt-3.5-turbo"
  }'
```

### 3. 查看API文档

启动服务后，访问以下地址：
- Swagger UI: http://localhost:1337/docs
- ReDoc: http://localhost:1337/redoc

## 卸载

```bash
# 卸载包
pip uninstall home-intelligence-center

# 删除配置文件（可选）
rm -rf ~/.home-intelligence-center  # Linux/Mac
rmdir %APPDATA%\home-intelligence-center  # Windows
```

## 开发模式安装

如果你需要修改代码并进行开发：

```bash
# 克隆或下载项目
git clone https://github.com/yourusername/home-intelligence-center.git
cd home-intelligence-center

# 开发模式安装
pip install -e ".[dev]"

# 运行测试
pytest tests/

# 代码格式化
black src/ tests/

# 代码检查
flake8 src/ tests/
```

## 常见问题

### Q: 安装后找不到配置文件？
A: 首次启动服务时会自动创建默认配置文件。你也可以手动创建配置目录和文件。

### Q: 如何更改配置文件位置？
A: 设置环境变量 `HOME_INTELLIGENCE_CENTER_CONFIG_DIR` 指定配置文件目录。

### Q: 启动时提示端口被占用？
A: 修改配置文件中的port设置，或使用命令行参数指定端口：
```bash
python -m src.api.main --port 8080
```

### Q: 如何查看日志？
A: 日志默认输出到控制台。如需保存到文件，可以重定向输出：
```bash
python -m src.api.main > app.log 2>&1
```

## 依赖项

核心依赖：
- fastapi>=0.104.0
- uvicorn[standard]>=0.24.0
- httpx>=0.25.0
- pyyaml>=6.0
- python-multipart>=0.0.6

开发依赖（可选）：
- pytest>=7.4.0
- pytest-asyncio>=0.21.0
- black>=23.0.0
- flake8>=6.0.0
- mypy>=1.0.0

## 支持的Python版本

- Python 3.8+
- Python 3.9+
- Python 3.10+
- Python 3.11+

## 获取帮助

如有问题，请：
1. 查看GitHub Issues: https://github.com/yourusername/home-intelligence-center/issues
2. 查看API文档: http://localhost:1337/docs
3. 查看部署检查清单: DEPLOYMENT_CHECKLIST.md

---

**安装完成！享受使用家庭智能中心吧！** 🎉
