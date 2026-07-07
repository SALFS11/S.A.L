"""
DeepSeek API 客户端
使用 OpenAI 兼容接口调用 DeepSeek 大模型
"""

import logging
from typing import Optional

from openai import OpenAI

from config.settings import (
    DEEPSEEK_API_KEY,
    DEEPSEEK_BASE_URL,
    DEEPSEEK_MODEL,
    AI_TEMPERATURE,
    AI_MAX_TOKENS,
    MAX_RETRIES,
    RETRY_DELAY,
)

logger = logging.getLogger(__name__)

# 初始化客户端
_client = OpenAI(
    api_key=DEEPSEEK_API_KEY,
    base_url=DEEPSEEK_BASE_URL,
)


def chat(
    system_prompt: str,
    user_message: str,
    temperature: float = AI_TEMPERATURE,
    max_tokens: int = AI_MAX_TOKENS,
) -> str:
    """
    调用 DeepSeek Chat API 生成回复

    Args:
        system_prompt: 系统提示词（定义角色和行为）
        user_message: 用户消息（天气数据、上下文等）
        temperature: 随机性（0-2），越高越有创造性
        max_tokens: 最大输出 token 数

    Returns:
        模型生成的文本回复
    """
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_message},
    ]

    last_error = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            logger.info(
                "调用 DeepSeek API (第 %d/%d 次): model=%s, temp=%.2f",
                attempt, MAX_RETRIES, DEEPSEEK_MODEL, temperature
            )

            response = _client.chat.completions.create(
                model=DEEPSEEK_MODEL,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )

            content = response.choices[0].message.content.strip()
            logger.info("DeepSeek 回复成功，长度: %d 字", len(content))
            return content

        except Exception as e:
            last_error = e
            logger.warning("DeepSeek API 调用失败 (第 %d/%d 次): %s", attempt, MAX_RETRIES, e)
            if attempt < MAX_RETRIES:
                import time
                time.sleep(RETRY_DELAY * attempt)

    raise ConnectionError(f"DeepSeek API 调用失败，已重试 {MAX_RETRIES} 次: {last_error}")


def chat_with_history(
    system_prompt: str,
    history: list[dict],
    user_message: str,
) -> str:
    """
    带对话历史的对话（为未来双向聊天预留）

    Args:
        system_prompt: 系统提示词
        history: 历史对话 [{"role": "user/assistant", "content": "..."}]
        user_message: 当前用户消息

    Returns:
        模型回复文本
    """
    messages = [{"role": "system", "content": system_prompt}]
    messages.extend(history)
    messages.append({"role": "user", "content": user_message})

    response = _client.chat.completions.create(
        model=DEEPSEEK_MODEL,
        messages=messages,
        temperature=AI_TEMPERATURE,
        max_tokens=AI_MAX_TOKENS,
    )

    return response.choices[0].message.content.strip()
