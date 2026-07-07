# Furina — AI 女友每日早安消息机器人 💕

每天早上 8:00，Furina 会通过企业微信给你发一条温暖的早安消息，包含当天的天气、温度、湿度和活动建议。

## ✨ 特性

- 🌤️ **天气播报** — 接入心知天气 API，自动获取你所在城市的实时天气
- 🤖 **AI 生成** — 基于 DeepSeek 大模型，每条消息都自然、温暖、不重样
- 💬 **企业微信推送** — 通过企业微信群机器人 Webhook 发送
- 🎭 **完整人设** — Furina 有稳定的性格设定，温柔独立又可爱
- 🛡️ **容错降级** — API 异常时自动重试 + 降级为模板消息 + 错误通知

## Furina 的性格

| 特质 | 描述 |
|------|------|
| 情绪稳定 | 不冷战、不翻旧账、坦诚表达 |
| 温柔独立 | 贴心但不依附，有自己的爱好和目标 |
| 真诚专一 | 边界感清晰，小事迁就，原则商量 |
| 偶尔可爱 | 会撒娇、有小脾气但懂得分寸 |

## 🚀 快速开始

### 1. 环境准备

- Python 3.9+
- 注册以下服务获取 API Key:

| 服务 | 用途 | 注册地址 |
|------|------|----------|
| DeepSeek | AI 对话生成 | https://platform.deepseek.com |
| 心知天气 | 天气数据 | https://www.seniverse.com |
| 企业微信 | 消息推送 | 企业微信管理后台 → 群机器人 |

### 2. 安装

```bash
# 双击运行
setup.bat
```

或手动执行:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy config\.env.example config\.env
```

### 3. 配置

编辑 `config\.env`，填入你的 API 密钥:

```env
DEEPSEEK_API_KEY=sk-your-key-here
SENIVERSE_API_KEY=your-key-here
WECOM_WEBHOOK_URL=https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=your-key-here
CITY=北京
SCHEDULE_TIME=08:00
PARTNER_NAME=宝贝
```

### 4. 测试

```bash
# 测试模式 — 只生成消息不发送到微信
python src\main.py --test

# 立即发送一条早安消息
python src\main.py --now
```

### 5. 设置定时任务

```bash
# 以管理员身份运行
install_task.bat
```

这会创建一个 Windows 定时任务，每天早上 8:00 自动执行。

## 📖 使用说明

```
用法:
  python src/main.py             启动定时调度器（保持运行）
  python src/main.py --now       立即发送一条早安消息
  python src/main.py --test      测试模式（仅生成消息预览）
```

**推荐方式**：用 `install_task.bat` 设置 Windows 定时任务，每天自动触发 `--now`。

## 🏗️ 项目结构

```
aifurina/
├── config/
│   ├── .env                  # API 密钥（需自己创建）
│   ├── .env.example          # 配置模板
│   └── settings.py           # 配置读取模块
├── src/
│   ├── main.py               # 入口 + 调度器
│   ├── weather/
│   │   └── seniverse.py      # 心知天气 API
│   ├── ai/
│   │   ├── deepseek_client.py # DeepSeek API
│   │   └── furina_prompt.py  # Furina 人设定义
│   ├── messenger/
│   │   └── wecom_bot.py      # 企业微信发送
│   └── message_builder.py    # 消息组装
├── tests/                    # 单元测试
├── logs/                     # 运行日志
├── requirements.txt
├── setup.bat                 # 一键安装
├── install_task.bat          # 安装定时任务
├── run.bat                   # 手动运行
└── README.md
```

## 🔧 故障排查

| 问题 | 解决方法 |
|------|----------|
| `缺少必需配置` | 检查 `config/.env` 是否已创建并填入真实 API Key |
| `未找到城市` | 修改 `CITY` 为心知天气支持的城市名 |
| `DeepSeek API 调用失败` | 检查 API Key 是否正确、账户是否有余额 |
| `企业微信发送失败` | 检查 Webhook URL，确认机器人未被移除 |
| `定时任务不执行` | 在 `taskschd.msc` 中查看任务状态，确认用户登录 |

## 📝 未来计划

- [ ] 双向聊天 — 通过 Node.js 服务器接收企业微信消息并回复
- [ ] 记忆系统 — 存储对话历史，Furina 能记住说过的话
- [ ] 午安/晚安推送 — 多个时段的关怀消息
- [ ] 情绪感知 — 根据你的回复调整语气
- [ ] Web 管理面板 — 可视化配置和聊天记录查看

---

Furina 会好好陪着你的~ (´｡• ᵕ •｡`) 💕
