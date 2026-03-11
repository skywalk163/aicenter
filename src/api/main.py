"""
家庭智能中心 - 主应用
提供统一的API接口，中继各种LLM和语音服务
"""
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from typing import Optional
import uvicorn
import sys
import json
import httpx
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.utils import config_manager
from src.routes import llm_router, asr_router, tts_router
from src.engines import LLMEngineFactory
from src.engines.provider_registry import ProviderRegistry

# 创建FastAPI应用
app = FastAPI(
    title="家庭智能中心",
    description="统一的AI服务中继平台，支持LLM、语音识别和语音合成",
    version="1.0.0"
)

# 获取服务器配置
server_config = config_manager.get_server_config()

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=server_config.get('cors_origins', ['*']),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(llm_router, prefix="/api/v1")
app.include_router(asr_router, prefix="/api/v1")
app.include_router(tts_router, prefix="/api/v1")


# OpenAI兼容的API端点
@app.post("/v1/chat/completions")
async def openai_chat_completions(request: Request):
    """
    OpenAI兼容的聊天完成API
    路径: /v1/chat/completions
    
    这使得现有的OpenAI客户端可以直接使用，无需修改代码
    只需将base_url设置为 http://your-server:1337
    
    支持provider参数来区分不同供应商的相同模型名
    """
    try:
        body = await request.json()
        
        # 提取OpenAI格式的参数
        messages = body.get('messages', [])
        model = body.get('model', '')
        provider = body.get('provider', None)  # 新增provider参数
        stream = body.get('stream', False)
        temperature = body.get('temperature', None)
        max_tokens = body.get('max_tokens', None)
        
        # 验证消息格式
        if not messages:
            raise HTTPException(status_code=400, detail="messages不能为空")
        
        # 确定使用的引擎
        engine_name = None
        
        # 如果指定了provider，使用provider来确定引擎
        if provider:
            provider_info = ProviderRegistry.get(provider)
            if provider_info:
                # 根据provider类型确定引擎
                if provider_info.type == 'local':
                    engine_name = 'ollama'
                else:
                    # 对于云端提供商，使用provider名称作为引擎
                    engine_name = provider
            else:
                raise HTTPException(status_code=400, detail=f"提供商 {provider} 不存在")
        elif 'engine' in body:
            # 如果在消息中指定了engine参数，使用它
            engine_name = body['engine']
        else:
            # 否则使用默认引擎
            engine_name = config_manager.get_default_engine('llm')
        
        # 获取引擎配置
        engine_config = config_manager.get_llm_config(engine_name)
        if engine_config is None:
            raise HTTPException(status_code=400, detail=f"引擎 {engine_name} 不存在或未配置")
        
        # 创建引擎实例
        engine = LLMEngineFactory.create_engine(engine_name, engine_config.__dict__)
        if engine is None:
            raise HTTPException(status_code=500, detail=f"无法创建引擎 {engine_name}")
        
        # 处理流式请求
        if stream:
            # 移除messages参数避免重复传递
            stream_params = body.copy()
            stream_params.pop('messages', None)
            return StreamingResponse(
                _openai_stream_response(engine, messages, stream_params),
                media_type="text/event-stream"
            )
        
        # 非流式请求 - 移除messages参数避免重复传递
        chat_params = body.copy()
        chat_params.pop('messages', None)  # 移除messages参数
        result = await engine.chat(messages, **chat_params)
        
        if 'error' in result:
            raise HTTPException(status_code=500, detail=result['error'])
        
        # 转换为OpenAI格式
        openai_response = {
            "id": f"chatcmpl-{generate_id()}",
            "object": "chat.completion",
            "created": int(__import__('time').time()),
            "model": model or engine_config.model,
            "provider": provider or engine_name,  # 添加provider信息
            "choices": [
                {
                    "index": 0,
                    "message": {
                        "role": "assistant",
                        "content": result['content']
                    },
                    "finish_reason": "stop"
                }
            ],
            "usage": {
                "prompt_tokens": result.get('usage', {}).get('prompt_tokens', 0),
                "completion_tokens": result.get('usage', {}).get('completion_tokens', 0),
                "total_tokens": result.get('usage', {}).get('total_tokens', 0)
            }
        }
        
        return openai_response
        
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="无效的JSON格式")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器错误: {str(e)}")


@app.get("/v1/models")
async def list_models(provider: Optional[str] = None):
    """
    OpenAI兼容的模型列表API
    路径: /v1/models?provider={provider}
    
    返回可用的模型列表，格式与OpenAI API兼容
    支持provider参数来过滤特定提供商的模型
    """
    import time
    
    models = []
    
    # 如果指定了provider，只返回该provider的模型
    if provider:
        provider_info = ProviderRegistry.get(provider)
        if provider_info:
            for model_name in provider_info.models:
                models.append({
                    "id": model_name,
                    "object": "model",
                    "created": int(time.time()),
                    "owned_by": provider_info.display_name,
                    "provider": provider_info.name
                })
        else:
            raise HTTPException(status_code=404, detail=f"提供商 {provider} 不存在")
    else:
        # 返回所有提供商的模型
        for provider_info in ProviderRegistry.list_all():
            for model_name in provider_info.models:
                models.append({
                    "id": model_name,
                    "object": "model",
                    "created": int(time.time()),
                    "owned_by": provider_info.display_name,
                    "provider": provider_info.name
                })
    
    # 返回OpenAI格式的响应
    return {
        "object": "list",
        "data": models
    }


@app.get("/v1/providers")
async def list_providers():
    """
    列出所有可用的提供商
    路径: /v1/providers
    
    返回所有AI服务提供商的信息
    """
    providers = []
    
    for provider_info in ProviderRegistry.list_all():
        providers.append({
            "name": provider_info.name,
            "display_name": provider_info.display_name,
            "type": provider_info.type,
            "models": provider_info.models,
            "requires_auth": provider_info.requires_auth,
            "description": provider_info.description,
            "icon": provider_info.icon
        })
    
    return {
        "object": "list",
        "data": providers
    }


@app.get("/v1/providers/{provider_name}")
async def get_provider(provider_name: str):
    """
    获取特定提供商的详细信息
    路径: /v1/providers/{provider_name}
    """
    provider_info = ProviderRegistry.get(provider_name)
    if not provider_info:
        raise HTTPException(status_code=404, detail=f"提供商 {provider_name} 不存在")
    
    return {
        "name": provider_info.name,
        "display_name": provider_info.display_name,
        "type": provider_info.type,
        "base_url": provider_info.base_url,
        "models": provider_info.models,
        "requires_auth": provider_info.requires_auth,
        "description": provider_info.description,
        "icon": provider_info.icon
    }


@app.get("/v1/models/{model_id}")
async def get_model(model_id: str):
    """
    OpenAI兼容的获取模型详情API
    路径: /v1/models/{model_id}
    """
    import time
    
    # 查找匹配的模型
    engines = config_manager.get_available_engines('llm')
    
    for engine_name in engines:
        engine_config = config_manager.get_llm_config(engine_name)
        if engine_config:
            # 检查是否匹配
            if model_id == engine_config.model or model_id == engine_name:
                return {
                    "id": model_id,
                    "object": "model",
                    "created": int(time.time()),
                    "owned_by": f"{engine_name}-{engine_config.type}"
                }
    
    # 如果是Ollama，尝试匹配Ollama模型
    ollama_config = config_manager.get_llm_config('ollama')
    if ollama_config and ollama_config.type == 'local':
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(f"{ollama_config.base_url}/api/tags")
                if response.status_code == 200:
                    ollama_models = response.json().get('models', [])
                    for ollama_model in ollama_models:
                        if model_id in ollama_model['name']:
                            return {
                                "id": model_id,
                                "object": "model",
                                "created": int(time.time()),
                                "owned_by": "ollama-local"
                            }
        except:
            pass
    
    raise HTTPException(status_code=404, detail=f"模型 {model_id} 不存在")


async def _openai_stream_response(engine, messages, body):
    """OpenAI兼容的流式响应生成器"""
    async for chunk in engine.chat_stream(messages, **body):
        if 'error' in chunk:
            yield f"data: {json.dumps({'error': chunk['error']})}\n\n"
            break
        
        if chunk.get('finish_reason'):
            yield f"data: [DONE]\n\n"
            break
        
        # 转换为OpenAI格式
        openai_chunk = {
            "id": f"chatcmpl-{generate_id()}",
            "object": "chat.completion.chunk",
            "created": int(__import__('time').time()),
            "model": body.get('model', 'unknown'),
            "choices": [
                {
                    "index": 0,
                    "delta": {
                        "content": chunk['content']
                    },
                    "finish_reason": None
                }
            ]
        }
        
        yield f"data: {json.dumps(openai_chunk)}\n\n"


def generate_id():
    """生成简单的ID"""
    import random
    import string
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=29))


@app.get("/")
async def root():
    """根路径"""
    return {
        "name": "家庭智能中心",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "llm": "/api/v1/llm/chat",
            "openai_compatible": {
                "chat": "/v1/chat/completions",
                "models": "/v1/models"
            },
            "asr": "/api/v1/asr/transcribe",
            "tts": "/api/v1/tts/synthesize"
        },
        "note": "OpenAI兼容API: 设置base_url为http://your-server:1337即可使用"
    }


@app.get("/health")
async def health():
    """健康检查"""
    return {
        "status": "healthy",
        "engines": {
            "llm": config_manager.get_available_engines('llm'),
            "asr": config_manager.get_available_engines('asr'),
            "tts": config_manager.get_available_engines('tts')
        }
    }


@app.get("/api/v1/config")
async def get_config():
    """
    获取系统配置（不包含敏感信息）
    """
    return {
        "llm": {
            "engines": config_manager.get_available_engines('llm'),
            "default": config_manager.get_default_engine('llm')
        },
        "asr": {
            "engines": config_manager.get_available_engines('asr'),
            "default": config_manager.get_default_engine('asr')
        },
        "tts": {
            "engines": config_manager.get_available_engines('tts'),
            "default": config_manager.get_default_engine('tts')
        }
    }


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """全局异常处理"""
    return JSONResponse(
        status_code=500,
        content={
            "error": "服务器内部错误",
            "detail": str(exc)
        }
    )


def main():
    """启动服务器"""
    host = server_config.get('host', '0.0.0.0')
    port = server_config.get('port', 1337)
    debug = server_config.get('debug', False)
    
    print("""
    ==========================================================
           Home Intelligence Center - 家庭智能中心
    ==========================================================
    版本: 1.0.0
    地址: http://{}:{}
    调试模式: {}
    ==========================================================
    API端点:
    - OpenAI兼容:  /v1/chat/completions  (推荐用于现有软件)
    - LLM对话:     /api/v1/llm/chat
    - 语音识别:    /api/v1/asr/transcribe
    - 语音合成:    /api/v1/tts/synthesize
    - 健康检查:    /health
    ==========================================================
    OpenAI兼容使用方法:
    设置 base_url = "http://{}:{}"
    路径: /v1/chat/completions
    ==========================================================
    """.format(host, port, '开启' if debug else '关闭', host, port))
    
    uvicorn.run(
        "src.api.main:app",
        host=host,
        port=port,
        reload=debug,
        log_level="info" if debug else "warning"
    )


if __name__ == "__main__":
    main()
