"""
测试企业微信 Webhook 发送模块
运行: python -m pytest tests/test_wecom.py -v
"""

import pytest
from unittest.mock import patch, MagicMock

from src.messenger.wecom_bot import send_markdown, send_text, _send_payload


class TestSendMarkdown:
    """测试 Markdown 消息发送"""

    @patch("src.messenger.wecom_bot._send_payload")
    def test_send_markdown_success(self, mock_send):
        mock_send.return_value = True
        result = send_markdown("# 早安\n今天天气不错！")
        assert result is True
        mock_send.assert_called_once()

    @patch("src.messenger.wecom_bot._send_payload")
    def test_send_markdown_long_message(self, mock_send):
        """测试超长消息截断"""
        mock_send.return_value = True
        long_content = "啊" * 5000  # 超出 4096 字节限制
        result = send_markdown(long_content)
        assert result is True

        # 验证截断后的内容长度
        call_content = mock_send.call_args[0][0]["markdown"]["content"]
        assert len(call_content.encode("utf-8")) <= 4096


class TestSendText:
    """测试纯文本发送"""

    @patch("src.messenger.wecom_bot._send_payload")
    def test_send_text_success(self, mock_send):
        mock_send.return_value = True
        result = send_text("测试消息")
        assert result is True


class TestSendPayload:
    """测试底层发送逻辑"""

    @patch("src.messenger.wecom_bot.requests.post")
    def test_send_payload_success(self, mock_post):
        mock_resp = MagicMock()
        mock_resp.json.return_value = {"errcode": 0, "errmsg": "ok"}
        mock_resp.raise_for_status.return_value = None
        mock_post.return_value = mock_resp

        result = _send_payload({"msgtype": "text", "text": {"content": "hi"}})
        assert result is True

    @patch("src.messenger.wecom_bot.requests.post")
    def test_send_payload_api_error(self, mock_post):
        mock_resp = MagicMock()
        mock_resp.json.return_value = {"errcode": 93000, "errmsg": "invalid key"}
        mock_resp.raise_for_status.return_value = None
        mock_post.return_value = mock_resp

        with pytest.raises(ConnectionError):
            _send_payload({"msgtype": "text", "text": {"content": "hi"}})

    @patch("src.messenger.wecom_bot.requests.post")
    def test_send_payload_retry(self, mock_post):
        """测试重试机制"""
        mock_post.side_effect = [
            ConnectionError("timeout"),
            MagicMock(json=lambda: {"errcode": 0, "errmsg": "ok"},
                       raise_for_status=lambda: None),
        ]

        result = _send_payload({"msgtype": "text", "text": {"content": "hi"}})
        assert result is True
        assert mock_post.call_count == 2
