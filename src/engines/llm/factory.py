"""
LLM引擎工厂
"""
from typing import Dict, Any, Optional
from .base import LLMEngineBase
from .openai import OpenAIEngine
from .ollama import OllamaEngine


class LLMEngineFactory:
    """LLM引擎工厂类"""
    
    _engines = {
        'openai': OpenAIEngine,
        'anthropic': OpenAIEngine,  # Anthropic也使用OpenAI兼容格式
        'ollama': OllamaEngine,
    }
    
    @classmethod
    def create_engine(cls, engine_name: str, config: Dict[str, Any]) -> Optional[LLMEngineBase]:
        """
        创建LLM引擎实例
        
        Args:
            engine_name: 引擎名称
            config: 引擎配置
            
        Returns:
            引擎实例或None
        """
        engine_class = cls._engines.get(engine_name)
        if engine_class is None:
            # 对于未知引擎，尝试使用OpenAI兼容格式
            engine_class = OpenAIEngine
        
        try:
            return engine_class(config)
        except Exception as e:
            print(f"创建引擎 {engine_name} 失败: {e}")
            return None
    
    @classmethod
    def register_engine(cls, engine_name: str, engine_class: type):
        """
        注册新的引擎类型
        
        Args:
            engine_name: 引擎名称
            engine_class: 引擎类
        """
        cls._engines[engine_name] = engine_class
    
    @classmethod
    def get_available_engines(cls) -> list:
        """获取所有可用的引擎类型"""
        return list(cls._engines.keys())
