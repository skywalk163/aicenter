"""
OpenAI TTS引擎
"""
import httpx
from typing import Dict, Any
from .base import TTSEngineBase


class OpenAITTSEngine(TTSEngineBase):
    """OpenAI语音合成引擎"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        # 确保base_url以/v1结尾
        if self.base_url and not self.base_url.endswith('/v1'):
            self.base_url = self.base_url.rstrip('/') + '/v1'
    
    async def synthesize(self, text: str, **kwargs) -> Dict[str, Any]:
        """
        使用OpenAI TTS进行语音合成
        
        Args:
            text: 要合成的文本
            **kwargs: 额外参数 (voice, speed等)
            
        Returns:
            包含音频数据的字典
        """
        url = f"{self.base_url}/audio/speech"
        
        # 构建请求体
        payload = {
            'model': 'tts-1',
            'input': text,
            'voice': kwargs.get('voice', self.voice),
            'response_format': kwargs.get('format', 'mp3'),
        }
        
        # 添加可选参数
        if 'speed' in kwargs:
            payload['speed'] = kwargs['speed']
        
        headers = self._make_request_headers()
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(url, json=payload, headers=headers)
                response.raise_for_status()
                audio_data = response.content
                
                return self._extract_response(audio_data, payload['response_format'])
                
        except httpx.HTTPStatusError as e:
            return {
                'error': f'HTTP错误: {e.response.status_code}',
                'details': e.response.text
            }
        except Exception as e:
            return {
                'error': f'请求失败: {str(e)}',
                'details': str(type(e))
            }
