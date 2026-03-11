"""
Provider注册表
管理所有AI服务提供商
"""
from typing import Dict, Any, List, Optional
from dataclasses import dataclass


@dataclass
class ProviderInfo:
    """提供商信息"""
    name: str
    display_name: str
    type: str  # 'local' or 'cloud'
    base_url: str
    models: List[str]
    requires_auth: bool = False
    description: str = ""
    icon: str = ""


class ProviderRegistry:
    """提供商注册表"""
    
    _providers: Dict[str, ProviderInfo] = {}
    
    @classmethod
    def register(cls, provider: ProviderInfo):
        """注册提供商"""
        cls._providers[provider.name] = provider
    
    @classmethod
    def get(cls, name: str) -> Optional[ProviderInfo]:
        """获取提供商信息"""
        return cls._providers.get(name)
    
    @classmethod
    def list_all(cls) -> List[ProviderInfo]:
        """列出所有提供商"""
        return list(cls._providers.values())
    
    @classmethod
    def list_by_type(cls, provider_type: str) -> List[ProviderInfo]:
        """按类型列出提供商"""
        return [p for p in cls._providers.values() if p.type == provider_type]
    
    @classmethod
    def get_models_for_provider(cls, provider_name: str) -> List[str]:
        """获取特定提供商的模型列表"""
        provider = cls.get(provider_name)
        return provider.models if provider else []
    
    @classmethod
    def find_provider_for_model(cls, model_name: str, provider_name: Optional[str] = None) -> Optional[str]:
        """
        查找支持指定模型的提供商
        
        Args:
            model_name: 模型名称
            provider_name: 可选的提供商名称
            
        Returns:
            提供商名称
        """
        # 如果指定了provider，直接返回
        if provider_name:
            provider = cls.get(provider_name)
            if provider and model_name in provider.models:
                return provider_name
        
        # 否则查找支持该模型的提供商
        for provider_name, provider in cls._providers.items():
            if model_name in provider.models:
                return provider_name
        
        return None


# 初始化默认提供商
def initialize_providers():
    """初始化默认提供商"""
    
    # 本地Ollama提供商
    ollama_provider = ProviderInfo(
        name="ollama",
        display_name="Ollama Local",
        type="local",
        base_url="http://127.0.0.1:11434",
        models=[
            "qwen3.5:0.8b",
            "qwen2.5:7b",
            "llama3.2:3b",
            "gpt-3.5-turbo",  # OpenAI兼容映射
            "gpt-4",  # OpenAI兼容映射
        ],
        requires_auth=False,
        description="本地Ollama推理服务",
        icon="🤖"
    )
    ProviderRegistry.register(ollama_provider)
    
    # OpenAI提供商
    openai_provider = ProviderInfo(
        name="openai",
        display_name="OpenAI",
        type="cloud",
        base_url="https://api.openai.com/v1",
        models=[
            "gpt-3.5-turbo",
            "gpt-4",
            "gpt-4-turbo",
            "gpt-4o",
            "gpt-4o-mini",
        ],
        requires_auth=True,
        description="OpenAI官方API",
        icon="🌐"
    )
    ProviderRegistry.register(openai_provider)
    
    # 百度文心一言提供商
    baidu_provider = ProviderInfo(
        name="baidu",
        display_name="百度文心一言",
        type="cloud",
        base_url="https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop",
        models=[
            "ernie-bot-4",
            "ernie-bot-3.5",
            "ernie-bot-turbo",
            "ernie-speed",
            "ernie-lite",
        ],
        requires_auth=True,
        description="百度文心一言大模型",
        icon="🔍"
    )
    ProviderRegistry.register(baidu_provider)
    
    # 阿里通义千问提供商
    aliyun_provider = ProviderInfo(
        name="aliyun",
        display_name="阿里通义千问",
        type="cloud",
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        models=[
            "qwen-turbo",
            "qwen-plus",
            "qwen-max",
            "qwen-long",
        ],
        requires_auth=True,
        description="阿里云通义千问大模型",
        icon="☁️"
    )
    ProviderRegistry.register(aliyun_provider)
    
    # 智谱GLM提供商
    zhipu_provider = ProviderInfo(
        name="zhipu",
        display_name="智谱GLM",
        type="cloud",
        base_url="https://open.bigmodel.cn/api/paas/v4",
        models=[
            "glm-4",
            "glm-4-flash",
            "glm-4-air",
            "glm-3-turbo",
        ],
        requires_auth=True,
        description="智谱AI GLM大模型",
        icon="🧠"
    )
    ProviderRegistry.register(zhipu_provider)
    
    # 腾讯混元提供商
    tencent_provider = ProviderInfo(
        name="tencent",
        display_name="腾讯混元",
        type="cloud",
        base_url="https://hunyuan.cloud.tencent.com/hyllm/v1",
        models=[
            "hunyuan-lite",
            "hunyuan-standard",
            "hunyuan-pro",
            "hunyuan-turbo",
        ],
        requires_auth=True,
        description="腾讯混元大模型",
        icon="🐧"
    )
    ProviderRegistry.register(tencent_provider)
    
    # DeepSeek提供商
    deepseek_provider = ProviderInfo(
        name="deepseek",
        display_name="DeepSeek",
        type="cloud",
        base_url="https://api.deepseek.com/v1",
        models=[
            "deepseek-chat",
            "deepseek-coder",
        ],
        requires_auth=True,
        description="DeepSeek大模型",
        icon="🔮"
    )
    ProviderRegistry.register(deepseek_provider)


# 初始化提供商
initialize_providers()
