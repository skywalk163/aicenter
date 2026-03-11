"""
OpenAI ASR引擎 (Whisper)
"""
import httpx
from typing import Dict, Any
from .base import ASREngineBase


class OpenAIWhisperEngine(ASREngineBase):
    """OpenAI Whisper语音识别引擎"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        # 确保base_url以/v1结尾
        if self.base_url and not self.base_url.endswith('/v1'):
            self.base_url = self.base_url.rstrip('/') + '/v1'
    
    async def transcribe(self, audio_data: bytes, **kwargs) -> Dict[str, Any]:
        """
        使用Whisper进行语音识别
        
        Args:
            audio_data: 音频数据
            **kwargs: 额外参数 (language, model等)
            
        Returns:
            包含识别结果的字典
        """
        url = f"{self.base_url}/audio/transcriptions"
        
        # 构建multipart表单数据
        files = {
            'file': ('audio.wav', audio_data, 'audio/wav')
        }
        
        data = {
            'model': kwargs.get('model', self.model),
            'language': kwargs.get('language', self.language),
        }
        
        # 添加可选参数
        if 'prompt' in kwargs:
            data['prompt'] = kwargs['prompt']
        if 'response_format' in kwargs:
            data['response_format'] = kwargs['response_format']
        if 'temperature' in kwargs:
            data['temperature'] = kwargs['temperature']
        
        headers = self._make_request_headers()
        
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(url, files=files, data=data, headers=headers)
                response.raise_for_status()
                response_data = response.json()
                
                return self._extract_response(response_data)
                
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
