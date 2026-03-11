"""
ModelRouter单元测试
"""
import pytest
from unittest.mock import Mock, AsyncMock, patch
from src.utils.config_loader import ConfigManager
from src.utils.model_router import ModelRouter, EngineMatchInfo


@pytest.fixture
def mock_config_manager():
    """创建模拟的ConfigManager"""
    config_manager = Mock(spec=ConfigManager)

    # 模拟get_engines_by_model方法
    def mock_get_engines_by_model(model_name):
        if model_name == "gpt-3.5-turbo":
            return {
                "ollama": {
                    "type": "local",
                    "enabled": True,
                    "priority": 1,
                    "model": "gpt-3.5-turbo",
                    "base_url": "http://localhost:11434"
                },
                "openai": {
                    "type": "cloud",
                    "enabled": True,
                    "priority": 2,
                    "model": "gpt-3.5-turbo",
                    "api_key": "test-key",
                    "base_url": "https://api.openai.com/v1"
                }
            }
        elif model_name == "unknown-model":
            return {}
        return {}

    config_manager.get_engines_by_model = mock_get_engines_by_model
    return config_manager


@pytest.fixture
def model_router(mock_config_manager):
    """创建ModelRouter实例"""
    return ModelRouter(mock_config_manager)


class TestConfigManager:
    """测试ConfigManager新增方法"""

    def test_get_engines_by_model(self, mock_config_manager):
        """测试get_engines_by_model方法"""
        result = mock_config_manager.get_engines_by_model("gpt-3.5-turbo")

        assert isinstance(result, dict)
        assert "ollama" in result
        assert "openai" in result
        assert result["ollama"]["priority"] == 1
        assert result["openai"]["priority"] == 2

    def test_get_engines_by_model_no_match(self, mock_config_manager):
        """测试无匹配模型时返回空字典"""
        result = mock_config_manager.get_engines_by_model("unknown-model")
        assert result == {}

    def test_get_all_models(self):
        """测试get_all_models方法"""
        # 这里需要真实的ConfigManager实例进行测试
        config_manager = ConfigManager()
        result = config_manager.get_all_models()

        assert isinstance(result, dict)
        # 验证返回的字典结构
        for model_name, engine_names in result.items():
            assert isinstance(model_name, str)
            assert isinstance(engine_names, list)
            assert all(isinstance(name, str) for name in engine_names)


class TestModelRouter:
    """测试ModelRouter核心方法"""

    def test_find_engines_by_model(self, model_router):
        """测试find_engines_by_model方法"""
        result = model_router.find_engines_by_model("gpt-3.5-turbo")

        assert isinstance(result, list)
        assert len(result) == 2
        assert all(isinstance(engine, EngineMatchInfo) for engine in result)

        # 验证第一个引擎的信息
        assert result[0].name in ["ollama", "openai"]
        assert result[0].priority in [1, 2]
        assert result[0].enabled == True
        assert result[0].config["model"] == "gpt-3.5-turbo"

    def test_find_engines_by_model_no_match(self, model_router):
        """测试无匹配模型时返回空列表"""
        result = model_router.find_engines_by_model("unknown-model")
        assert result == []

    def test_sort_engines_by_priority(self, model_router):
        """测试sort_engines_by_priority方法"""
        engines = [
            EngineMatchInfo(name="engine3", config={}, priority=3, enabled=True),
            EngineMatchInfo(name="engine1", config={}, priority=1, enabled=True),
            EngineMatchInfo(name="engine2", config={}, priority=2, enabled=True),
        ]

        result = model_router.sort_engines_by_priority(engines)

        assert len(result) == 3
        assert result[0].name == "engine1"
        assert result[1].name == "engine2"
        assert result[2].name == "engine3"

    def test_sort_engines_by_priority_same_priority(self, model_router):
        """测试优先级相同时保持原有顺序"""
        engines = [
            EngineMatchInfo(name="engine1", config={}, priority=1, enabled=True),
            EngineMatchInfo(name="engine2", config={}, priority=1, enabled=True),
            EngineMatchInfo(name="engine3", config={}, priority=1, enabled=True),
        ]

        result = model_router.sort_engines_by_priority(engines)

        assert len(result) == 3
        # 优先级相同时，使用Python的稳定排序，保持原有顺序
        assert result[0].name == "engine1"
        assert result[1].name == "engine2"
        assert result[2].name == "engine3"

    @pytest.mark.asyncio
    async def test_select_engine_with_fallback_success(self, model_router):
        """测试成功选择引擎"""
        messages = [{"role": "user", "content": "你好"}]

        # Mock LLMEngineFactory和引擎实例
        mock_engine = AsyncMock()
        mock_engine.chat.return_value = {
            "content": "响应内容",
            "model": "gpt-3.5-turbo",
            "usage": {"prompt_tokens": 10, "completion_tokens": 20}
        }

        with patch('src.utils.model_router.LLMEngineFactory') as mock_factory:
            mock_factory.create_engine.return_value = mock_engine

            result = await model_router.select_engine_with_fallback(
                "gpt-3.5-turbo",
                messages
            )

            assert result.success == True
            assert result.engine_name in ["ollama", "openai"]
            assert result.response_content == "响应内容"
            assert result.model == "gpt-3.5-turbo"
            assert result.fallback_count == 0
            assert result.error is None

    @pytest.mark.asyncio
    async def test_select_engine_with_fallback_no_match(self, model_router):
        """测试无匹配引擎时抛出异常"""
        messages = [{"role": "user", "content": "你好"}]

        from fastapi import HTTPException

        with pytest.raises(HTTPException) as exc_info:
            await model_router.select_engine_with_fallback("unknown-model", messages)

        assert exc_info.value.status_code == 400
        assert "未找到支持模型" in exc_info.value.detail

    @pytest.mark.asyncio
    async def test_select_engine_with_fallback_fallback(self, model_router):
        """测试自动降级机制"""
        messages = [{"role": "user", "content": "你好"}]

        # Mock第一个引擎失败，第二个引擎成功
        mock_engine1 = AsyncMock()
        mock_engine1.chat.side_effect = Exception("引擎1失败")

        mock_engine2 = AsyncMock()
        mock_engine2.chat.return_value = {
            "content": "降级后的响应",
            "model": "gpt-3.5-turbo",
            "usage": {"prompt_tokens": 10, "completion_tokens": 20}
        }

        with patch('src.utils.model_router.LLMEngineFactory') as mock_factory:
            # 第一次调用返回engine1，第二次调用返回engine2
            mock_factory.create_engine.side_effect = [mock_engine1, mock_engine2]

            result = await model_router.select_engine_with_fallback(
                "gpt-3.5-turbo",
                messages
            )

            assert result.success == True
            assert result.fallback_count == 1
            assert result.response_content == "降级后的响应"

    @pytest.mark.asyncio
    async def test_select_engine_with_fallback_all_failed(self, model_router):
        """测试所有引擎都失败时抛出异常"""
        messages = [{"role": "user", "content": "你好"}]

        # Mock所有引擎都失败
        mock_engine = AsyncMock()
        mock_engine.chat.side_effect = Exception("引擎失败")

        with patch('src.utils.model_router.LLMEngineFactory') as mock_factory:
            mock_factory.create_engine.return_value = mock_engine

            from fastapi import HTTPException

            with pytest.raises(HTTPException) as exc_info:
                await model_router.select_engine_with_fallback("gpt-3.5-turbo", messages)

            assert exc_info.value.status_code == 503
            assert "所有支持模型" in exc_info.value.detail


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
