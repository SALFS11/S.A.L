"""
测试心知天气 API 模块
运行: python -m pytest tests/test_weather.py -v
"""

import pytest
from unittest.mock import patch, MagicMock

from src.weather.seniverse import WeatherData, get_current_weather


class TestWeatherData:
    """测试 WeatherData 数据类"""

    def test_weather_emoji_sunny(self):
        w = WeatherData(
            city="北京", temp="25", feels_like="23", humidity="60",
            text="晴", wind_dir="北", wind_scale="3",
            icon="0", precip="--", pressure="1010", vis="10"
        )
        assert w.weather_emoji == "☀️"

    def test_weather_emoji_cloudy(self):
        w = WeatherData(
            city="上海", temp="22", feels_like="20", humidity="70",
            text="多云", wind_dir="东", wind_scale="2",
            icon="4", precip="--", pressure="1012", vis="8"
        )
        assert w.weather_emoji == "⛅"

    def test_weather_emoji_rain(self):
        w = WeatherData(
            city="广州", temp="18", feels_like="16", humidity="90",
            text="小雨", wind_dir="南", wind_scale="2",
            icon="13", precip="--", pressure="1008", vis="5"
        )
        assert w.weather_emoji == "🌦️"

    def test_weather_emoji_thunderstorm(self):
        w = WeatherData(
            city="深圳", temp="28", feels_like="30", humidity="85",
            text="雷阵雨", wind_dir="西南", wind_scale="4",
            icon="11", precip="--", pressure="1005", vis="3"
        )
        assert w.weather_emoji == "⛈️"

    def test_weather_emoji_snow(self):
        w = WeatherData(
            city="哈尔滨", temp="-10", feels_like="-15", humidity="50",
            text="小雪", wind_dir="西北", wind_scale="4",
            icon="22", precip="--", pressure="1020", vis="10"
        )
        assert w.weather_emoji == "❄️"

    def test_weather_emoji_unknown(self):
        w = WeatherData(
            city="未知", temp="0", feels_like="0", humidity="0",
            text="未知", wind_dir="无", wind_scale="0",
            icon="99", precip="--", pressure="0", vis="0"
        )
        assert w.weather_emoji == "🌈"


class TestGetCurrentWeather:
    """测试实时天气获取"""

    @patch("src.weather.seniverse.requests.get")
    def test_get_current_weather_success(self, mock_get):
        """测试成功获取天气"""
        mock_resp = MagicMock()
        mock_resp.json.return_value = {
            "results": [{
                "location": {
                    "id": "WTW3SJ5NWY2S",
                    "name": "益阳",
                    "country": "CN",
                    "path": "益阳,益阳,湖南,中国",
                    "timezone": "Asia/Shanghai",
                    "timezone_offset": "+08:00"
                },
                "now": {
                    "text": "多云",
                    "code": "4",
                    "temperature": "26",
                    "feels_like": "24",
                    "humidity": "65",
                    "wind_direction": "北",
                    "wind_scale": "2",
                    "pressure": "1012",
                    "visibility": "15"
                },
                "last_update": "2025-06-07T08:00:00+08:00"
            }]
        }
        mock_resp.raise_for_status.return_value = None
        mock_get.return_value = mock_resp

        weather = get_current_weather("益阳")

        assert weather.city == "益阳"
        assert weather.temp == "26"
        assert weather.feels_like == "24"
        assert weather.humidity == "65"
        assert weather.text == "多云"
        assert weather.wind_dir == "北"
        assert weather.wind_scale == "2"
        assert weather.weather_emoji == "⛅"

    @patch("src.weather.seniverse.requests.get")
    def test_get_current_weather_empty_result(self, mock_get):
        """测试空结果"""
        mock_resp = MagicMock()
        mock_resp.json.return_value = {"results": []}
        mock_resp.raise_for_status.return_value = None
        mock_get.return_value = mock_resp

        with pytest.raises(ValueError, match="未返回"):
            get_current_weather("不存在的城市")

    @patch("src.weather.seniverse.requests.get")
    def test_get_current_weather_api_error(self, mock_get):
        """测试 API Key 无效"""
        mock_resp = MagicMock()
        mock_resp.json.return_value = {
            "status_code": "AP010010",
            "status": "Invalid API key"
        }
        mock_resp.raise_for_status.return_value = None
        mock_get.return_value = mock_resp

        with pytest.raises(ValueError, match="API Key 无效"):
            get_current_weather("北京")

    @patch("src.weather.seniverse.requests.get")
    def test_get_current_weather_retry(self, mock_get):
        """测试重试机制"""
        mock_get.side_effect = [
            ConnectionError("timeout"),
            MagicMock(
                json=lambda: {
                    "results": [{
                        "location": {"id": "1", "name": "北京", "country": "CN",
                                      "path": "北京,中国", "timezone": "Asia/Shanghai",
                                      "timezone_offset": "+08:00"},
                        "now": {"text": "晴", "code": "0", "temperature": "25",
                                "feels_like": "23", "humidity": "55",
                                "wind_direction": "南", "wind_scale": "2",
                                "pressure": "1010", "visibility": "20"},
                        "last_update": "2025-06-07T08:00:00+08:00"
                    }]
                },
                raise_for_status=lambda: None
            ),
        ]

        weather = get_current_weather("北京")
        assert weather.text == "晴"
        assert mock_get.call_count == 2
