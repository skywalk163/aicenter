"""
ASR引擎基类
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import httpx


class ASREngineBase(ABC):
    """ASR引擎基类"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.type = config.get('type', 'cloud')
        self.model = config.get('model', '')
        self.language = config.get('language', 'zh-CN')
        
        # 云端配置
        self.api_key = config.get('api_key')
        self.secret_key = config.get('secret_key')
        self.base_url = config.get('base_url', '')
    
    @abstractmethod
    async def transcribe(self, audio_data: bytes, **kwargs) -> Dict[str, Any]:
        """
        语音转文字
        
        Args:
            audio_data: 音频数据 (bytes)
            **kwargs: 额外参数 (language, model等)
            
        Returns:
            包含识别结果的字典
        """
        pass
    
    def _make_request_headers(self) -> Dict[str, str]:
        """生成请求头"""
        headers = {}
        
        if self.api_key:
            headers['Authorization'] = f'Bearer {self.api_key}'
        
        return headers
    
    def _extract_response(self, response_data: Dict[str, Any]) -> Dict[str, Any]:
        """提取响应内容"""
        return {
            'text': response_data.get('text', ''),
            'language': response_data.get('language', self.language),
            'duration': response_data.get('duration', 0),
            'raw': response_data
        }
