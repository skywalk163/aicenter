"""
家庭智能中心 (Home Intelligence Center) - Setup配置
"""
from setuptools import setup, find_packages
from pathlib import Path

# 读取README文件
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding='utf-8')

# 读取requirements.txt
def read_requirements():
    requirements_file = this_directory / "requirements.txt"
    if requirements_file.exists():
        with open(requirements_file, 'r', encoding='utf-8') as f:
            return [line.strip() for line in f if line.strip() and not line.startswith('#')]
    return []

setup(
    name="home-intelligence-center",
    version="1.0.0",
    author="Home Intelligence Center Team",
    author_email="support@home-intelligence-center.com",
    description="统一的AI服务中继平台，支持LLM对话、语音识别（ASR）和语音合成（TTS）",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/home-intelligence-center",
    packages=find_packages(exclude=['tests', 'tests.*', 'examples', 'examples.*']),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=read_requirements(),
    extras_require={
        'dev': [
            'pytest>=7.0.0',
            'pytest-asyncio>=0.21.0',
            'pytest-cov>=4.0.0',
            'black>=23.0.0',
            'flake8>=6.0.0',
            'mypy>=1.0.0',
        ],
    },
    entry_points={
        'console_scripts': [
            'home-intelligence-center=src.cli:main',
        ],
    },
    include_package_data=True,
    package_data={
        '': ['config/*.yaml', 'config/*.yml'],
    },
    zip_safe=False,
    keywords="ai llm asr tts openai ollama baidu aliyun",
    project_urls={
        "Bug Reports": "https://github.com/yourusername/home-intelligence-center/issues",
        "Source": "https://github.com/yourusername/home-intelligence-center",
        "Documentation": "https://github.com/yourusername/home-intelligence-center/blob/main/README.md",
    },
)
