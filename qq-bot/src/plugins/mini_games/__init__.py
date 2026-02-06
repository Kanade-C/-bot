"""
小游戏插件
包含：塔罗牌、猜谜语、CP配对
"""

import random
import hashlib
from datetime import date

from nonebot import on_command, logger
from nonebot.adapters.onebot.v11 import Bot, GroupMessageEvent, Message
from nonebot.adapters.onebot.v11.message import MessageSegment
from nonebot.params import CommandArg

# ============ 塔罗牌 ============
tarot = on_command("塔罗", aliases={"塔罗牌", "抽塔罗"}, priority=5, block=True)

TAROT_CARDS = [
    ("愚者", "新的开始、冒险、天真", "那个...这张牌代表着纯真的开始呢...也许是时候踏上新的旅程了..."),
    ("魔术师", "创造力、技能、行动", "魔术师象征着无限的可能性...您拥有实现目标的能力哦..."),
    ("女祭司", "直觉、神秘、智慧", "女祭司提醒您倾听内心的声音...答案就在心中呢..."),
    ("女皇", "丰饶、母性、美丽", "女皇带来温暖与滋养...这是收获的时刻..."),
    ("皇帝", "权威、秩序、稳定", "皇帝代表着坚定的意志...建立秩序会带来成功..."),
    ("教皇", "传统、信仰、指引", "教皇建议您寻求智慧的指引...传统中蕴含着力量..."),
    ("恋人", "爱情、选择、结合", "恋人牌出现了...重要的选择即将到来呢..."),
    ("战车", "胜利、意志、前进", "战车象征着克服困难的决心...勇往直前吧..."),
    ("力量", "勇气、耐心、温柔", "真正的力量来自内心的温柔...您比想象中更强大..."),
    ("隐者", "内省、孤独、智慧", "隐者建议您暂时独处...在安静中寻找答案..."),
    ("命运之轮", "转变、机遇、循环", "命运之轮在转动...变化即将到来..."),
    ("正义", "公平、真相、平衡", "正义要求诚实与平衡...真相终将显现..."),
    ("倒吊人", "牺牲、等待、新视角", "换个角度看问题...等待也是一种智慧..."),
    ("死神", "结束、转变、重生", "不要害怕...结束意味着新的开始..."),
    ("节制", "平衡、调和、耐心", "节制提醒您保持平衡...中庸之道最为重要..."),
    ("恶魔", "束缚、诱惑、执念", "那个...请注意内心的执念...解脱需要勇气..."),
    ("塔", "突变、破坏、启示", "塔代表着突如其来的变化...但这也是重建的机会..."),
    ("星星", "希望、灵感、宁静", "星星带来希望之光...美好的未来在等待着您..."),
    ("月亮", "幻觉、不安、潜意识", "月亮提醒您警惕幻象...相信直觉但保持清醒..."),
    ("太阳", "成功、喜悦、活力", "太阳带来温暖与成功...这是充满喜悦的时刻..."),
    ("审判", "觉醒、重生、召唤", "审判号角响起...是时候做出重要决定了..."),
    ("世界", "完成、成就、圆满", "世界牌代表圆满...您已经完成了重要的旅程...")
]

@tarot.handle()
async def handle_tarot(event: GroupMessageEvent):
    """塔罗占卜"""
    # 每人每天固定结果
    user_id = event.user_id
    today = date.today().isoformat()
    seed = int(hashlib.md5(f"{user_id}{today}tarot".encode()).hexdigest(), 16)
    random.seed(seed)
    
    card_name, keywords, interpretation = random.choice(TAROT_CARDS)
    
    # 正位/逆位
    is_upright = random.choice([True, False])
    position = "正位" if is_upright else "逆位"
    
    random.seed()  # 恢复随机状态
    
    reply = f"🔮 塔罗占卜\n\n"
    reply += f"✨ 【{card_name}】- {position}\n"
    reply += f"🔑 关键词：{keywords}\n\n"
    reply += f"💫 {interpretation}"
    
    await tarot.finish(MessageSegment.at(event.user_id) + "\n" + reply)


# ============ 猜谜语 ============
riddle = on_command("谜语", aliases={"猜谜", "出谜语"}, priority=5, block=True)

RIDDLES = [
    ("什么东西越洗越脏？", "水"),
    ("什么门永远关不上？", "球门"),
    ("什么书谁也没见过？", "天书"),
    ("什么车寸步难行？", "风车"),
    ("什么蛋打不烂，煮不熟，更不能吃？", "考试得的零蛋"),
    ("什么东西有头无脚？", "砖头"),
    ("什么东西晚上才生出尾巴？", "流星"),
    ("什么帽不能戴？", "螺帽"),
    ("什么书买不到？", "遗书"),
    ("大象的左耳朵像什么？", "右耳朵"),
    ("什么水永远用不完？", "泪水"),
    ("什么东西愈生气，它便愈大？", "脾气"),
    ("一年四季都盛开的花是什么花？", "塑料花"),
    ("什么英文字母最多人喜欢听？", "CD"),
    ("什么东西天气越热，它爬的越高？", "温度计"),
    ("什么动物的屁股杀伤力最强？", "臭鼬"),
    ("什么照片看不出照的是谁？", "X光片"),
    ("什么东西比乌鸦更讨厌？", "乌鸦嘴"),
    ("什么东西人们都不喜欢吃？", "亏"),
    ("什么船最安全？", "停在海滩上的船"),
    ("什么鸡没有翅膀？", "田鸡"),
    ("打什么东西既不花力气又很舒服？", "打瞌睡"),
    ("什么路最窄？", "冤家路窄"),
    ("什么时候四减一等于五？", "四边形减一个角"),
    ("什么东西越热越爱出来？", "汗"),
    ("什么海没有水？", "人海"),
    ("什么门不能关？", "球门"),
    ("什么灯不会亮？", "心灯"),
    ("什么瓜不能吃？", "傻瓜"),
    ("什么笔不能写字？", "试电笔"),
    ("什么山不能爬？", "人山人海"),
    ("什么河里没有水？", "棋盘上的楚河"),
    ("什么雨可以淋死人？", "枪林弹雨"),
    ("什么钉子最可怕？", "眼中钉"),
    ("什么牛不会吃草？", "蜗牛"),
    ("什么珠不能穿？", "珍珠"),
    ("什么东西有五个头，但人不觉得它怪呢？", "手和脚"),
    ("什么东西晚上才会长出尾巴？", "流星"),
    ("什么东西有头没有脚？", "砖头"),
    ("什么东西有脚不会走路？", "桌子"),
    ("什么东西有嘴不会说话？", "茶壶"),
    ("什么东西有眼睛看不见？", "针"),
    ("什么东西有耳朵听不见？", "木耳"),
    ("什么东西有手不会拿东西？", "钟表"),
    ("什么东西有舌头不会说话？", "鞋子"),
    ("什么东西有牙齿不会咬人？", "梳子"),
    ("什么东西有头发不会梳头？", "玉米"),
    ("什么东西有皮不会穿衣服？", "皮球"),
    ("什么东西有骨头没有肉？", "螃蟹壳"),
    ("什么东西有肉没有骨头？", "蚯蚓"),
]

# 存储每个群的谜语状态
riddle_state = {}

@riddle.handle()
async def handle_riddle(bot: Bot, event: GroupMessageEvent, args: Message = CommandArg()):
    """猜谜语游戏"""
    group_id = event.group_id
    answer = args.extract_plain_text().strip()
    
    # 如果有答案，检查是否正确
    if answer and group_id in riddle_state:
        correct_answer = riddle_state[group_id]["answer"]
        if answer == correct_answer:
            riddle_state.pop(group_id)
            await riddle.finish(MessageSegment.at(event.user_id) + f" 🎉 恭喜答对了！答案就是：{correct_answer}")
        else:
            await riddle.finish(MessageSegment.at(event.user_id) + " ❌ 不对哦，再想想吧~")
    
    # 出新谜语
    question, answer = random.choice(RIDDLES)
    riddle_state[group_id] = {"question": question, "answer": answer}
    
    reply = f"🧩 猜谜时间\n\n❓ {question}\n\n💡 回复「/谜语 答案」来作答"
    await riddle.finish(reply)



# ============ CP配对 ============
cp_match = on_command("cp", aliases={"CP", "配对", "CP配对"}, priority=5, block=True)

@cp_match.handle()
async def handle_cp(bot: Bot, event: GroupMessageEvent, args: Message = CommandArg()):
    """CP配对度计算"""
    msg = args
    
    # 提取@的用户
    at_list = []
    for seg in msg:
        if seg.type == "at":
            at_list.append(int(seg.data["qq"]))
    
    # 需要@两个人
    if len(at_list) < 2:
        await cp_match.finish("那个...请@两个人来配对哦~ 例如：/cp @A @B")
    
    user1, user2 = at_list[0], at_list[1]
    
    # 确保顺序一致（小的在前）
    if user1 > user2:
        user1, user2 = user2, user1
    
    # 根据两人ID生成固定配对度（使用加权随机，偏向高分）
    seed = int(hashlib.md5(f"{user1}{user2}cp".encode()).hexdigest(), 16)
    random.seed(seed)
    
    # 使用Beta分布生成偏向高分的随机数
    # 70%概率在50-100之间，30%概率在0-50之间
    if random.random() < 0.7:
        # 高分区间 (50-100)，使用偏向高分的分布
        match_rate = int(50 + random.betavariate(2, 1.5) * 50)
    else:
        # 低分区间 (0-50)
        match_rate = random.randint(0, 50)
    
    # 确保在0-100范围内
    match_rate = max(0, min(100, match_rate))
    
    # 根据配对度给出评价
    if match_rate >= 90:
        comment = "天生一对！简直是命中注定的缘分呢~"
        emoji = "💕"
    elif match_rate >= 70:
        comment = "非常般配！这对CP我磕了~"
        emoji = "💖"
    elif match_rate >= 50:
        comment = "还不错哦，有发展的可能性呢~"
        emoji = "💗"
    elif match_rate >= 30:
        comment = "嗯...需要多多培养感情..."
        emoji = "💔"
    else:
        comment = "那个...可能不太合适呢..."
        emoji = "💢"
    
    random.seed()  # 恢复随机状态
    
    reply = f"{emoji} CP配对结果\n\n"
    reply += f"💑 配对度：{match_rate}%\n"
    reply += f"{'█' * (match_rate // 5)}{'░' * (20 - match_rate // 5)}\n\n"
    reply += f"💬 {comment}"
    
    await cp_match.finish(reply)
