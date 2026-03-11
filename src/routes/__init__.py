"""
API路由模块
"""
from .llm import router as llm_router
from .asr import router as asr_router
from .tts import router as tts_router

__all__ = ['llm_router', 'asr_router', 'tts_router']
