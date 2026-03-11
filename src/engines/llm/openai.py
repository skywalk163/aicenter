"""
OpenAI LLM引擎
"""
import httpx
from typing import Dict, Any, AsyncGenerator
from .base import LLMEngineBase


class OpenAIEngine(LLMEngineBase):
    """OpenAI兼容的LLM引擎"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        # 确保base_url以/v1结尾
        if self.base_url and not self.base_url.endswith('/v1'):
            self.base_url = self.base_url.rstrip('/') + '/v1'
    
    async def chat(self, messages: list, **kwargs) -> Dict[str, Any]:
        """
        发送聊天请求到OpenAI兼容API
        
        Args:
            messages: 消息列表
            **kwargs: 额外参数 (max_tokens, temperature等)
            
        Returns:
            包含响应内容的字典
        """
        url = f"{self.base_url}/chat/completions"
        
        # 构建请求体
        payload = {
            "model": kwargs.get('model', self.model),
            "messages": self._build_messages(messages),
            "max_tokens": kwargs.get('max_tokens', self.max_tokens),
            "temperature": kwargs.get('temperature', self.temperature),
        }
        
        # 添加可选参数
        if 'top_p' in kwargs:
            payload['top_p'] = kwargs['top_p']
        if 'frequency_penalty' in kwargs:
            payload['frequency_penalty'] = kwargs['frequency_penalty']
        if 'presence_penalty' in kwargs:
            payload['presence_penalty'] = kwargs['presence_penalty']
        if 'stream' in kwargs:
            payload['stream'] = kwargs['stream']
        
        headers = self._make_request_headers()
        
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(url, json=payload, headers=headers)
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
    
    async def chat_stream(self, messages: list, **kwargs) -> AsyncGenerator[Dict[str, Any], None]:
        """
        发送流式聊天请求
        
        Args:
            messages: 消息列表
            **kwargs: 额外参数
            
        Yields:
            流式响应片段
        """
        url = f"{self.base_url}/chat/completions"
        
        payload = {
            "model": kwargs.get('model', self.model),
            "messages": self._build_messages(messages),
            "max_tokens": kwargs.get('max_tokens', self.max_tokens),
            "temperature": kwargs.get('temperature', self.temperature),
            "stream": True
        }
        
        headers = self._make_request_headers()
        
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                async with client.stream('POST', url, json=payload, headers=headers) as response:
                    response.raise_for_status()
                    
                    async for line in response.aiter_lines():
                        if line.startswith('data: '):
                            data = line[6:]  # 移除 "data: " 前缀
                            
                            if data == '[DONE]':
                                break
                            
                            try:
                                import json
                                chunk_data = json.loads(data)
                                delta = chunk_data.get('choices', [{}])[0].get('delta', {})
                                content = delta.get('content', '')
                                
                                if content:
                                    yield {
                                        'content': content,
                                        'delta': delta,
                                        'finish_reason': chunk_data.get('choices', [{}])[0].get('finish_reason', None)
                                    }
                            except json.JSONDecodeError:
                                continue
                                
        except Exception as e:
            yield {
                'error': f'流式请求失败: {str(e)}',
                'details': str(type(e))
            }
