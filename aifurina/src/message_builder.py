"""
消息组装模块
- 接收天气数据
- 构建 AI Prompt
- 生成最终的早安消息（优先 AI 生成，失败时降级为模板消息）
"""

import logging
from datetime import date

from src.weather.seniverse import WeatherData
from src.ai.deepseek_client import chat
from src.ai.furina_prompt import (
    build_user_prompt,
    format_weather_for_prompt,
    build_fallback_message,
)

logger = logging.getLogger(__name__)


def build_morning_message(weather: WeatherData) -> str:
    """
    根据天气数据生成早安消息

    流程:
    1. 将天气数据格式化为自然语言
    2. 构建包含人设和天气的 System Prompt
    3. 调用 DeepSeek 生成消息
    4. 如果 AI 调用失败，使用降级模板

    Args:
        weather: WeatherData 对象

    Returns:
        Forkdown 格式的早安消息文本
    """
    # Step 1: 格式化天气信息
    weather_info = format_weather_for_prompt(
        city=weather.city,
        temp=weather.temp,
        feels_like=weather.feels_like,
        humidity=weather.humidity,
        text=weather.text,
        wind_dir=weather.wind_dir,
        wind_scale=weather.wind_scale,
        emoji=weather.weather_emoji,
    )

    # Step 2: 构建完整的 user prompt
    prompt = build_user_prompt(weather_text=weather_info)

    # Step 3: 尝试 AI 生成
    try:
        logger.info("开始生成早安消息...")
        message = chat(
            system_prompt=prompt,
            user_message="请写一条早安消息发给男朋友。不要加前缀，直接以第一人称开始。",
        )
        logger.info("AI 消息生成成功 (%d 字)", len(message))
        return message

    except Exception as e:
        logger.error("AI 消息生成失败，使用降级模板: %s", e)
        return build_fallback_message(
            city=weather.city,
            temp=weather.temp,
            humidity=weather.humidity,
            weather_text=weather.text,
        )


def format_today_date() -> str:
    """获取今日日期中文描述"""
    today = date.today()
    weekdays = ["一", "二", "三", "四", "五", "六", "日"]
    return f"{today.year}年{today.month}月{today.day}日 星期{weekdays[today.weekday()]}"
