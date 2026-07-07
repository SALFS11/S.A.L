"""
心知天气（Seniverse）API 封装
- 直接用城市名查询实时天气，无需 city ID
- 免费版: 每天 400 次请求
- 文档: https://docs.seniverse.com/
"""

import logging
from dataclasses import dataclass
from typing import Optional

import requests

from config.settings import (
    SENIVERSE_API_KEY,
    SENIVERSE_BASE_URL,
    MAX_RETRIES,
    RETRY_DELAY,
)

logger = logging.getLogger(__name__)


# ---- 数据模型 ----

@dataclass
class WeatherData:
    """封装天气数据"""
    city: str
    temp: str              # 当前温度 (°C)
    feels_like: str        # 体感温度 (°C)
    humidity: str          # 湿度 (%)
    text: str              # 天气状况（晴、多云、雨等）
    wind_dir: str          # 风向
    wind_scale: str        # 风力等级
    icon: str              # 天气图标代码（心知天气 code）
    precip: str            # 降水量 (mm) — 心知免费版 now 接口无此字段，预留
    pressure: str          # 气压 (hPa)
    vis: str               # 能见度 (km)

    # 生活建议（由 AI 生成）
    suggestion: Optional[str] = None

    @property
    def weather_emoji(self) -> str:
        """根据天气文字描述返回对应 emoji"""
        text = self.text

        # 雨
        if any(kw in text for kw in ["暴雨", "大雨", "中雨", "小雨", "阵雨", "雷阵雨", "冻雨", "毛毛雨"]):
            if "雷" in text:
                return "⛈️"
            if "暴雨" in text or "大雨" in text:
                return "🌧️"
            return "🌦️"

        # 雪
        if any(kw in text for kw in ["暴雪", "大雪", "中雪", "小雪", "阵雪", "雨夹雪"]):
            return "❄️"

        # 多云/阴
        if "多云" in text:
            return "⛅"
        if "阴" in text:
            return "☁️"

        # 晴
        if "晴" in text:
            return "☀️"

        # 雾/霾
        if any(kw in text for kw in ["雾", "霾"]):
            return "🌫️"

        # 沙尘
        if any(kw in text for kw in ["沙", "尘"]):
            return "💨"

        # 风
        if "风" in text:
            return "💨"

        return "🌈"


# ---- 心知天气天气代码 → 描述映射（备用） ----

SENIVERSE_CODE_MAP = {
    "0":  "晴",
    "1":  "晴",
    "2":  "晴",
    "3":  "晴",
    "4":  "多云",
    "5":  "晴间多云",
    "6":  "晴间多云",
    "7":  "晴间多云",
    "8":  "晴间多云",
    "9":  "阴",
    "10": "阵雨",
    "11": "雷阵雨",
    "12": "雷阵雨伴有冰雹",
    "13": "小雨",
    "14": "中雨",
    "15": "大雨",
    "16": "暴雨",
    "17": "大暴雨",
    "18": "特大暴雨",
    "19": "冻雨",
    "20": "雨夹雪",
    "21": "阵雪",
    "22": "小雪",
    "23": "中雪",
    "24": "大雪",
    "25": "暴雪",
    "26": "浮尘",
    "27": "扬沙",
    "28": "沙尘暴",
    "29": "强沙尘暴",
    "30": "雾",
    "31": "霾",
    "32": "风",
    "33": "大风",
    "34": "飓风",
    "35": "热带风暴",
    "36": "龙卷风",
    "99": "未知",
}


# ---- 核心函数 ----

def _retry_request(url: str, params: dict, timeout: int = 10) -> dict:
    """带重试的 HTTP 请求"""
    last_error = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            resp = requests.get(url, params=params, timeout=timeout)
            resp.raise_for_status()
            data = resp.json()

            # 心知天气业务错误检查
            if "status_code" in data:
                status = data["status_code"]
                if status == "AP010010":
                    raise ValueError("API Key 无效，请检查心知天气 API Key")
                elif status != "AP010000":
                    raise ValueError(f"心知天气 API 错误: {data.get('status', status)}")

            return data

        except (requests.RequestException, ValueError) as e:
            last_error = e
            logger.warning("请求失败 (第 %d/%d 次): %s", attempt, MAX_RETRIES, e)
            if attempt < MAX_RETRIES:
                import time
                time.sleep(RETRY_DELAY * attempt)

    raise ConnectionError(f"请求失败，已重试 {MAX_RETRIES} 次: {last_error}")


def get_current_weather(city_name: str) -> WeatherData:
    """
    获取指定城市的实时天气

    心知天气直接用城市名查询，无需 city ID 查找。

    Args:
        city_name: 城市名称（如 "北京"、"上海"、"长沙"）
                   支持中文名、拼音、英文名

    Returns:
        WeatherData 包含温度、湿度、天气状况等信息
    """
    logger.info("获取天气数据: %s", city_name)

    data = _retry_request(
        f"{SENIVERSE_BASE_URL}/weather/now.json",
        params={
            "key": SENIVERSE_API_KEY,
            "location": city_name,
            "language": "zh-Hans",
            "unit": "c",
        }
    )

    # 解析响应
    results = data.get("results", [])
    if not results:
        raise ValueError(f"心知天气未返回 {city_name} 的数据")

    result = results[0]
    location = result.get("location", {})
    now = result.get("now", {})

    # 心知天气返回的字段:
    #   text, code, temperature, feels_like, humidity,
    #   wind_direction, wind_scale, pressure, visibility
    weather = WeatherData(
        city=location.get("name", city_name),
        temp=now.get("temperature", "--"),
        feels_like=now.get("feels_like", "--"),
        humidity=now.get("humidity", "--"),
        text=now.get("text", "未知"),
        wind_dir=now.get("wind_direction", "--"),
        wind_scale=now.get("wind_scale", "--"),
        icon=now.get("code", "99"),
        precip="--",       # 心知免费版 now 接口不含降水量
        pressure=now.get("pressure", "--"),
        vis=now.get("visibility", "--"),
    )

    logger.info(
        "天气获取成功: %s, %s°C (体感%s°C), 湿度%s%%, %s %s级",
        weather.text, weather.temp, weather.feels_like,
        weather.humidity, weather.wind_dir, weather.wind_scale
    )

    return weather
