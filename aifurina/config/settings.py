"""
Furina 项目配置模块
从 .env 文件和环境变量中读取配置
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# 项目根目录
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# 加载 .env 文件
env_path = PROJECT_ROOT / "config" / ".env"
load_dotenv(env_path)


def _require(key: str) -> str:
    """读取必需的环境变量，如果不存在则抛出异常"""
    value = os.getenv(key)
    if not value:
        raise ValueError(
            f"缺少必需配置: {key}\n"
            f"请复制 config/.env.example 为 config/.env 并填入你的真实信息"
        )
    return value


def _optional(key: str, default: str = "") -> str:
    """读取可选的环境变量，支持默认值"""
    return os.getenv(key, default)


# ---- API 配置 ----
DEEPSEEK_API_KEY = _require("DEEPSEEK_API_KEY")
DEEPSEEK_BASE_URL = _optional("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
DEEPSEEK_MODEL = _optional("DEEPSEEK_MODEL", "deepseek-chat")

SENIVERSE_API_KEY = _require("SENIVERSE_API_KEY")
SENIVERSE_BASE_URL = _optional(
    "SENIVERSE_BASE_URL", "https://api.seniverse.com/v3"
)

WECOM_WEBHOOK_URL = _require("WECOM_WEBHOOK_URL")

# ---- 用户配置 ----
CITY = _optional("CITY", "北京")
SCHEDULE_TIME = _optional("SCHEDULE_TIME", "08:00")
PARTNER_NAME = _optional("PARTNER_NAME", "宝贝")
LOG_LEVEL = _optional("LOG_LEVEL", "INFO")

# ---- 路径配置 ----
LOG_DIR = PROJECT_ROOT / "logs"
CACHE_DIR = PROJECT_ROOT / "cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)


# ---- AI 生成参数 ----
AI_TEMPERATURE = float(_optional("AI_TEMPERATURE", "0.85"))
AI_MAX_TOKENS = int(_optional("AI_MAX_TOKENS", "600"))

# ---- 重试配置 ----
MAX_RETRIES = int(_optional("MAX_RETRIES", "3"))
RETRY_DELAY = int(_optional("RETRY_DELAY", "2"))
