"""
Edge TTS引擎 (本地)
"""
import httpx
from typing import Dict, Any
from .base import TTSEngineBase


class EdgeTTSEngine(TTSEngineBase):
    """微软Edge TTS引擎 (免费，无需API Key)"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.base_url = 'https://speech.platform.bing.com/consumer/speech/synthesize/readaloud/edge/v1'
    
    async def synthesize(self, text: str, **kwargs) -> Dict[str, Any]:
        """
        使用Edge TTS进行语音合成
        
        Args:
            text: 要合成的文本
            **kwargs: 额外参数 (voice, speed等)
            
        Returns:
            包含音频数据的字典
        """
        voice = kwargs.get('voice', self.voice)
        if not voice:
            voice = 'zh-CN-XiaoxiaoNeural'  # 默认中文女声
        
        # 构建SSML
        ssml = f'''<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="zh-CN">
            <voice name="{voice}">
                <prosody rate="{kwargs.get('speed', 1.0)}">{text}</prosody>
            </voice>
        </speak>'''
        
        headers = {
            'Content-Type': 'application/ssml+xml',
            'X-Microsoft-OutputFormat': 'audio-24khz-48kbitrate-mono-mp3',
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(self.base_url, data=ssml.encode('utf-8'), headers=headers)
                response.raise_for_status()
                audio_data = response.content
                
                return self._extract_response(audio_data, 'mp3')
                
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
