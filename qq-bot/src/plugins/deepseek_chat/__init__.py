"""
DeepSeek 聊天插件
功能：当用户@机器人时，调用DeepSeek API生成回复
"""

from nonebot import get_plugin_config, on_message, logger
from nonebot.adapters.onebot.v11 import Bot, GroupMessageEvent, Message
from nonebot.adapters.onebot.v11.message import MessageSegment
from nonebot.exception import FinishedException
from nonebot.rule import to_me
from openai import AsyncOpenAI

from .config import Config

# 获取插件配置
plugin_config = get_plugin_config(Config)

# 初始化OpenAI客户端（DeepSeek兼容OpenAI API格式）
client = AsyncOpenAI(
    api_key=plugin_config.deepseek_api_key,
    base_url=plugin_config.deepseek_base_url,
)

# ============ 关键词自动回复 ============
keyword_reply = on_message(priority=1, block=False)

@keyword_reply.handle()
async def handle_keyword(bot: Bot, event: GroupMessageEvent):
    """检测关键词并自动回复"""
    text = event.get_plaintext()
    
    # 检测"羊宫妃那"关键词
    if "羊宫妃那" in text:
        await bot.send(event, "ygfnnb")

# ============ @机器人AI回复 ============
# 创建消息处理器，手动检查是否@机器人
deepseek_chat = on_message(priority=5, block=False)


@deepseek_chat.handle()
async def handle_chat(bot: Bot, event: GroupMessageEvent):
    """处理@机器人的消息"""
    
    # 检查是否@了机器人
    if not event.is_tome():
        return
    
    # 获取纯文本消息内容（去除@部分）
    user_message = event.get_plaintext().strip()
    
    # 如果是命令则跳过，让命令处理器处理
    if user_message.startswith("/"):
        return
    
    # 如果是早晚安则跳过
    if user_message in ["早安", "早上好", "早", "おはよう", "晚安", "晚上好", "おやすみ"]:
        return
    
    if not user_message:
        await deepseek_chat.finish("你想问什么呢？请@我并输入你的问题~")
    
    # 检查API Key是否配置
    if not plugin_config.deepseek_api_key or plugin_config.deepseek_api_key == "sk-your-api-key-here":
        await deepseek_chat.finish("⚠️ DeepSeek API Key 未配置，请在 .env 文件中设置 DEEPSEEK_API_KEY")
    
    try:
        logger.info(f"用户 {event.user_id} 发送消息: {user_message}")
        
        # 使用默认系统提示
        system_prompt = plugin_config.deepseek_system_prompt
        
        # 调用DeepSeek API
        response = await client.chat.completions.create(
            model=plugin_config.deepseek_model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ],
            max_tokens=plugin_config.deepseek_max_tokens,
            temperature=0.7,
        )
        
        # 获取回复内容
        reply_content = response.choices[0].message.content
        
        logger.info(f"DeepSeek 回复: {reply_content[:100]}...")
        
        # 发送回复（@发送者）
        await deepseek_chat.finish(
            MessageSegment.at(event.user_id) + " " + reply_content
        )
        
    except FinishedException:
        raise
    except Exception as e:
        logger.error(f"调用DeepSeek API失败: {e}")
        await deepseek_chat.finish(f"❌ 抱歉，AI回复出错了: {str(e)[:100]}")
