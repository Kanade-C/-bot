"""
趣味功能插件
包含：今日运势、戳一戳回复、早晚安、复读姬、点歌
"""

import random
import hashlib
from datetime import date
from collections import defaultdict

from nonebot import on_message, on_command, on_notice, logger
from nonebot.adapters.onebot.v11 import Bot, GroupMessageEvent, PokeNotifyEvent, Message
from nonebot.adapters.onebot.v11.message import MessageSegment

# ============ 帮助命令 ============
help_cmd = on_command("help", aliases={"帮助", "菜单"}, priority=1, block=True)

HELP_TEXT = """✨ 小羊机器人帮助 ✨

【AI对话】
  @我 + 消息 → 智能回复

【趣味功能】
  /运势 → 今日运势
  点歌 歌名 → 网易云音乐
  早安/晚安 → 温馨问候
  戳一戳我 → 害羞回复

【小游戏】
  /塔罗 → 塔罗占卜
  /谜语 → 猜谜语
  /cp @A @B → CP配对

【自动功能】
  复读3次 → 跟着复读
  
发送 /help 查看此帮助"""

@help_cmd.handle()
async def handle_help(event: GroupMessageEvent):
    """帮助命令"""
    await help_cmd.finish(HELP_TEXT)


# ============ 今日运势 ============
fortune = on_command("今日运势", aliases={"今日运势"}, priority=5, block=True)

FORTUNE_LIST = [
    ("大吉", "✨ 今天运气超级好！做什么都会顺利呢～"),
    ("吉", "🌸 今天运势不错哦，会有好事发生的～"),
    ("中吉", "🍀 平稳的一天，适合做计划中的事情～"),
    ("小吉", "🌼 小确幸会在不经意间出现哦～"),
    ("末吉", "🌾 虽然普通，但也是美好的一天呢～"),
    ("凶", "🌧️ 今天可能会有点小波折，注意保持好心情～"),
    ("大凶", "⛈️ 今天宜静不宜动，适合宅家休息～"),
]

@fortune.handle()
async def handle_fortune(bot: Bot, event: GroupMessageEvent):
    """今日运势 - 每人每天固定结果"""
    user_id = event.user_id
    today = date.today().isoformat()
    
    # 用用户ID和日期生成固定的随机数
    seed = int(hashlib.md5(f"{user_id}{today}".encode()).hexdigest(), 16)
    random.seed(seed)
    
    level, desc = random.choice(FORTUNE_LIST)
    luck_value = random.randint(1, 100)
    
    # 恢复随机状态
    random.seed()
    
    reply = f"🎴 今日运势：【{level}】\n💫 幸运指数：{luck_value}/100\n{desc}"
    await fortune.finish(MessageSegment.at(event.user_id) + "\n" + reply)


# ============ 戳一戳回复 ============
poke = on_notice(priority=5, block=False)

POKE_REPLIES = [
    "那个...请不要戳我啦...会害羞的呢 >_<",
    "嗯...？有什么事吗？",
    "诶...？这个...这样戳的话...（小声）",
    "那个...如果想和我说话的话...直接@我就好了呢...",
    "戳戳...这种感觉...有点痒痒的...",
    "啊...请温柔一点呢...",
    "这个...我不太习惯被这样戳...",
    "嗯？你也想被戳吗？（歪头）",
]

@poke.handle()
async def handle_poke(bot: Bot, event: PokeNotifyEvent):
    """戳一戳回复"""
    if event.target_id == event.self_id:
        reply = random.choice(POKE_REPLIES)
        await bot.send_group_msg(group_id=event.group_id, message=reply)


# ============ 早晚安 ============
# block=False，只有调用finish时才阻止后续
greet = on_message(priority=2, block=False)

MORNING_REPLIES = [
    "早安呢～愿今天的阳光能温暖到您的心...",
    "早上好...新的一天开始了，请好好珍惜哦...",
    "早安～这个...祝您今天也能遇到美好的事物呢...",
    "早...早安...（揉眼睛）今天也请多关照了...",
]

NIGHT_REPLIES = [
    "晚安呢...愿您今晚有个好梦...",
    "晚安...今天辛苦了，好好休息吧...",
    "那个...晚安...月光会守护您的睡眠的...",
    "嗯...晚安...明天见呢...",
]

@greet.handle()
async def handle_greet(event: GroupMessageEvent):
    """早晚安回复 - 只匹配纯文本的早晚安"""
    text = event.get_plaintext().strip()
    
    if text in ["早安", "早上好", "早", "おはよう"]:
        reply = random.choice(MORNING_REPLIES)
        await greet.finish(MessageSegment.at(event.user_id) + " " + reply)
    elif text in ["晚安", "晚上好", "おやすみ"]:
        reply = random.choice(NIGHT_REPLIES)
        await greet.finish(MessageSegment.at(event.user_id) + " " + reply)
    # 不匹配时不调用finish，让消息继续传递给其他处理器


# ============ 复读姬 ============
# 记录每个群的消息历史（内存占用极小，每群最多5条短消息）
group_msg_history: dict[int, list[str]] = defaultdict(list)

repeater = on_message(priority=99, block=False)

@repeater.handle()
async def handle_repeat(bot: Bot, event: GroupMessageEvent):
    """复读姬 - 检测到连续3次相同消息后复读"""
    group_id = event.group_id
    text = event.get_plaintext().strip()
    
    if not text or len(text) > 50:  # 忽略空消息和过长消息
        return
    
    history = group_msg_history[group_id]
    history.append(text)
    
    # 只保留最近5条（自动清理旧消息）
    if len(history) > 5:
        history.pop(0)
    
    # 检查最近3条是否相同
    if len(history) >= 3 and history[-1] == history[-2] == history[-3]:
        # 检查机器人是否已经复读过
        if len(history) >= 4 and history[-4] == text:
            return  # 已经复读过了
        
        # 清空历史防止重复触发
        group_msg_history[group_id] = []
        await bot.send(event, text)


def clear_msg_history():
    """定时清理消息历史（可选，手动调用或配合定时任务）"""
    global group_msg_history
    group_msg_history.clear()
    logger.info("已清理消息历史缓存")


# ============ 点歌 ============
import httpx
from nonebot.params import CommandArg
from nonebot.exception import FinishedException

music = on_command("点歌", priority=3, block=True, force_whitespace=True)

@music.handle()
async def handle_music(bot: Bot, event: GroupMessageEvent, args: Message = CommandArg()):
    """点歌功能 - 使用网易云音乐"""
    # 正确获取命令参数（歌名）
    song_name = args.extract_plain_text().strip()
    
    if not song_name:
        await music.finish("那个...请输入歌名呢，例如：/点歌 晴天")
    
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            # 网易云音乐搜索API
            url = "https://music.163.com/api/search/get"
            params = {
                "s": song_name,
                "type": 1,
                "limit": 1,
                "offset": 0
            }
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Referer": "https://music.163.com/"
            }
            
            resp = await client.post(url, data=params, headers=headers)
            data = resp.json()
            
            if data.get("code") == 200 and data.get("result", {}).get("songs"):
                song = data["result"]["songs"][0]
                song_id = song["id"]
                song_title = song["name"]
                artist = song["artists"][0]["name"] if song.get("artists") else "未知"
                
                # 发送文本链接（兼容性最好）
                reply = f"🎵 为您找到：{song_title} - {artist}\n🔗 https://music.163.com/song?id={song_id}"
                await music.finish(reply)
            else:
                await music.finish(f"那个...没有找到「{song_name}」这首歌呢...")
                
    except FinishedException:
        raise
    except Exception as e:
        logger.error(f"点歌失败: {e}")
        await music.finish("抱歉...点歌功能暂时出了点问题...")
