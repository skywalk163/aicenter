"""
TTS API路由
"""
from fastapi import APIRouter, HTTPException, Request
from typing import Optional

from ..utils import config_manager
from ..engines import TTSEngineFactory

router = APIRouter(prefix="/tts", tags=["TTS"])


@router.post("/synthesize")
async def synthesize(request: Request):
    """
    语音合成接口
    
    请求体格式:
    {
        "text": "要合成的文本",
        "engine": "openai",  // 可选，默认使用配置的默认引擎
        "voice": "alloy",    // 可选，声音类型
        "speed": 1.0,        // 可选，语速
        "format": "mp3"      // 可选，音频格式
    }
    
    返回:
    {
        "success": true,
        "audio": "base64编码的音频数据",
        "format": "mp3",
        "size": 12345
    }
    """
    try:
        # 解析请求体
        body = await request.json()
        text = body.get('text', '')
        engine_name = body.get('engine')
        
        # 验证文本
        if not text:
            raise HTTPException(status_code=400, detail="text不能为空")
        
        if len(text) > 4096:
            raise HTTPException(status_code=400, detail="文本长度超过限制（最大4096字符）")
        
        # 获取引擎配置
        if engine_name is None:
            engine_name = config_manager.get_default_engine('tts')
        
        engine_config = config_manager.get_tts_config(engine_name)
        if engine_config is None:
            raise HTTPException(status_code=400, detail=f"引擎 {engine_name} 不存在或未配置")
        
        # 创建引擎实例
        tts_engine = TTSEngineFactory.create_engine(engine_name, engine_config.__dict__)
        if tts_engine is None:
            raise HTTPException(status_code=500, detail=f"无法创建TTS引擎 {engine_name}")
        
        # 执行语音合成
        result = await tts_engine.synthesize(text, **body)
        
        if 'error' in result:
            raise HTTPException(status_code=500, detail=result['error'])
        
        return {
            "success": True,
            "audio": result['audio'],
            "format": result['format'],
            "size": result['size'],
            "engine": engine_name
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器错误: {str(e)}")


@router.get("/engines")
async def list_engines():
    """
    获取可用的TTS引擎列表
    """
    engines = config_manager.get_available_engines('tts')
    default_engine = config_manager.get_default_engine('tts')
    
    return {
        "engines": engines,
        "default": default_engine
    }


@router.get("/engines/{engine_name}")
async def get_engine_info(engine_name: str):
    """
    获取特定引擎的配置信息（不包含敏感信息）
    """
    engine_config = config_manager.get_tts_config(engine_name)
    if engine_config is None:
        raise HTTPException(status_code=404, detail=f"引擎 {engine_name} 不存在")
    
    return {
        "name": engine_name,
        "type": engine_config.type,
        "enabled": engine_config.enabled,
        "priority": engine_config.priority,
        "voice": engine_config.voice,
        "has_api_key": bool(engine_config.api_key)
    }


@router.get("/voices/{engine_name}")
async def list_voices(engine_name: str):
    """
    获取特定引擎支持的声音列表
    """
    engine_config = config_manager.get_tts_config(engine_name)
    if engine_config is None:
        raise HTTPException(status_code=404, detail=f"引擎 {engine_name} 不存在")
    
    # 返回常见声音列表
    if engine_name == 'openai':
        voices = ['alloy', 'echo', 'fable', 'onyx', 'nova', 'shimmer']
    elif engine_name == 'edge':
        voices = [
            'zh-CN-XiaoxiaoNeural',
            'zh-CN-YunxiNeural',
            'zh-CN-YunyangNeural',
            'zh-CN-XiaoyiNeural',
            'zh-CN-YunjianNeural',
            'en-US-JennyNeural',
            'en-US-GuyNeural'
        ]
    else:
        voices = []
    
    return {
        "engine": engine_name,
        "voices": voices
    }
