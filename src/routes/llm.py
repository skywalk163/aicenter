"""
LLM API路由
"""
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse
from typing import Dict, Any, Optional
import json

from ..utils import config_manager
from ..utils.model_router import ModelRouter
from ..engines import LLMEngineFactory

router = APIRouter(prefix="/llm", tags=["LLM"])

# 初始化路由器
model_router = ModelRouter(config_manager)


@router.post("/chat")
async def chat(request: Request) -> Dict[str, Any]:
    """
    LLM对话接口

    请求体格式:
    {
        "messages": [{"role": "user", "content": "..."}],
        "engine": "openai",  // 可选，显式指定引擎时直接使用
        "stream": false,     // 可选，是否流式输出
        "model": "gpt-3.5-turbo",  // 可选，省略engine时用于智能路由
        "temperature": 0.7,  // 可选
        "max_tokens": 2000   // 可选
    }
    """
    try:
        # 解析请求体
        body = await request.json()
        messages = body.get('messages', [])
        engine_name = body.get('engine')
        model_name = body.get('model')
        stream = body.get('stream', False)

        # 验证消息格式
        if not messages:
            raise HTTPException(status_code=400, detail="messages不能为空")

        # 场景1: 显式指定引擎 - 直接使用
        if engine_name is not None:
            engine_config = config_manager.get_llm_config(engine_name)
            if engine_config is None:
                raise HTTPException(status_code=400, detail=f"引擎 {engine_name} 不存在或未配置")

            engine = LLMEngineFactory.create_engine(engine_name, engine_config.__dict__)
            if engine is None:
                raise HTTPException(status_code=500, detail=f"无法创建引擎 {engine_name}")

            return await _execute_chat_request(engine, engine_name, messages, body, stream)

        # 场景2: 省略engine但指定model - 使用智能路由
        if model_name is not None:
            selection_result = await model_router.select_engine_with_fallback(
                model_name,
                messages,
                stream=stream,
                **{k: v for k, v in body.items() if k not in ['messages', 'engine', 'model']}
            )

            return {
                "success": True,
                "engine": selection_result.engine_name,
                "response": selection_result.response_content,
                "model": selection_result.model,
                "usage": selection_result.usage,
                "fallback_count": selection_result.fallback_count
            }

        # 场景3: 同时省略engine和model - 使用默认引擎（原有行为）
        engine_name = config_manager.get_default_engine('llm')
        engine_config = config_manager.get_llm_config(engine_name)
        if engine_config is None:
            raise HTTPException(status_code=400, detail=f"默认引擎 {engine_name} 不存在或未配置")

        engine = LLMEngineFactory.create_engine(engine_name, engine_config.__dict__)
        if engine is None:
            raise HTTPException(status_code=500, detail=f"无法创建引擎 {engine_name}")

        return await _execute_chat_request(engine, engine_name, messages, body, stream)

    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="无效的JSON格式")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器错误: {str(e)}")


async def _execute_chat_request(engine, engine_name, messages, body, stream) -> Dict[str, Any]:
    """
    执行聊天请求（提取公共逻辑）

    Args:
        engine: 引擎实例
        engine_name: 引擎名称
        messages: 消息列表
        body: 请求体
        stream: 是否流式输出

    Returns:
        响应字典
    """
    # 处理流式请求
    if stream:
        stream_params = body.copy()
        stream_params.pop('messages', None)  # 移除messages参数
        return StreamingResponse(
            _stream_response(engine, messages, stream_params),
            media_type="text/event-stream"
        )

    # 非流式请求 - 移除messages避免重复传递
    chat_params = body.copy()
    chat_params.pop('messages', None)  # 移除messages参数
    result = await engine.chat(messages, **chat_params)

    if 'error' in result:
        raise HTTPException(status_code=500, detail=result['error'])

    return {
        "success": True,
        "engine": engine_name,
        "response": result['content'],
        "model": result.get('model', getattr(engine, 'model', 'unknown')),
        "usage": result.get('usage', {}),
        "fallback_count": 0
    }


async def _stream_response(engine, messages, body):
    """流式响应生成器"""
    async for chunk in engine.chat_stream(messages, **body):
        if 'error' in chunk:
            yield f"data: {json.dumps({'error': chunk['error']})}\n\n"
            break
        
        if chunk.get('finish_reason'):
            yield f"data: [DONE]\n\n"
            break
        
        yield f"data: {json.dumps({'content': chunk['content']})}\n\n"


@router.get("/engines")
async def list_engines() -> Dict[str, Any]:
    """
    获取可用的LLM引擎列表
    """
    engines = config_manager.get_available_engines('llm')
    default_engine = config_manager.get_default_engine('llm')
    
    return {
        "engines": engines,
        "default": default_engine
    }


@router.get("/engines/{engine_name}")
async def get_engine_info(engine_name: str) -> Dict[str, Any]:
    """
    获取特定引擎的配置信息（不包含敏感信息）
    """
    engine_config = config_manager.get_llm_config(engine_name)
    if engine_config is None:
        raise HTTPException(status_code=404, detail=f"引擎 {engine_name} 不存在")
    
    return {
        "name": engine_name,
        "type": engine_config.type,
        "enabled": engine_config.enabled,
        "priority": engine_config.priority,
        "model": engine_config.model,
        "has_api_key": bool(engine_config.api_key)
    }
