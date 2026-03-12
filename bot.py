import discord
from discord.ext import commands
import json
import random
import time
import os

# ضع توكن البوت كمتغير بيئة في Railway
TOKEN = os.environ.get("TOKEN")
OWNER_ID = 897599113267400715

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="", intents=intents)

data_file = "casino.json"
multi_file = "multipliers.json"

# إنشاء الملفات تلقائيًا إذا لم تكن موجودة
if not os.path.exists(data_file):
    with open(data_file,"w") as f:
        json.dump({}, f)

if not os.path.exists(multi_file):
    with open(multi_file,"w") as f:
        json.dump({
            "coin":2,
            "guess":3,
            "chips":3,
            "baccarat":3,
            "slot":3,
            "roulette":2,
            "tower":2,
            "blackjack":2
        }, f)

def load():
    with open(data_file) as f:
        return json.load(f)

def save():
    with open(data_file,"w") as f:
        json.dump(data,f)

def load_multi():
    with open(multi_file) as f:
        return json.load(f)

def save_multi():
    with open(multi_file,"w") as f:
        json.dump(multipliers,f)

data = load()
multipliers = load_multi()

def user(uid):
    uid=str(uid)
    if uid not in data:
        data[uid] = {
            "money":2000,
            "daily":0
        }
    return data[uid]

@bot.event
async def on_ready():
    print("Casino Bot Ready")

# فلوس
@bot.command()
async def فلوس(ctx):
    u=user(ctx.author.id)
    await ctx.send(f"💰 رصيدك {u['money']}")

# دايلي
@bot.command()
async def دايلي(ctx):
    u=user(ctx.author.id)
    now=time.time()
    if now-u["daily"]<86400:
        await ctx.send("⏳ استلمت الدايلي اليوم")
        return
    reward=random.randint(1000,2000)
    u["money"]+=reward
    u["daily"]=now
    save()
    await ctx.send(f"🎁 حصلت على {reward}")

# تحويل
@bot.command()
async def تحويل(ctx,member:discord.Member,amount:int):
    u=user(ctx.author.id)
    t=user(member.id)
    if u["money"]<amount:
        await ctx.send("❌ فلوسك لا تكفي")
        return
    u["money"]-=amount
    t["money"]+=amount
    save()
    await ctx.send("💸 تم التحويل")

# تحدي لاعب
@bot.command()
async def تحدي(ctx,member:discord.Member,amount:int):
    a=user(ctx.author.id)
    b=user(member.id)
    if a["money"]<amount or b["money"]<amount:
        await ctx.send("❌ الرصيد لا يكفي")
        return
    winner=random.choice([ctx.author,member])
    w=user(winner.id)
    a["money"]-=amount
    b["money"]-=amount
    w["money"]+=amount*2
    save()
    await ctx.send(f"⚔️ الفائز {winner.mention}")

# تحدي البوت (نسبة الفوز 60%)
@bot.command()
async def تحدي_بوت(ctx,amount:int):
    u=user(ctx.author.id)
    if u["money"]<amount:
        await ctx.send("❌ لا يوجد رصيد")
        return
    u["money"]-=amount
    if random.randint(1,100)<=60:
        win=amount*2
        u["money"]+=win
        msg=f"🎮 فزت على البوت وربحت {win}"
    else:
        msg="💀 خسرت ضد البوت"
    save()
    await ctx.send(msg)

# coin - قلب العملة
@bot.command()
async def coin(ctx,bet:int,choice:str):
    u=user(ctx.author.id)
    if u["money"]<bet:
        await ctx.send("❌ لا يوجد رصيد")
        return
    result=random.choice(["وجه","كتابة"])
    u["money"]-=bet
    if choice==result:
        win=bet*multipliers["coin"]
        u["money"]+=win
        msg=f"💰 النتيجة {result} ربحت {win}"
    else:
        msg=f"💸 النتيجة {result} خسرت"
    save()
    await ctx.send(msg)

# guess - رقم تقريبي
@bot.command()
async def guess(ctx,bet:int,number:int):
    u=user(ctx.author.id)
    if u["money"]<bet:
        await ctx.send("❌ لا يوجد رصيد")
        return
    secret=random.randint(1,10)
    u["money"]-=bet
    if number==secret:
        win=bet*multipliers["guess"]
        u["money"]+=win
        msg=f"🎯 الرقم {secret} ربحت {win}"
    else:
        msg=f"💔 الرقم {secret} خسرت"
    save()
    await ctx.send(msg)

# chips - اخفاء القنابل
@bot.command()
async def chips(ctx,bet:int):
    u=user(ctx.author.id)
    if u["money"]<bet:
        await ctx.send("❌ لا يوجد رصيد")
        return
    safe=random.randint(1,3)
    choice=random.randint(1,3)
    u["money"]-=bet
    if safe==choice:
        win=bet*multipliers["chips"]
        u["money"]+=win
        msg=f"💎 نجوت وربحت {win}"
    else:
        msg="💣 انفجرت القنبلة"
    save()
    await ctx.send(msg)

# baccarat - باكارا
@bot.command()
async def baccarat(ctx,bet:int,choice:str):
    u=user(ctx.author.id)
    if u["money"]<bet:
        await ctx.send("❌ لا يوجد رصيد")
        return
    u["money"]-=bet
    result=random.choices(["player","bot","draw"],weights=[20,20,60])[0]
    if choice==result:
        win=bet*multipliers["baccarat"]
        u["money"]+=win
        msg=f"🎲 النتيجة {result} ربحت {win}"
    else:
        msg=f"💀 النتيجة {result} خسرت"
    save()
    await ctx.send(msg)

# سلوت
@bot.command()
async def سلوت(ctx,bet:int):
    u=user(ctx.author.id)
    if u["money"]<bet:
        await ctx.send("❌ لا يوجد رصيد")
        return
    icons=["🍒","🍋","💎","7"]
    r=[random.choice(icons) for i in range(3)]
    if r[0]==r[1]==r[2]:
        win=bet*3
        u["money"]+=win
        msg=f"🎰 {' '.join(r)} ربحت {win}"
    else:
        u["money"]-=bet
        msg=f"🎰 {' '.join(r)} خسرت"
    save()
    await ctx.send(msg)

# شرح البوت
@bot.command()
async def شرح(ctx):
    await ctx.send("""
📚 اوامر البوت

فلوس
دايلي
تحويل @شخص مبلغ
تحدي @شخص مبلغ
تحدي_بوت مبلغ

🎮 الالعاب

سلوت مبلغ
coin مبلغ وجه
guess مبلغ رقم
chips مبلغ
baccarat مبلغ player/bot/draw
""")

# تغيير المضاعف للأونر
@bot.command()
async def تحديد_مضاعف(ctx,game:str,value:int):
    if ctx.author.id!=OWNER_ID:
        return
    multipliers[game]=value
    save_multi()
    await ctx.send("✅ تم تغيير المضاعف")

bot.run(TOKEN)
