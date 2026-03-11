"""
模型路由器模块
负责智能选择和降级LLM引擎
"""
import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from fastapi import HTTPException

from .config_loader import ConfigManager
from ..engines import LLMEngineFactory


logger = logging.getLogger(__name__)


@dataclass
class EngineMatchInfo:
    """引擎匹配信息"""
    name: str                          # 引擎名称
    config: Dict[str, Any]            # 引擎完整配置
    priority: int                     # 优先级
    enabled: bool                     # 是否启用


@dataclass
class EngineSelectionResult:
    """引擎选择结果"""
    success: bool                     # 是否成功
    engine_name: str                  # 选择的引擎名称
    response_content: str             # 响应内容
    model: str                        # 实际使用的模型
    usage: Dict[str, Any]            # 使用统计
    fallback_count: int              # 降级次数
    error: Optional[str] = None      # 错误信息（如果失败）


class ModelRouter:
    """模型路由器"""

    def __init__(self, config_manager: ConfigManager):
        self.config_manager = config_manager
        self.logger = logging.getLogger(__name__)

    def find_engines_by_model(self, model_name: str) -> List[EngineMatchInfo]:
        """
        根据模型名称查找匹配的引擎

        Args:
            model_name: 模型名称

        Returns:
            EngineMatchInfo对象列表
        """
        engines_dict = self.config_manager.get_engines_by_model(model_name)

        matched = []
        for engine_name, engine_config in engines_dict.items():
            matched.append(EngineMatchInfo(
                name=engine_name,
                config=engine_config,
                priority=engine_config.get('priority', 999),
                enabled=engine_config.get('enabled', True)
            ))

        return matched

    def sort_engines_by_priority(self, engines: List[EngineMatchInfo]) -> List[EngineMatchInfo]:
        """
        按优先级排序引擎

        Args:
            engines: 引擎列表

        Returns:
            排序后的引擎列表
        """
        sorted_engines = sorted(
            engines,
            key=lambda x: x.priority
        )
        return sorted_engines

    def _log_engine_selection(self, engine_info: EngineMatchInfo, reason: str):
        """记录引擎选择日志"""
        self.logger.info(
            "选择引擎 '%s' (优先级: %d, 模型: %s, 原因: %s)",
            engine_info.name,
            engine_info.priority,
            engine_info.config.get('model', 'unknown'),
            reason
        )

    def _log_fallback_event(self, from_engine: EngineMatchInfo, to_engine: EngineMatchInfo, error_message: str):
        """记录降级事件日志"""
        self.logger.warning(
            "引擎 '%s' 不可用 (原因: %s)，降级到 '%s'",
            from_engine.name,
            error_message,
            to_engine.name
        )

    async def select_engine_with_fallback(
        self,
        model_name: str,
        messages: list,
        **kwargs
    ) -> EngineSelectionResult:
        """
        带降级的引擎选择

        Args:
            model_name: 模型名称
            messages: 消息列表
            **kwargs: 其他请求参数

        Returns:
            EngineSelectionResult对象

        Raises:
            HTTPException: 当无匹配引擎或所有引擎失败时
        """
        # 查找匹配引擎
        matched_engines = self.find_engines_by_model(model_name)
        if not matched_engines:
            raise HTTPException(
                status_code=400,
                detail=f"未找到支持模型 '{model_name}' 的引擎"
            )

        # 按优先级排序
        sorted_engines = self.sort_engines_by_priority(matched_engines)

        # 依次尝试引擎
        last_error = None
        for idx, engine_info in enumerate(sorted_engines):
            try:
                # 记录引擎选择
                if idx == 0:
                    self._log_engine_selection(engine_info, reason="priority")
                else:
                    self._log_fallback_event(
                        sorted_engines[idx-1],
                        engine_info,
                        str(last_error) if last_error else "未知错误"
                    )

                # 创建引擎实例并执行请求
                engine = LLMEngineFactory.create_engine(
                    engine_info.name,
                    engine_info.config
                )

                if engine is None:
                    raise Exception(f"无法创建引擎 {engine_info.name}")

                result = await engine.chat(messages, **kwargs)

                if 'error' in result:
                    raise Exception(result['error'])

                return EngineSelectionResult(
                    success=True,
                    engine_name=engine_info.name,
                    response_content=result['content'],
                    model=result.get('model', engine_info.config.get('model')),
                    usage=result.get('usage', {}),
                    fallback_count=idx
                )

            except Exception as e:
                last_error = e
                self.logger.error(
                    "引擎 '%s' 执行失败: %s",
                    engine_info.name,
                    str(e),
                    exc_info=True
                )
                continue

        # 所有引擎失败
        raise HTTPException(
            status_code=503,
            detail=f"所有支持模型 '{model_name}' 的引擎均不可用"
        )
