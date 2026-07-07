#!/usr/bin/env python3
"""
Furina AI 女友 — 每日早安消息机器人

用法:
    python src/main.py              # 启动调度器（每天定时发送）
    python src/main.py --now        # 立即发送一条早安消息
    python src/main.py --test       # 测试模式：仅获取天气和生成消息，不发送

环境准备:
    1. 复制 config/.env.example 为 config/.env
    2. 填入 DeepSeek API Key、和风天气 API Key、企业微信 Webhook URL
    3. pip install -r requirements.txt
"""

import argparse
import logging
import sys
from datetime import datetime
from pathlib import Path

# 确保项目根目录在 sys.path 中
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from config.settings import CITY, SCHEDULE_TIME, LOG_LEVEL, LOG_DIR
from src.weather.seniverse import get_current_weather
from src.message_builder import build_morning_message, format_today_date
from src.messenger.wecom_bot import send_markdown


# ============================================================
# 日志配置
# ============================================================

def setup_logging(level: str = "INFO") -> logging.Logger:
    """配置日志系统：同时输出到控制台和文件"""
    logger = logging.getLogger("furina")
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))

    # 日志格式
    fmt = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # 控制台输出
    console = logging.StreamHandler()
    console.setFormatter(fmt)
    logger.addHandler(console)

    # 文件输出
    log_file = LOG_DIR / f"furina_{datetime.now().strftime('%Y%m%d')}.log"
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setFormatter(fmt)
    logger.addHandler(file_handler)

    logger.info("日志系统初始化完成，日志文件: %s", log_file)
    return logger


logger = setup_logging(LOG_LEVEL)


# ============================================================
# 核心任务
# ============================================================

def run_daily_task() -> bool:
    """
    执行每日早安任务

    流程:
    1. 获取天气数据
    2. 生成早安消息
    3. 发送到企业微信

    Returns:
        True 表示任务成功完成
    """
    logger.info("=" * 50)
    logger.info("Furina 每日早安任务开始 — %s", format_today_date())
    logger.info("=" * 50)

    try:
        # 1. 获取天气
        logger.info("[1/3] 获取天气数据...")
        weather = get_current_weather(CITY)
        logger.info(
            "✓ 天气: %s %s°C 湿度%s%% %s%s级",
            weather.text, weather.temp, weather.humidity,
            weather.wind_dir, weather.wind_scale
        )

        # 2. 生成消息
        logger.info("[2/3] 生成早安消息...")
        message = build_morning_message(weather)
        logger.info("✓ 消息生成完成 (%d 字)", len(message))

        # 3. 发送到企业微信
        logger.info("[3/3] 发送到企业微信...")
        send_markdown(message)
        logger.info("✓ 发送成功！")

        logger.info("=" * 50)
        logger.info("今日任务圆满完成~ Furina 的早安已送达 💕")
        logger.info("=" * 50)
        return True

    except Exception as e:
        logger.error("❌ 任务执行失败: %s", e, exc_info=True)
        _send_error_notification(str(e))
        return False


def _send_error_notification(error_msg: str):
    """当任务失败时，尝试发送一条简单的错误通知"""
    try:
        from src.messenger.wecom_bot import send_text
        send_text(
            f"⚠️ Furina 早安消息发送失败\n"
            f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            f"原因: {error_msg[:200]}"
        )
    except Exception:
        pass  # 连通知都发不出去就算了


# ============================================================
# 手动测试模式
# ============================================================

def run_test():
    """测试模式：只获取天气和生成消息，打印到控制台"""
    logger.info("🧪 测试模式：仅获取天气和生成消息，不发送到微信")

    print("\n" + "=" * 50)
    print("  Furina 测试模式")
    print("=" * 50)

    # 天气
    print("\n[1/3] 获取天气数据...")
    try:
        weather = get_current_weather(CITY)
        print(f"  ✓ 城市: {weather.city}")
        print(f"  ✓ 天气: {weather.weather_emoji} {weather.text}")
        print(f"  ✓ 温度: {weather.temp}°C（体感 {weather.feels_like}°C）")
        print(f"  ✓ 湿度: {weather.humidity}%")
        print(f"  ✓ 风向: {weather.wind_dir}（{weather.wind_scale}级）")
        print(f"  ✓ 降水量: {weather.precip}mm")
        print(f"  ✓ 气压: {weather.pressure}hPa")
    except Exception as e:
        print(f"  ❌ 天气获取失败: {e}")
        return

    # 消息
    print("\n[2/3] 生成早安消息...")
    try:
        message = build_morning_message(weather)
        print(f"  ✓ 消息长度: {len(message)} 字")
        print("\n" + "-" * 40)
        print("  📩 Furina 的早安消息:")
        print("-" * 40)
        print(message)
        print("-" * 40)
    except Exception as e:
        print(f"  ❌ 消息生成失败: {e}")

    print("\n[3/3] 跳过发送（测试模式）")
    print("\n测试完成！消息看起来满意吗？(´｡• ᵕ •｡`) 💕")


# ============================================================
# 调度器模式
# ============================================================

def start_scheduler():
    """启动 APScheduler，每天定时执行"""
    from apscheduler.schedulers.blocking import BlockingScheduler
    from apscheduler.triggers.cron import CronTrigger

    hour, minute = SCHEDULE_TIME.split(":")
    trigger = CronTrigger(hour=int(hour), minute=int(minute))

    scheduler = BlockingScheduler(timezone="Asia/Shanghai")
    scheduler.add_job(
        run_daily_task,
        trigger=trigger,
        id="furina_morning",
        name="Furina 每日早安",
        max_instances=1,
    )

    logger.info(
        "⏰ Furina 调度器已启动，每天 %s 发送早安消息",
        SCHEDULE_TIME
    )
    logger.info("按 Ctrl+C 停止...")

    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("调度器已停止，Furina 暂时下线啦~ 明天见！")
        scheduler.shutdown()


# ============================================================
# 入口
# ============================================================

def main():
    parser = argparse.ArgumentParser(
        description="Furina AI 女友 — 每日早安消息机器人",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python src/main.py             启动定时调度器
  python src/main.py --now       立即发送一条早安消息
  python src/main.py --test      测试模式（不发送微信）
        """,
    )
    parser.add_argument(
        "--now", action="store_true",
        help="立即执行一次早安任务并发送到微信"
    )
    parser.add_argument(
        "--test", action="store_true",
        help="测试模式：获取天气和生成消息，不发送到微信"
    )
    args = parser.parse_args()

    if args.test:
        run_test()
    elif args.now:
        success = run_daily_task()
        sys.exit(0 if success else 1)
    else:
        # 先执行一次，确认配置正确
        logger.info("🚀 Furina 启动中，先执行一次测试确认配置...")
        if not run_daily_task():
            logger.error("首次测试失败，请检查配置后重试")
            sys.exit(1)
        start_scheduler()


if __name__ == "__main__":
    main()
