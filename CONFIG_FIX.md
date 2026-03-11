# 配置文件自动创建问题修复说明

## 问题描述

pip安装后，首次启动时没有自动创建配置文件到用户目录（`%APPDATA%\home-intelligence-center\config\`）。

## 问题原因

原ConfigManager使用相对路径（项目目录下的config），导致pip安装后无法正确创建用户目录配置。

## 修复方案

### 1. 修改配置目录查找逻辑

修改了 `src/utils/config_loader.py` 中的 `ConfigManager` 类，新增 `_get_default_config_dir()` 方法：

**优先级顺序：**
1. 环境变量 `HOME_INTELLIGENCE_CENTER_CONFIG_DIR`
2. 用户目录：
   - Windows: `%APPDATA%\home-intelligence-center\config\`
   - Linux/Mac: `~/.home-intelligence-center/config/`
3. 项目目录（开发模式回退）

### 2. 添加详细日志输出

在 `_load_configs()` 方法中添加了详细的日志输出，方便用户查看配置加载过程：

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

## 使用方法

### 1. 卸载旧版本

```bash
pip uninstall home-intelligence-center
```

### 2. 安装新版本

```bash
pip install dist/home_intelligence_center-1.0.0-py3-none-any.whl
```

### 3. 启动服务

```bash
home-intelligence-center
```

### 4. 验证配置文件

启动后，检查配置文件是否已创建：

**Windows PowerShell:**
```powershell
Test-Path "$env:APPDATA\home-intelligence-center\config\llm.yaml"
Get-ChildItem "$env:APPDATA\home-intelligence-center\config\"
```

**Windows CMD:**
```cmd
dir %APPDATA%\home-intelligence-center\config\
```

### 5. 编辑配置文件

根据需要编辑配置文件：

**Windows PowerShell:**
```powershell
notepad "$env:APPDATA\home-intelligence-center\config\llm.yaml"
```

**Windows CMD:**
```cmd
notepad %APPDATA%\home-intelligence-center\config\llm.yaml
```

## 配置文件位置

### Windows
```
C:\Users\[用户名]\AppData\Roaming\home-intelligence-center\config\
```

### Linux/Mac
```
~/.home-intelligence-center/config/
```

### 自定义位置

通过环境变量指定：
```bash
# Windows PowerShell
$env:HOME_INTELLIGENCE_CENTER_CONFIG_DIR="D:\myconfigs"

# Windows CMD
set HOME_INTELLIGENCE_CENTER_CONFIG_DIR=D:\myconfigs

# Linux/Mac
export HOME_INTELLIGENCE_CENTER_CONFIG_DIR=/path/to/configs
```

## 验证步骤

### 1. 查看启动日志

启动服务时，会显示配置目录和文件加载信息：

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

### 2. 检查文件是否存在

```powershell
# 检查配置目录
Test-Path "$env:APPDATA\home-intelligence-center\config\"

# 检查配置文件
Test-Path "$env:APPDATA\home-intelligence-center\config\llm.yaml"
Test-Path "$env:APPDATA\home-intelligence-center\config\asr.yaml"
Test-Path "$env:APPDATA\home-intelligence-center\config\tts.yaml"
Test-Path "$env:APPDATA\home-intelligence-center\config\server.yaml"
```

### 3. 测试API

```bash
curl http://localhost:1337/api/v1/config
```

应该返回配置信息。

## 默认配置文件内容

### llm.yaml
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
    max_tokens: 2000
    temperature: 0.7
  # ... 其他引擎配置
```

### asr.yaml
```yaml
default_engine: openai
engines:
  openai:
    type: cloud
    enabled: true
    priority: 1
    model: whisper-1
    # ... 其他配置
```

### tts.yaml
```yaml
default_engine: openai
engines:
  openai:
    type: cloud
    enabled: true
    priority: 1
    voice: alloy
    # ... 其他配置
```

### server.yaml
```yaml
host: 0.0.0.0
port: 1337
debug: false
cors_origins:
  - '*'
auth:
  enabled: false
  token: your-secure-token-here
```

## 常见问题

### Q: 配置文件没有自动创建？
A: 请检查：
1. 是否使用了新版本的安装包
2. 是否有写入权限到 `%APPDATA%` 目录
3. 查看启动日志中的错误信息

### Q: 如何使用项目目录的配置？
A: 如果项目目录存在config目录，会优先使用项目目录配置（开发模式）。

### Q: 配置文件修改后如何生效？
A: 需要重启服务：
```bash
# 停止服务（Ctrl+C）
# 重新启动
home-intelligence-center
```

### Q: 如何备份配置？
A:
```powershell
# 备份整个配置目录
Copy-Item -Recurse "$env:APPDATA\home-intelligence-center" "$env:APPDATA\home-intelligence-center.backup"
```

## 技术细节

### 配置目录查找逻辑

```python
def _get_default_config_dir(self) -> Path:
    """获取默认配置目录"""
    # 1. 检查环境变量
    env_config_dir = os.environ.get('HOME_INTELLIGENCE_CENTER_CONFIG_DIR')
    if env_config_dir:
        return Path(env_config_dir)

    # 2. 使用用户目录
    if os.name == 'nt':  # Windows
        config_dir = Path(os.environ.get('APPDATA', Path.home())) / 'home-intelligence-center' / 'config'
    else:  # Linux/Mac
        config_dir = Path.home() / '.home-intelligence-center' / 'config'

    # 3. 如果用户目录不存在，检查项目目录（开发模式）
    if not config_dir.exists():
        project_config_dir = Path(__file__).parent.parent.parent / "config"
        if project_config_dir.exists():
            print(f"使用项目配置目录: {project_config_dir}")
            return project_config_dir

    return config_dir
```

### 配置文件创建逻辑

```python
def _load_configs(self):
    """加载所有配置文件"""
    print(f"配置目录: {self.config_dir}")

    if not self.config_dir.exists():
        print(f"配置目录不存在，正在创建: {self.config_dir}")
        self.config_dir.mkdir(parents=True, exist_ok=True)
        print("正在创建默认配置文件...")
        self._create_default_configs()
        print("默认配置文件创建完成！")
    # ... 加载配置文件
```

## 更新日志

### v1.0.0 (2026-03-11)
- ✅ 修复配置文件自动创建问题
- ✅ 支持用户目录配置
- ✅ 添加环境变量配置支持
- ✅ 添加详细日志输出
- ✅ 支持开发模式回退

---

**修复完成！现在pip安装后会自动在用户目录创建配置文件。** 🎉
