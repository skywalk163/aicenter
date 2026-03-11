"""
百度ASR引擎
"""
import httpx
import base64
import hashlib
import time
from typing import Dict, Any
from .base import ASREngineBase


class BaiduASREngine(ASREngineBase):
    """百度语音识别引擎"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.base_url = 'https://vop.baidu.com/server_api'
    
    def _generate_token(self) -> str:
        """
        生成百度API Token
        注意: 实际使用时应该缓存token，避免每次请求都重新获取
        """
        token_url = 'https://aip.baidubce.com/oauth/2.0/token'
        params = {
            'grant_type': 'client_credentials',
            'client_id': self.api_key,
            'client_secret': self.secret_key
        }
        
        try:
            response = httpx.post(token_url, params=params)
            response.raise_for_status()
            data = response.json()
            return data.get('access_token', '')
        except Exception as e:
            print(f"获取百度Token失败: {e}")
            return ''
    
    def _generate_signature(self, audio_data: bytes) -> tuple:
        """生成签名"""
        # 音频数据的MD5
        audio_md5 = hashlib.md5(audio_data).hexdigest()
        
        # 当前时间戳
        timestamp = str(int(time.time()))
        
        # 生成签名 (简化版，实际需要根据百度规范)
        sign_str = f"{audio_md5}{timestamp}{self.secret_key}"
        signature = hashlib.md5(sign_str.encode()).hexdigest()
        
        return signature, timestamp
    
    async def transcribe(self, audio_data: bytes, **kwargs) -> Dict[str, Any]:
        """
        使用百度语音识别
        
        Args:
            audio_data: 音频数据
            **kwargs: 额外参数
            
        Returns:
            包含识别结果的字典
        """
        # 获取token
        access_token = self._generate_token()
        if not access_token:
            return {
                'error': '无法获取百度API Token',
                'details': '请检查API Key和Secret Key是否正确'
            }
        
        # 构建请求参数
        audio_base64 = base64.b64encode(audio_data).decode('utf-8')
        audio_len = len(audio_data)
        
        params = {
            'dev_pid': 1537,  # 普通话(支持简单的英文识别)
            'token': access_token,
            'cuid': 'home_intelligence_center',
            'len': audio_len,
            'speech': audio_base64,
        }
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(self.base_url, params=params)
                response.raise_for_status()
                response_data = response.json()
                
                if response_data.get('err_no') == 0:
                    # 成功
                    return {
                        'text': response_data.get('result', [''])[0],
                        'language': self.language,
                        'raw': response_data
                    }
                else:
                    # 错误
                    return {
                        'error': f'百度API错误: {response_data.get("err_msg", "未知错误")}',
                        'error_code': response_data.get('err_no'),
                        'raw': response_data
                    }
                    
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
