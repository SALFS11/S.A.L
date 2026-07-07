"""
测试 DeepSeek API 模块和 Prompt 构建
运行: python -m pytest tests/test_deepseek.py -v
"""

import pytest
from unittest.mock import patch, MagicMock

from src.ai.furina_prompt import (
    build_user_prompt,
    format_weather_for_prompt,
    build_fallback_message,
    _weekday_cn,
)


class TestWeekdayCn:
    """测试星期转换"""

    def test_weekday_cn(self):
        assert _weekday_cn(0) == "一"
        assert _weekday_cn(6) == "日"
        assert _weekday_cn(3) == "四"


class TestFormatWeatherForPrompt:
    """测试天气信息格式化"""

    def test_format_weather(self):
        result = format_weather_for_prompt(
            city="北京",
            temp="25",
            feels_like="23",
            humidity="60",
            text="晴",
            wind_dir="北风",
            wind_scale="3",
            emoji="☀️",
        )
        assert "北京" in result
        assert "25°C" in result
        assert "60%" in result
        assert "晴" in result
        assert "北风" in result
        assert "☀️" in result


class TestBuildUserPrompt:
    """测试 Prompt 构建"""

    def test_build_prompt_contains_weather(self):
        weather_info = "城市: 杭州\n天气: 🌧️ 小雨\n温度: 18°C"
        prompt = build_user_prompt(weather_info, partner_name="亲爱的")

        # 验证 prompt 包含关键信息
        assert "芙宁娜" in prompt
        assert "亲爱的" in prompt
        assert "杭州" in prompt
        assert "18°C" in prompt
        # 验证包含日期
        assert "年" in prompt
        assert "月" in prompt
        assert "日" in prompt
        assert "星期" in prompt


class TestFallbackMessage:
    """测试降级消息生成"""

    def test_fallback_message(self):
        msg = build_fallback_message(
            city="深圳",
            temp="30",
            humidity="70",
            weather_text="晴",
            partner_name="宝贝",
        )
        assert "早安" in msg
        assert "宝贝" in msg
        assert "深圳" in msg
        assert "30°C" in msg
        assert "70%" in msg
        assert "💕" in msg

    def test_fallback_message_rain(self):
        msg = build_fallback_message(
            city="广州",
            temp="22",
            humidity="90",
            weather_text="大雨",
            partner_name="某人",
        )
        assert "雨伞" in msg


class TestDeepSeekClient:
    """测试 DeepSeek 客户端"""

    @patch("src.ai.deepseek_client._client.chat.completions.create")
    def test_chat_success(self, mock_create):
        """测试成功调用"""
        mock_choice = MagicMock()
        mock_choice.message.content = "早安，宝贝~ 今天天气真好！"
        mock_create.return_value.choices = [mock_choice]

        from src.ai.deepseek_client import chat

        result = chat(
            system_prompt="你是一个AI女友",
            user_message="今天天气晴",
        )

        assert "早安" in result
        mock_create.assert_called_once()

    @patch("src.ai.deepseek_client._client.chat.completions.create")
    def test_chat_retry_then_succeed(self, mock_create):
        """测试重试后成功"""
        mock_create.side_effect = [
            Exception("网络超时"),
            MagicMock(choices=[MagicMock(message=MagicMock(content="重试后成功了"))]),
        ]

        from src.ai.deepseek_client import chat

        result = chat(
            system_prompt="test",
            user_message="test",
        )

        assert "重试后成功" in result
        assert mock_create.call_count == 2
