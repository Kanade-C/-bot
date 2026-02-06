# QQ群AI机器人

基于 NoneBot2 + NapCatQQ + DeepSeek API 的QQ群AI机器人。

## 功能

- ✅ @机器人时，通过DeepSeek API生成智能回复

## 快速开始

### 1. 安装依赖

```powershell
cd E:\qq-bot
pip install -e .
```

### 2. 配置API Key

编辑 `.env` 文件，填入你的DeepSeek API Key：

```
DEEPSEEK_API_KEY=sk-你的API密钥
```

### 3. 安装并配置NapCatQQ

1. 下载 [NapCatQQ-Desktop](https://github.com/NapNeko/NapCatQQ-Desktop/releases)
2. 安装并启动
3. 扫码登录你的QQ小号
4. 在网络配置中添加 **反向WebSocket**:
   - 地址: `ws://127.0.0.1:8080/onebot/v11/ws`

### 4. 启动机器人

```powershell
cd E:\qq-bot
python bot.py
```

或使用nb-cli:

```powershell
nb run
```

### 5. 测试

在QQ群中@机器人发送消息，机器人会通过DeepSeek API回复。

## 项目结构

```
E:\qq-bot\
├── .env                      # 环境变量配置
├── pyproject.toml            # 项目配置
├── bot.py                    # 机器人入口
└── src/plugins/
    └── deepseek_chat/        # DeepSeek聊天插件
        ├── __init__.py
        └── config.py
```

## 后续扩展

- 多轮对话上下文
- 图片生成
- 管理员命令
- 关键词触发
