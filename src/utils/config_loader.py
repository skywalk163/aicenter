"""
配置管理模块
负责加载和管理所有配置文件
"""
import yaml
import os
import sys
from pathlib import Path
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field

# 设置UTF-8编码输出（Windows兼容）
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.detach())
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.detach())


@dataclass
class EngineConfig:
    """引擎配置基类"""
    type: str  # local 或 cloud
    enabled: bool = True
    priority: int = 1  # 优先级，数字越小优先级越高


@dataclass
class LLMEngineConfig(EngineConfig):
    """LLM引擎配置"""
    model: str = ""
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    max_tokens: int = 2000
    temperature: float = 0.7


@dataclass
class ASREngineConfig(EngineConfig):
    """语音识别引擎配置"""
    model: str = ""
    api_key: Optional[str] = None
    secret_key: Optional[str] = None
    language: str = "zh-CN"


@dataclass
class TTSEngineConfig(EngineConfig):
    """语音合成引擎配置"""
    voice: str = ""
    api_key: Optional[str] = None
    secret_key: Optional[str] = None


class ConfigManager:
    """配置管理器"""

    def __init__(self, config_dir: str = None):
        if config_dir is None:
            # 默认配置目录 - 优先使用用户目录
            self.config_dir = self._get_default_config_dir()
        else:
            self.config_dir = Path(config_dir)

        self.configs: Dict[str, Any] = {}
        self._load_configs()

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
    
    def _load_configs(self):
        """加载所有配置文件"""
        print(f"配置目录: {self.config_dir}")

        if not self.config_dir.exists():
            print(f"配置目录不存在，正在创建: {self.config_dir}")
            self.config_dir.mkdir(parents=True, exist_ok=True)
            # 创建默认配置文件
            print("正在创建默认配置文件...")
            self._create_default_configs()
            print("默认配置文件创建完成！")
        else:
            print(f"配置目录已存在: {self.config_dir}")
            # 检查是否有配置文件，如果没有则创建默认配置
            config_files = list(self.config_dir.glob("*.yaml")) + list(self.config_dir.glob("*.yml"))
            if len(config_files) == 0:
                print("配置目录为空，正在创建默认配置文件...")
                self._create_default_configs()
                print("默认配置文件创建完成！")

        config_files = list(self.config_dir.glob("*.yaml")) + list(self.config_dir.glob("*.yml"))
        print(f"找到配置文件: {len(config_files)} 个")

        for config_file in config_files:
            config_name = config_file.stem
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    self.configs[config_name] = yaml.safe_load(f) or {}
                print(f"  ✓ 已加载: {config_name}")
            except Exception as e:
                print(f"  ✗ 加载失败 {config_file}: {e}")
                self.configs[config_name] = {}
    
    def _create_default_configs(self):
        """创建默认配置文件"""
        # 创建LLM配置
        llm_config = {
            'default_engine': 'openai',
            'engines': {
                'openai': {
                    'type': 'cloud',
                    'enabled': True,
                    'priority': 1,
                    'model': 'gpt-3.5-turbo',
                    'api_key': os.getenv('OPENAI_API_KEY', ''),
                    'base_url': 'https://api.openai.com/v1',
                    'max_tokens': 2000,
                    'temperature': 0.7
                },
                'anthropic': {
                    'type': 'cloud',
                    'enabled': False,
                    'priority': 2,
                    'model': 'claude-3-sonnet-20240229',
                    'api_key': os.getenv('ANTHROPIC_API_KEY', ''),
                    'base_url': 'https://api.anthropic.com/v1',
                    'max_tokens': 2000,
                    'temperature': 0.7
                },
                'ollama': {
                    'type': 'local',
                    'enabled': False,
                    'priority': 3,
                    'model': 'llama2',
                    'base_url': 'http://localhost:11434',
                    'max_tokens': 2000,
                    'temperature': 0.7
                }
            }
        }
        
        self._save_config('llm', llm_config)
        
        # 创建ASR配置
        asr_config = {
            'default_engine': 'openai',
            'engines': {
                'openai': {
                    'type': 'cloud',
                    'enabled': True,
                    'priority': 1,
                    'model': 'whisper-1',
                    'api_key': os.getenv('OPENAI_API_KEY', ''),
                    'base_url': 'https://api.openai.com/v1',
                    'language': 'zh'
                },
                'baidu': {
                    'type': 'cloud',
                    'enabled': False,
                    'priority': 2,
                    'model': '',
                    'api_key': os.getenv('BAIDU_API_KEY', ''),
                    'secret_key': os.getenv('BAIDU_SECRET_KEY', ''),
                    'language': 'zh-CN'
                },
                'aliyun': {
                    'type': 'cloud',
                    'enabled': False,
                    'priority': 3,
                    'model': '',
                    'api_key': os.getenv('ALIYUN_ACCESS_KEY', ''),
                    'secret_key': os.getenv('ALIYUN_ACCESS_SECRET', ''),
                    'language': 'zh-CN'
                }
            }
        }
        
        self._save_config('asr', asr_config)
        
        # 创建TTS配置
        tts_config = {
            'default_engine': 'openai',
            'engines': {
                'openai': {
                    'type': 'cloud',
                    'enabled': True,
                    'priority': 1,
                    'voice': 'alloy',
                    'api_key': os.getenv('OPENAI_API_KEY', ''),
                    'base_url': 'https://api.openai.com/v1'
                },
                'edge': {
                    'type': 'local',
                    'enabled': False,
                    'priority': 2,
                    'voice': 'zh-CN-XiaoxiaoNeural'
                },
                'baidu': {
                    'type': 'cloud',
                    'enabled': False,
                    'priority': 3,
                    'voice': '0',
                    'api_key': os.getenv('BAIDU_API_KEY', ''),
                    'secret_key': os.getenv('BAIDU_SECRET_KEY', '')
                }
            }
        }
        
        self._save_config('tts', tts_config)
        
        # 创建服务器配置
        server_config = {
            'host': '0.0.0.0',
            'port': 1337,
            'debug': False,
            'cors_origins': ['*'],
            'auth': {
                'enabled': False,
                'token': os.getenv('AUTH_TOKEN', 'your-secure-token-here')
            }
        }
        
        self._save_config('server', server_config)
    
    def _save_config(self, config_name: str, config_data: Dict[str, Any]):
        """保存配置到文件"""
        config_file = self.config_dir / f"{config_name}.yaml"
        with open(config_file, 'w', encoding='utf-8') as f:
            yaml.dump(config_data, f, allow_unicode=True, default_flow_style=False, sort_keys=False)
    
    def get_config(self, config_type: str) -> Dict[str, Any]:
        """获取配置"""
        return self.configs.get(config_type, {})
    
    def get_llm_config(self, engine_name: str = None) -> Optional[LLMEngineConfig]:
        """获取LLM引擎配置"""
        llm_config = self.get_config('llm')
        if engine_name is None:
            engine_name = llm_config.get('default_engine')
        
        engines = llm_config.get('engines', {})
        if engine_name not in engines:
            return None
        
        engine_data = engines[engine_name]
        return LLMEngineConfig(**engine_data)
    
    def get_asr_config(self, engine_name: str = None) -> Optional[ASREngineConfig]:
        """获取ASR引擎配置"""
        asr_config = self.get_config('asr')
        if engine_name is None:
            engine_name = asr_config.get('default_engine')
        
        engines = asr_config.get('engines', {})
        if engine_name not in engines:
            return None
        
        engine_data = engines[engine_name]
        return ASREngineConfig(**engine_data)
    
    def get_tts_config(self, engine_name: str = None) -> Optional[TTSEngineConfig]:
        """获取TTS引擎配置"""
        tts_config = self.get_config('tts')
        if engine_name is None:
            engine_name = tts_config.get('default_engine')
        
        engines = tts_config.get('engines', {})
        if engine_name not in engines:
            return None
        
        engine_data = engines[engine_name]
        return TTSEngineConfig(**engine_data)
    
    def get_server_config(self) -> Dict[str, Any]:
        """获取服务器配置"""
        return self.get_config('server')
    
    def get_available_engines(self, engine_type: str) -> list:
        """获取可用的引擎列表"""
        config = self.get_config(engine_type)
        engines = config.get('engines', {})
        return [
            name for name, engine in engines.items()
            if engine.get('enabled', True)
        ]
    
    def get_default_engine(self, engine_type: str) -> str:
        """获取默认引擎"""
        config = self.get_config(engine_type)
        return config.get('default_engine', '')
    
    def update_engine_config(self, engine_type: str, engine_name: str, updates: Dict[str, Any]):
        """更新引擎配置"""
        config = self.get_config(engine_type)
        if 'engines' not in config:
            config['engines'] = {}
        
        if engine_name not in config['engines']:
            config['engines'][engine_name] = {}
        
        config['engines'][engine_name].update(updates)
        self._save_config(engine_type, config)
        self._load_configs()
    
    def reload(self):
        """重新加载配置"""
        self._load_configs()

    def get_engines_by_model(self, model_name: str) -> Dict[str, Dict[str, Any]]:
        """
        获取支持指定模型的所有引擎配置

        Args:
            model_name: 模型名称

        Returns:
            引擎配置字典，格式为 {engine_name: engine_config}
        """
        llm_config = self.get_config('llm')
        engines = llm_config.get('engines', {})

        matched = {}
        for engine_name, engine_config in engines.items():
            if engine_config.get('model') == model_name:
                if engine_config.get('enabled', True):
                    matched[engine_name] = engine_config

        return matched

    def get_all_models(self) -> Dict[str, List[str]]:
        """
        获取所有模型及其支持的引擎列表

        Returns:
            模型字典，格式为 {model_name: [engine_names]}
        """
        llm_config = self.get_config('llm')
        engines = llm_config.get('engines', {})

        models = {}
        for engine_name, engine_config in engines.items():
            if not engine_config.get('enabled', True):
                continue

            model_name = engine_config.get('model')
            if model_name:
                if model_name not in models:
                    models[model_name] = []
                models[model_name].append(engine_name)

        return models


# 全局配置管理器实例
config_manager = ConfigManager()
