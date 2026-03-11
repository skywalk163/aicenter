"""
TTS引擎基类
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import httpx


class TTSEngineBase(ABC):
    """TTS引擎基类"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.type = config.get('type', 'cloud')
        self.voice = config.get('voice', '')
        
        # 云端配置
        self.api_key = config.get('api_key')
        self.secret_key = config.get('secret_key')
        self.base_url = config.get('base_url', '')
    
    @abstractmethod
    async def synthesize(self, text: str, **kwargs) -> Dict[str, Any]:
        """
        文字转语音
        
        Args:
            text: 要合成的文本
            **kwargs: 额外参数 (voice, speed等)
            
        Returns:
            包含音频数据的字典
        """
        pass
    
    def _make_request_headers(self) -> Dict[str, str]:
        """生成请求头"""
        headers = {}
        
        if self.api_key:
            headers['Authorization'] = f'Bearer {self.api_key}'
        
        return headers
    
    def _extract_response(self, audio_data: bytes, format: str = 'mp3') -> Dict[str, Any]:
        """提取响应内容"""
        import base64
        
        return {
            'audio': base64.b64encode(audio_data).decode('utf-8'),
            'format': format,
            'size': len(audio_data),
        }
