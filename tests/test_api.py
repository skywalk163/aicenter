"""
家庭智能中心API测试
"""
import pytest
import httpx
import json
from pathlib import Path

BASE_URL = "http://localhost:1337"


@pytest.mark.asyncio
async def test_root():
    """测试根路径"""
    async with httpx.AsyncClient() as client:
        response = await client.get(BASE_URL)
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "家庭智能中心"
        assert "endpoints" in data


@pytest.mark.asyncio
async def test_health():
    """测试健康检查"""
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "engines" in data


@pytest.mark.asyncio
async def test_llm_engines():
    """测试获取LLM引擎列表"""
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/api/v1/llm/engines")
        assert response.status_code == 200
        data = response.json()
        assert "engines" in data
        assert "default" in data


@pytest.mark.asyncio
async def test_asr_engines():
    """测试获取ASR引擎列表"""
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/api/v1/asr/engines")
        assert response.status_code == 200
        data = response.json()
        assert "engines" in data
        assert "default" in data


@pytest.mark.asyncio
async def test_tts_engines():
    """测试获取TTS引擎列表"""
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/api/v1/tts/engines")
        assert response.status_code == 200
        data = response.json()
        assert "engines" in data
        assert "default" in data


@pytest.mark.asyncio
async def test_config():
    """测试获取配置"""
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/api/v1/config")
        assert response.status_code == 200
        data = response.json()
        assert "llm" in data
        assert "asr" in data
        assert "tts" in data


# 注意：以下测试需要配置有效的API密钥
# 如果没有配置API密钥，这些测试会失败

@pytest.mark.asyncio
@pytest.mark.skip(reason="需要配置有效的API密钥")
async def test_llm_chat():
    """测试LLM对话"""
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            f"{BASE_URL}/api/v1/llm/chat",
            json={
                "messages": [{"role": "user", "content": "你好"}]
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "response" in data


@pytest.mark.asyncio
@pytest.mark.skip(reason="需要配置有效的API密钥和音频文件")
async def test_asr_transcribe():
    """测试语音识别"""
    # 创建一个测试音频文件（这里使用空文件，实际测试需要真实音频）
    test_audio = Path(__file__).parent / "test_audio.wav"
    
    if not test_audio.exists():
        pytest.skip("测试音频文件不存在")
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        with open(test_audio, "rb") as f:
            files = {"audio": ("audio.wav", f, "audio/wav")}
            response = await client.post(
                f"{BASE_URL}/api/v1/asr/transcribe",
                files=files
            )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "text" in data


@pytest.mark.asyncio
@pytest.mark.skip(reason="需要配置有效的API密钥")
async def test_tts_synthesize():
    """测试语音合成"""
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            f"{BASE_URL}/api/v1/tts/synthesize",
            json={
                "text": "你好，欢迎使用家庭智能中心"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "audio" in data
        assert "format" in data


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
