"""
Ollama LLM引擎 (本地推理)
"""
import httpx
from typing import Dict, Any, AsyncGenerator
from .base import LLMEngineBase


class OllamaEngine(LLMEngineBase):
    """Ollama本地LLM引擎"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        # Ollama通常不需要API key
        self.api_key = None
    
    async def chat(self, messages: list, **kwargs) -> Dict[str, Any]:
        """
        发送聊天请求到Ollama
        
        Args:
            messages: 消息列表
            **kwargs: 额外参数
            
        Returns:
            包含响应内容的字典
        """
        url = f"{self.base_url}/api/chat"
        
        # 构建请求体 (Ollama格式)
        # 如果传入的model参数不是有效的Ollama模型，使用配置的默认模型
        model_name = kwargs.get('model', self.model)
        # 简单检查：如果model名称包含OpenAI的模型名，使用默认的Ollama模型
        if any(x in model_name.lower() for x in ['gpt-', 'claude-', 'gemini-']):
            model_name = self.model
        
        payload = {
            "model": model_name,
            "messages": self._build_messages(messages),
            "stream": False,
            "options": {
                "num_predict": kwargs.get('max_tokens', self.max_tokens),
                "temperature": kwargs.get('temperature', self.temperature),
            }
        }
        
        headers = self._make_request_headers()
        
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:  # Ollama可能需要更长时间
                response = await client.post(url, json=payload, headers=headers)
                response.raise_for_status()
                response_data = response.json()
                
                # Ollama的响应格式不同
                return {
                    'content': response_data.get('message', {}).get('content', ''),
                    'model': response_data.get('model', self.model),
                    'usage': {
                        'prompt_tokens': response_data.get('prompt_eval_count', 0),
                        'completion_tokens': response_data.get('eval_count', 0),
                        'total_tokens': response_data.get('prompt_eval_count', 0) + response_data.get('eval_count', 0)
                    },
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
    
    async def chat_stream(self, messages: list, **kwargs) -> AsyncGenerator[Dict[str, Any], None]:
        """
        发送流式聊天请求到Ollama
        
        Args:
            messages: 消息列表
            **kwargs: 额外参数
            
        Yields:
            流式响应片段
        """
        url = f"{self.base_url}/api/chat"
        
        # 如果传入的model参数不是有效的Ollama模型，使用配置的默认模型
        model_name = kwargs.get('model', self.model)
        if any(x in model_name.lower() for x in ['gpt-', 'claude-', 'gemini-']):
            model_name = self.model
        
        payload = {
            "model": model_name,
            "messages": self._build_messages(messages),
            "stream": True,
            "options": {
                "num_predict": kwargs.get('max_tokens', self.max_tokens),
                "temperature": kwargs.get('temperature', self.temperature),
            }
        }
        
        headers = self._make_request_headers()
        
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                async with client.stream('POST', url, json=payload, headers=headers) as response:
                    response.raise_for_status()
                    
                    async for line in response.aiter_lines():
                        if line.strip():
                            try:
                                import json
                                chunk_data = json.loads(line)
                                
                                if chunk_data.get('done', False):
                                    break
                                
                                content = chunk_data.get('message', {}).get('content', '')
                                
                                if content:
                                    yield {
                                        'content': content,
                                        'delta': {'content': content},
                                        'finish_reason': None
                                    }
                            except json.JSONDecodeError:
                                continue
                                
        except Exception as e:
            yield {
                'error': f'流式请求失败: {str(e)}',
                'details': str(type(e))
            }
