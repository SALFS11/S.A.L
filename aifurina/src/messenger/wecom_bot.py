"""
企业微信机器人 Webhook 发送模块

支持的消息类型:
- markdown: Markdown 格式消息
- text: 纯文本消息

企业微信 Markdown 支持的语法:
- 标题: # ~ ######
- 加粗: **text**
- 链接: [text](url)
- 引用: > text
- 字体颜色: <font color="info/comment/warning">text</font>
  仅支持 info（绿）、comment（灰）、warning（橙红）三种
"""

import logging
from typing import Optional

import requests

from config.settings import WECOM_WEBHOOK_URL, MAX_RETRIES, RETRY_DELAY

logger = logging.getLogger(__name__)


def send_markdown(content: str) -> bool:
    """
    发送 Markdown 格式消息到企业微信

    Args:
        content: Markdown 格式的消息内容（最大 4096 字节）

    Returns:
        True 表示发送成功

    Raises:
        ConnectionError: 网络错误或 API 返回错误
        ValueError: 消息内容超长
    """
    # 长度检查
    content_bytes = content.encode("utf-8")
    if len(content_bytes) > 4096:
        logger.warning(
            "消息过长 (%d bytes)，将截断到 4096 bytes", len(content_bytes)
        )
        # 按字节截断（避免截断多字节 UTF-8 字符）
        content = content_bytes[:4090].decode("utf-8", errors="ignore")
        content += "..."

    payload = {
        "msgtype": "markdown",
        "markdown": {
            "content": content,
        },
    }

    return _send_payload(payload)


def send_text(content: str) -> bool:
    """
    发送纯文本消息到企业微信

    Args:
        content: 文本消息内容

    Returns:
        True 表示发送成功
    """
    payload = {
        "msgtype": "text",
        "text": {
            "content": content,
        },
    }

    return _send_payload(payload)


def send_image(base64_data: str, md5_hash: str) -> bool:
    """
    发送图片消息（为未来扩展预留）

    Args:
        base64_data: 图片的 Base64 编码
        md5_hash: 图片的 MD5 值

    Returns:
        True 表示发送成功
    """
    payload = {
        "msgtype": "image",
        "image": {
            "base64": base64_data,
            "md5": md5_hash,
        },
    }

    return _send_payload(payload)


def _send_payload(payload: dict) -> bool:
    """
    发送 payload 到企业微信 Webhook，带重试机制

    Args:
        payload: 消息 payload

    Returns:
        True 表示发送成功

    Raises:
        ConnectionError: 发送失败（含重试）
    """
    last_error = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            logger.info("发送企业微信消息 (第 %d/%d 次)", attempt, MAX_RETRIES)
            resp = requests.post(
                WECOM_WEBHOOK_URL,
                json=payload,
                timeout=10,
            )
            resp.raise_for_status()
            result = resp.json()

            errcode = result.get("errcode", -1)
            if errcode == 0:
                logger.info("企业微信消息发送成功！")
                return True
            else:
                errmsg = result.get("errmsg", "未知错误")
                raise ValueError(f"企业微信 API 错误: errcode={errcode}, errmsg={errmsg}")

        except (requests.RequestException, ValueError) as e:
            last_error = e
            logger.warning("发送失败 (第 %d/%d 次): %s", attempt, MAX_RETRIES, e)
            if attempt < MAX_RETRIES:
                import time
                time.sleep(RETRY_DELAY * attempt)

    raise ConnectionError(f"企业微信消息发送失败，已重试 {MAX_RETRIES} 次: {last_error}")
