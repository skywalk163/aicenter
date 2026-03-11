"""
LLM引擎基类
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import httpx


class LLMEngineBase(ABC):
    """LLM引擎基类"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.type = config.get('type', 'cloud')
        self.model = config.get('model', '')
        self.max_tokens = config.get('max_tokens', 2000)
        self.temperature = config.get('temperature', 0.7)
        
        # 云端配置
        self.api_key = config.get('api_key')
        self.base_url = config.get('base_url', '')
    
    @abstractmethod
    async def chat(self, messages: list, **kwargs) -> Dict[str, Any]:
        """
        发送聊天请求
        
        Args:
            messages: 消息列表，格式为 [{"role": "user", "content": "..."}]
            **kwargs: 其他参数
            
        Returns:
            包含响应内容的字典
        """
        pass
    
    @abstractmethod
    async def chat_stream(self, messages: list, **kwargs):
        """
        发送流式聊天请求
        
        Args:
            messages: 消息列表
            **kwargs: 其他参数
            
        Yields:
            流式响应内容
        """
        pass
    
    def _make_request_headers(self) -> Dict[str, str]:
        """生成请求头"""
        headers = {
            'Content-Type': 'application/json'
        }
        
        if self.api_key:
            headers['Authorization'] = f'Bearer {self.api_key}'
        
        return headers
    
    def _build_messages(self, messages: list) -> list:
        """构建消息格式"""
        return messages
    
    def _extract_response(self, response_data: Dict[str, Any]) -> Dict[str, Any]:
        """提取响应内容"""
        return {
            'content': response_data.get('choices', [{}])[0].get('message', {}).get('content', ''),
            'model': response_data.get('model', self.model),
            'usage': response_data.get('usage', {}),
            'raw': response_data
        }
