"""
LLM模型路由集成测试
"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch
from src.api.main import app


client = TestClient(app)


class TestLLMRoutingIntegration:
    """测试LLM模型路由集成功能"""

    def test_model_routing_basic(self):
        """测试基本模型路由场景"""
        # Mock引擎成功响应
        with patch('src.engines.llm.base.BaseLLMEngine.chat', new_callable=AsyncMock) as mock_chat:
            mock_chat.return_value = {
                "content": "测试响应",
                "model": "gpt-3.5-turbo",
                "usage": {"prompt_tokens": 10, "completion_tokens": 20}
            }

            response = client.post(
                "/api/v1/llm/chat",
                json={
                    "messages": [{"role": "user", "content": "你好"}],
                    "model": "gpt-3.5-turbo"
                }
            )

            assert response.status_code == 200
            data = response.json()
            assert data["success"] == True
            assert "engine" in data
            assert data["response"] == "测试响应"
            assert data["fallback_count"] == 0

    def test_model_routing_fallback(self):
        """测试自动降级场景"""
        # Mock第一个引擎失败，第二个引擎成功
        call_count = [0]

        async def mock_chat_with_fallback(messages, **kwargs):
            call_count[0] += 1
            if call_count[0] == 1:
                raise Exception("第一个引擎失败")
            return {
                "content": "降级后的响应",
                "model": "gpt-3.5-turbo",
                "usage": {"prompt_tokens": 10, "completion_tokens": 20}
            }

        with patch('src.engines.llm.base.BaseLLMEngine.chat', new_callable=AsyncMock) as mock_chat:
            mock_chat.side_effect = mock_chat_with_fallback

            response = client.post(
                "/api/v1/llm/chat",
                json={
                    "messages": [{"role": "user", "content": "你好"}],
                    "model": "gpt-3.5-turbo"
                }
            )

            assert response.status_code == 200
            data = response.json()
            assert data["success"] == True
            assert data["response"] == "降级后的响应"
            assert data["fallback_count"] >= 1

    def test_model_routing_no_match(self):
        """测试无匹配模型场景"""
        response = client.post(
            "/api/v1/llm/chat",
            json={
                "messages": [{"role": "user", "content": "你好"}],
                "model": "unknown-model"
            }
        )

        assert response.status_code == 400
        assert "未找到支持模型" in response.json()["detail"]

    def test_model_routing_all_failed(self):
        """测试所有引擎失败场景"""
        # Mock所有引擎都失败
        with patch('src.engines.llm.base.BaseLLMEngine.chat', new_callable=AsyncMock) as mock_chat:
            mock_chat.side_effect = Exception("引擎失败")

            response = client.post(
                "/api/v1/llm/chat",
                json={
                    "messages": [{"role": "user", "content": "你好"}],
                    "model": "gpt-3.5-turbo"
                }
            )

            assert response.status_code == 503
            assert "所有支持模型" in response.json()["detail"]

    def test_explicit_engine(self):
        """测试显式指定引擎场景"""
        with patch('src.engines.llm.base.BaseLLMEngine.chat', new_callable=AsyncMock) as mock_chat:
            mock_chat.return_value = {
                "content": "显式指定引擎的响应",
                "model": "gpt-3.5-turbo",
                "usage": {"prompt_tokens": 10, "completion_tokens": 20}
            }

            response = client.post(
                "/api/v1/llm/chat",
                json={
                    "messages": [{"role": "user", "content": "你好"}],
                    "engine": "openai"
                }
            )

            assert response.status_code == 200
            data = response.json()
            assert data["success"] == True
            assert data["engine"] == "openai"
            assert data["fallback_count"] == 0

    def test_default_engine(self):
        """测试使用默认引擎场景"""
        with patch('src.engines.llm.base.BaseLLMEngine.chat', new_callable=AsyncMock) as mock_chat:
            mock_chat.return_value = {
                "content": "默认引擎的响应",
                "model": "gpt-3.5-turbo",
                "usage": {"prompt_tokens": 10, "completion_tokens": 20}
            }

            response = client.post(
                "/api/v1/llm/chat",
                json={
                    "messages": [{"role": "user", "content": "你好"}]
                }
            )

            assert response.status_code == 200
            data = response.json()
            assert data["success"] == True
            # 应该使用配置的默认引擎
            assert "engine" in data
            assert data["fallback_count"] == 0

    def test_messages_validation(self):
        """测试消息验证"""
        response = client.post(
            "/api/v1/llm/chat",
            json={
                "messages": [],
                "model": "gpt-3.5-turbo"
            }
        )

        assert response.status_code == 400
        assert "messages不能为空" in response.json()["detail"]

    def test_invalid_json(self):
        """测试无效JSON格式"""
        # 注意：TestClient会自动处理JSON解析，这里测试的是缺少必需字段的情况
        response = client.post(
            "/api/v1/llm/chat",
            json={}
        )

        assert response.status_code == 400
        assert "messages不能为空" in response.json()["detail"]

    def test_engine_not_found(self):
        """测试引擎不存在场景"""
        response = client.post(
            "/api/v1/llm/chat",
            json={
                "messages": [{"role": "user", "content": "你好"}],
                "engine": "non-existent-engine"
            }
        )

        assert response.status_code == 400
        assert "不存在或未配置" in response.json()["detail"]


class TestLLMRoutingStreaming:
    """测试流式响应的模型路由"""

    def test_streaming_with_model_routing(self):
        """测试流式响应的模型路由"""
        async def mock_chat_stream(messages, **kwargs):
            yield {"content": "流式"}
            yield {"content": "响应"}
            yield {"finish_reason": "stop"}

        with patch('src.engines.llm.base.BaseLLMEngine.chat_stream', new_callable=AsyncMock) as mock_stream:
            mock_stream.side_effect = mock_chat_stream

            response = client.post(
                "/api/v1/llm/chat",
                json={
                    "messages": [{"role": "user", "content": "你好"}],
                    "model": "gpt-3.5-turbo",
                    "stream": True
                }
            )

            assert response.status_code == 200
            assert response.headers["content-type"] == "text/event-stream; charset=utf-8"

            # 验证流式响应内容
            content = response.content.decode()
            assert "data:" in content
            assert "[DONE]" in content


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
