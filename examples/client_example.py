"""
家庭智能中心客户端示例
展示如何使用家庭智能中心的API
"""
import httpx
import base64
import json


class HomeIntelligenceClient:
    """家庭智能中心客户端"""
    
    def __init__(self, base_url: str = "http://localhost:1337"):
        self.base_url = base_url
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def close(self):
        """关闭客户端"""
        await self.client.aclose()
    
    async def get_status(self) -> dict:
        """获取服务状态"""
        response = await self.client.get(f"{self.base_url}/health")
        return response.json()
    
    async def llm_chat(
        self,
        message: str,
        engine: str = None,
        stream: bool = False,
        **kwargs
    ) -> dict:
        """
        LLM对话
        
        Args:
            message: 用户消息
            engine: 使用的引擎（可选）
            stream: 是否流式输出
            **kwargs: 其他参数
            
        Returns:
            响应结果
        """
        payload = {
            "messages": [{"role": "user", "content": message}],
            "stream": stream,
            **kwargs
        }
        
        if engine:
            payload["engine"] = engine
        
        response = await self.client.post(
            f"{self.base_url}/api/v1/llm/chat",
            json=payload
        )
        
        return response.json()
    
    async def llm_chat_stream(
        self,
        message: str,
        engine: str = None,
        **kwargs
    ):
        """
        LLM流式对话
        
        Args:
            message: 用户消息
            engine: 使用的引擎（可选）
            **kwargs: 其他参数
            
        Yields:
            流式响应片段
        """
        payload = {
            "messages": [{"role": "user", "content": message}],
            "stream": True,
            **kwargs
        }
        
        if engine:
            payload["engine"] = engine
        
        async with self.client.stream(
            'POST',
            f"{self.base_url}/api/v1/llm/chat",
            json=payload
        ) as response:
            async for line in response.aiter_lines():
                if line.startswith('data: '):
                    data = line[6:]
                    if data == '[DONE]':
                        break
                    try:
                        yield json.loads(data)
                    except json.JSONDecodeError:
                        continue
    
    async def asr_transcribe(
        self,
        audio_path: str,
        engine: str = None,
        language: str = None
    ) -> dict:
        """
        语音识别
        
        Args:
            audio_path: 音频文件路径
            engine: 使用的引擎（可选）
            language: 语言代码（可选）
            
        Returns:
            识别结果
        """
        with open(audio_path, 'rb') as f:
            files = {"audio": ("audio.wav", f, "audio/wav")}
            data = {}
            
            if engine:
                data["engine"] = engine
            if language:
                data["language"] = language
            
            response = await self.client.post(
                f"{self.base_url}/api/v1/asr/transcribe",
                files=files,
                data=data
            )
        
        return response.json()
    
    async def tts_synthesize(
        self,
        text: str,
        engine: str = None,
        voice: str = None,
        output_path: str = None,
        **kwargs
    ) -> dict:
        """
        语音合成
        
        Args:
            text: 要合成的文本
            engine: 使用的引擎（可选）
            voice: 声音类型（可选）
            output_path: 输出文件路径（可选）
            **kwargs: 其他参数
            
        Returns:
            合成结果
        """
        payload = {"text": text, **kwargs}
        
        if engine:
            payload["engine"] = engine
        if voice:
            payload["voice"] = voice
        
        response = await self.client.post(
            f"{self.base_url}/api/v1/tts/synthesize",
            json=payload
        )
        
        result = response.json()
        
        # 如果指定了输出路径，保存音频文件
        if output_path and result.get("success"):
            audio_data = base64.b64decode(result["audio"])
            with open(output_path, 'wb') as f:
                f.write(audio_data)
            result["saved_to"] = output_path
        
        return result


async def main():
    """示例主函数"""
    client = HomeIntelligenceClient()
    
    try:
        # 1. 检查服务状态
        print("检查服务状态...")
        status = await client.get_status()
        print(f"服务状态: {status['status']}")
        print(f"可用引擎: {status['engines']}")
        print()
        
        # 2. LLM对话示例
        print("LLM对话示例:")
        response = await client.llm_chat("你好，请介绍一下你自己")
        if response.get("success"):
            print(f"AI回复: {response['response']}")
            print(f"使用引擎: {response['engine']}")
        else:
            print(f"请求失败: {response}")
        print()
        
        # 3. 流式对话示例
        print("流式对话示例:")
        print("AI: ", end="", flush=True)
        async for chunk in client.llm_chat_stream("请用一句话描述什么是人工智能"):
            if "content" in chunk:
                print(chunk["content"], end="", flush=True)
        print("\n")
        
        # 4. 语音合成示例
        print("语音合成示例:")
        tts_result = await client.tts_synthesize(
            text="你好，欢迎使用家庭智能中心",
            voice="alloy",
            output_path="output.mp3"
        )
        if tts_result.get("success"):
            print(f"合成成功，格式: {tts_result['format']}")
            print(f"文件大小: {tts_result['size']} 字节")
            if "saved_to" in tts_result:
                print(f"已保存到: {tts_result['saved_to']}")
        else:
            print(f"合成失败: {tts_result}")
        print()
        
    finally:
        await client.close()


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
