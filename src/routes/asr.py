"""
ASR API路由
"""
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from typing import Optional
import io

from ..utils import config_manager
from ..engines import ASREngineFactory

router = APIRouter(prefix="/asr", tags=["ASR"])


@router.post("/transcribe")
async def transcribe(
    audio: UploadFile = File(..., description="音频文件"),
    engine: Optional[str] = Form(None, description="使用的引擎"),
    language: Optional[str] = Form(None, description="语言代码")
):
    """
    语音识别接口
    
    参数:
    - audio: 音频文件 (支持wav, mp3等格式)
    - engine: 使用的引擎名称 (可选，默认使用配置的默认引擎)
    - language: 语言代码 (可选，如 'zh-CN', 'en')
    
    返回:
    {
        "success": true,
        "text": "识别的文字",
        "engine": "使用的引擎",
        "language": "语言"
    }
    """
    try:
        # 读取音频数据
        audio_data = await audio.read()
        if not audio_data:
            raise HTTPException(status_code=400, detail="音频数据为空")
        
        # 获取引擎配置
        if engine is None:
            engine = config_manager.get_default_engine('asr')
        
        engine_config = config_manager.get_asr_config(engine)
        if engine_config is None:
            raise HTTPException(status_code=400, detail=f"引擎 {engine} 不存在或未配置")
        
        # 创建引擎实例
        asr_engine = ASREngineFactory.create_engine(engine, engine_config.__dict__)
        if asr_engine is None:
            raise HTTPException(status_code=500, detail=f"无法创建ASR引擎 {engine}")
        
        # 构建参数
        params = {}
        if language:
            params['language'] = language
        
        # 执行语音识别
        result = await asr_engine.transcribe(audio_data, **params)
        
        if 'error' in result:
            raise HTTPException(status_code=500, detail=result['error'])
        
        return {
            "success": True,
            "text": result['text'],
            "engine": engine,
            "language": result.get('language', engine_config.language),
            "raw": result.get('raw', {})
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器错误: {str(e)}")


@router.get("/engines")
async def list_engines():
    """
    获取可用的ASR引擎列表
    """
    engines = config_manager.get_available_engines('asr')
    default_engine = config_manager.get_default_engine('asr')
    
    return {
        "engines": engines,
        "default": default_engine
    }


@router.get("/engines/{engine_name}")
async def get_engine_info(engine_name: str):
    """
    获取特定引擎的配置信息（不包含敏感信息）
    """
    engine_config = config_manager.get_asr_config(engine_name)
    if engine_config is None:
        raise HTTPException(status_code=404, detail=f"引擎 {engine_name} 不存在")
    
    return {
        "name": engine_name,
        "type": engine_config.type,
        "enabled": engine_config.enabled,
        "priority": engine_config.priority,
        "language": engine_config.language,
        "has_api_key": bool(engine_config.api_key)
    }
