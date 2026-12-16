import os
import random
import time
import discord
from discord.ext import commands

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents, help_command=None)

MAX_LEVEL = 100
NUM_EMOJIS = ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣"]

# Date XP in memorie: {user_id: {"xp": int, "level": int, "last_msg": float, "last_daily": float}}
xp_data = {}


def get_user_xp(user_id: int) -> dict:
    if user_id not in xp_data:
        xp_data[user_id] = {"xp": 0, "level": 1, "last_msg": 0.0, "last_daily": 0.0}
    if xp_data[user_id]["level"] > MAX_LEVEL:
        xp_data[user_id]["level"] = MAX_LEVEL
        xp_data[user_id]["xp"] = 0
    return xp_data[user_id]


def xp_needed_for_level(level: int) -> int:
    if level >= MAX_LEVEL:
        return 0
    return level * 100


def make_progress_bar(current: int, needed: int, length: int = 10) -> str:
    if needed <= 0:
        return "█" * length + " **MAX**"
    ratio = max(0.0, min(1.0, current / needed))
    filled = round(ratio * length)
    return "█" * filled + "░" * (length - filled) + f" **{int(ratio * 100)}%**"


def apply_banner_or_thumb(embed: discord.Embed, guild: discord.Guild = None, member: discord.Member = None):
    if guild and getattr(guild, "banner", None):
        embed.set_image(url=guild.banner.url)
        if member:
            embed.set_thumbnail(url=member.display_avatar.url)
    else:
        if member:
            embed.set_thumbnail(url=member.display_avatar.url)
        elif guild and guild.icon:
            embed.set_thumbnail(url=guild.icon.url)


async def add_xp(user: discord.Member, amount: int, channel: discord.abc.Messageable = None):
    if user.bot or amount <= 0:
        return None

    data = get_user_xp(user.id)
    if data["level"] >= MAX_LEVEL:
        data["level"] = MAX_LEVEL
        data["xp"] = 0
        return data

    data["xp"] += amount
    leveled_up = False

    while data["level"] < MAX_LEVEL and data["xp"] >= xp_needed_for_level(data["level"]):
        data["xp"] -= xp_needed_for_level(data["level"])
        data["level"] += 1
        leveled_up = True

    if data["level"] >= MAX_LEVEL:
        data["level"] = MAX_LEVEL
        data["xp"] = 0

    if leveled_up and channel is not None:
        guild = getattr(channel, "guild", None) or user.guild
        necesar_urm = xp_needed_for_level(data["level"])
        bara = make_progress_bar(data["xp"], necesar_urm)
        status_urm = "MAX LEVEL ATINS!" if data["level"] >= MAX_LEVEL else f"{data['xp']} / {necesar_urm} XP"

        embed = discord.Embed(
            title="⚡ LEVEL UP — SHD • CREW!",
            description=(
                f"Felicitări, {user.mention}! Ai urcat la **Level {data['level']} / {MAX_LEVEL}**!\n"
                f"{bara}"
            ),
            color=discord.Color.from_rgb(255, 115, 0),
        )
        embed.add_field(name="🎖️ Level Curent", value=f"**Lv. {data['level']}** / {MAX_LEVEL}", inline=True)
        embed.add_field(name="✨ Progres Level", value=status_urm, inline=True)
        embed.add_field(
            name="🛡️ Unitate",
            value=guild.name if guild else "SHD • CREW",
            inline=True,
        )
        apply_banner_or_thumb(embed, guild=guild, member=user)
        embed.set_footer(text=f"Continuă tot așa, {user.display_name}!")
        await channel.send(embed=embed)

    return data


@bot.event
async def on_ready():
    print(f"Botul este online ca {bot.user}")


@bot.event
async def on_message(message: discord.Message):
    if message.author.bot or message.guild is None:
        return

    if not message.content.startswith("!"):
        now = time.time()
        data = get_user_xp(message.author.id)
        if now - data["last_msg"] >= 15:
            data["last_msg"] = now
            castig = random.randint(10, 25)
            await add_xp(message.author, castig, message.channel)

    await bot.process_commands(message)


@bot.command()
async def crew(ctx):
    guild = ctx.guild
    created = guild.created_at.strftime("%d.%m.%Y") if guild.created_at else "necunoscută"
    ms = round(bot.latency * 1000)

    embed = discord.Embed(
        title=f"⚡ {guild.name} — Comandă Centrală",
        description="Unitate activă • Sistem operațional SHD BOT",
        color=discord.Color.from_rgb(255, 115, 0),
    )
    embed.add_field(name="👥 Membri", value=str(guild.member_count), inline=True)
    embed.add_field(name="💬 Canale text", value=str(len(guild.text_channels)), inline=True)
    embed.add_field(name="🎙️ Canale voce", value=str(len(guild.voice_channels)), inline=True)
    embed.add_field(name="🛡️ Roluri", value=str(len(guild.roles)), inline=True)
    embed.add_field(name="📅 Înființat", value=created, inline=True)
    embed.add_field(name="📡 Latență", value=f"{ms} ms", inline=True)
    apply_banner_or_thumb(embed, guild=guild, member=None)
    if not getattr(guild, "banner", None) and guild.icon:
        embed.set_thumbnail(url=guild.icon.url)

    embed.set_footer(text=f"Solicitat de {ctx.author.display_name}")
    await ctx.send(embed=embed)


@bot.command()
async def duel(ctx, adversar: discord.Member = None):
    if adversar is None or adversar.bot or adversar == ctx.author:
        await ctx.send("Menționează un membru real din crew: `!duel @nume`")
        return

    castigator, pierzator = random.choice([(ctx.author, adversar), (adversar, ctx.author)])
    await add_xp(castigator, 20, ctx.channel)

    miscari = [
        "a dat lovitura decisivă în ultima secundă",
        "a întors scorul cu un contraatac curat",
        "a dominat runda de la început până la final",
        "a câștigat la mustață după un schimb tensionat",
    ]
    embed = discord.Embed(
        title="⚔️ Duel SHD • CREW",
        description=(
            f"**{ctx.author.mention}** vs **{adversar.mention}**\n\n"
            f"🏆 Câștigător: **{castigator.mention}** ({random.choice(miscari)}) — **+20 XP**!\n"
            f"💀 **{pierzator.mention}** rămâne cu onoarea intactă."
        ),
        color=discord.Color.red(),
    )
    await ctx.send(embed=embed)


@bot.command()
async def ruleta(ctx):
    camere = [
        ("🟢 Cameră sigură", "Ai ieșit nevătămat — noroc curat în SHD!", discord.Color.green()),
        ("🟡 Zonă instabilă", "Ai scăpat la limită, dar ți-a sărit inima din loc!", discord.Color.gold()),
        ("🔴 Capcană activată", "BOOM! Ai picat fix pe capcană de data asta.", discord.Color.red()),
    ]
    titlu, mesaj, culoare = random.choice(camere)
    embed = discord.Embed(
        title=f"🎰 Ruleta — {titlu}",
        description=f"{ctx.author.mention}, {mesaj}",
        color=culoare,
    )
    await ctx.send(embed=embed)


@bot.command()
async def sondaj(ctx, *, text: str = None):
    if not text or "|" not in text:
        await ctx.send("Folosește formatul: `!sondaj Întrebare | Opțiune 1 | Opțiune 2` (până la 6 opțiuni)")
        return

    parti = [p.strip() for p in text.split("|") if p.strip()]
    intrebare = parti[0]
    optiuni = parti[1:]

    if len(optiuni) < 2:
        await ctx.send("Adaugă cel puțin **2 opțiuni** separate prin `|`.")
        return

    if len(optiuni) > len(NUM_EMOJIS):
        await ctx.send("Poți pune maximum **6 opțiuni** într-un sondaj.")
        return

    linii = [f"{NUM_EMOJIS[i]} {opt}" for i, opt in enumerate(optiuni)]
    embed = discord.Embed(
        title=f"📊 {intrebare}",
        description="\n".join(linii),
        color=discord.Color.blurple(),
    )
    embed.set_footer(text=f"Sondaj pornit de {ctx.author.display_name}")

    mesaj_sondaj = await ctx.send(embed=embed)
    for i in range(len(optiuni)):
        await mesaj_sondaj.add_reaction(NUM_EMOJIS[i])


@bot.command()
@commands.has_permissions(manage_messages=True)
async def curata(ctx, numar: int = 5):
    if numar < 1 or numar > 50:
        await ctx.send("Alege un număr între **1** și **50**.", delete_after=5)
        return

    sterse = await ctx.channel.purge(limit=numar + 1)
    await ctx.send(f"🧹 Am șters **{max(len(sterse) - 1, 0)}** mesaje.", delete_after=4)


@curata.error
async def curata_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("Nu ai permisiunea **Manage Messages** pentru `!curata`.", delete_after=5)


@bot.command()
async def profil(ctx, member: discord.Member = None):
    target = member or ctx.author
    intrat = target.joined_at.strftime("%d.%m.%Y") if target.joined_at else "necunoscută"
    creat = target.created_at.strftime("%d.%m.%Y")
    rol_principal = target.top_role.mention if target.top_role.name != "@everyone" else "Fără rol special"
    data = get_user_xp(target.id)
    necesar = xp_needed_for_level(data["level"])
    xp_text = "MAX LEVEL" if data["level"] >= MAX_LEVEL else f"{data['xp']}/{necesar} XP"

    embed = discord.Embed(
        title=f"🪪 Profil Membru — {target.display_name}",
        description=make_progress_bar(data["xp"], necesar),
        color=target.color if target.color.value != 0 else discord.Color.orange(),
    )
    apply_banner_or_thumb(embed, guild=ctx.guild, member=target)
    embed.add_field(name="👤 Utilizator", value=target.mention, inline=True)
    embed.add_field(name="🎖️ Rol principal", value=rol_principal, inline=True)
    embed.add_field(name="⚡ Level / XP", value=f"Lv. {data['level']}/{MAX_LEVEL} ({xp_text})", inline=True)
    embed.add_field(name="📥 Intrat în crew", value=intrat, inline=True)
    embed.add_field(name="📆 Cont creat", value=creat, inline=True)
    embed.add_field(name="🆔 ID", value=str(target.id), inline=True)
    await ctx.send(embed=embed)


@bot.command()
async def avatar(ctx, member: discord.Member = None):
    target = member or ctx.author
    embed = discord.Embed(
        title=f"🖼️ Avatar — {target.display_name}",
        color=discord.Color.blurple(),
    )
    embed.set_image(url=target.display_avatar.url)
    await ctx.send(embed=embed)


@bot.command()
async def moneda(ctx):
    rezultat = random.choice(["🪙 **CAP**", "🦅 **PAJURĂ**"])
    await ctx.send(f"{ctx.author.mention} a aruncat moneda: {rezultat}!")


@bot.command(name="8ball")
async def eight_ball(ctx, *, intrebare: str = None):
    if not intrebare:
        await ctx.send("Pune o întrebare după comandă: `!8ball Câștigăm azi?`")
        return

    raspunsuri = [
        "Da, 100%!",
        "Fără îndoială.",
        "Toate semnele spun da.",
        "Mai întreabă o dată mai târziu.",
        "Greu de spus acum...",
        "Nu prea cred.",
        "Nicio șansă.",
        "Cu siguranță nu.",
    ]
    embed = discord.Embed(
        title="🎱 Globul Magic SHD",
        description=f"**Întrebare:** {intrebare}\n**Răspuns:** {random.choice(raspunsuri)}",
        color=discord.Color.dark_purple(),
    )
    await ctx.send(embed=embed)


@bot.command()
async def xp(ctx, member: discord.Member = None):
    target = member or ctx.author
    data = get_user_xp(target.id)
    necesar = xp_needed_for_level(data["level"])
    bara = make_progress_bar(data["xp"], necesar)

    if data["level"] >= MAX_LEVEL:
        detalii = f"**Level:** {MAX_LEVEL} / {MAX_LEVEL} (**MAX**)\nAi atins nivelul maxim posibil!"
    else:
        ramas = max(necesar - data["xp"], 0)
        detalii = (
            f"**Level:** {data['level']} / {MAX_LEVEL}\n"
            f"**XP:** {data['xp']} / {necesar}\n"
            f"**Mai ai nevoie de:** {ramas} XP pentru Level {data['level'] + 1}"
        )

    embed = discord.Embed(
        title=f"📈 Progres XP — {target.display_name}",
        description=f"{detalii}\n\n{bara}",
        color=discord.Color.gold(),
    )
    apply_banner_or_thumb(embed, guild=ctx.guild, member=target)
    await ctx.send(embed=embed)


@bot.command()
async def topxp(ctx):
    if not xp_data:
        await ctx.send("Încă nu s-a adunat XP pe server. Scrieți mesaje ca să urcați în level!")
        return

    sortat = sorted(
        xp_data.items(),
        key=lambda item: (item[1]["level"], item[1]["xp"]),
        reverse=True,
    )[:10]

    linii = []
    for idx, (uid, info) in enumerate(sortat, start=1):
        m = ctx.guild.get_member(uid)
        nume = m.display_name if m else f"Membru ({uid})"
        lv_str = f"Lv. {info['level']} (MAX)" if info["level"] >= MAX_LEVEL else f"Lv. {info['level']} ({info['xp']} XP)"
        linii.append(f"**{idx}.** {nume} — **{lv_str}**")

    embed = discord.Embed(
        title="🏆 Top XP — SHD • CREW",
        description="\n".join(linii),
        color=discord.Color.from_rgb(255, 115, 0),
    )
    apply_banner_or_thumb(embed, guild=ctx.guild, member=None)
    await ctx.send(embed=embed)


@bot.command()
async def zilnic(ctx):
    now = time.time()
    data = get_user_xp(ctx.author.id)
    cooldown = 86400  # 24 ore

    ramas = cooldown - (now - data["last_daily"])
    if ramas > 0:
        ore = int(ramas // 3600)
        minute = int((ramas % 3600) // 60)
        await ctx.send(f"⏳ Ai luat deja bonusul zilnic. Revino peste **{ore}h {minute}m**.")
        return

    data["last_daily"] = now
    bonus = 75
    await add_xp(ctx.author, bonus, ctx.channel)
    await ctx.send(f"🎁 {ctx.author.mention} a primit bonusul zilnic de **+{bonus} XP**!")


@bot.command()
async def zar(ctx):
    fata = random.randint(1, 6)
    bonus_msg = ""
    if fata == 6:
        await add_xp(ctx.author, 15, ctx.channel)
        bonus_msg = " — **+15 XP bonus** pentru că a picat 6!"
    await ctx.send(f"🎲 {ctx.author.mention} a dat cu zarul și a picat **{fata}**{bonus_msg}")


@bot.command()
async def reguli(ctx):
    embed = discord.Embed(
        title="🛡️ Regulile Unității — SHD • CREW",
        description=(
            "1. Respectă membrii și staff-ul.\n"
            "2. Fără spam, reclame neautorizate sau conținut toxic.\n"
            "3. Folosește canalele pe tema lor.\n"
            "4. Ascultă indicațiile echipei de conducere."
        ),
        color=discord.Color.dark_orange(),
    )
    apply_banner_or_thumb(embed, guild=ctx.guild, member=None)
    await ctx.send(embed=embed)


@bot.command()
async def ajutor(ctx):
    embed = discord.Embed(
        title="📜 Comenzi SHD BOT (15) — SHD • CREW",
        description=f"Prefixul botului este `!` • Level maxim: **{MAX_LEVEL}**",
        color=discord.Color.from_rgb(255, 115, 0),
    )
    embed.add_field(name="!crew", value="Statistici live despre server", inline=False)
    embed.add_field(name="!duel @membru", value="Duel 1v1 (+20 XP câștigător)", inline=False)
    embed.add_field(name="!ruleta", value="Încearcă-ți norocul la ruletă", inline=False)
    embed.add_field(name="!sondaj Întrebare | Op1 | Op2", value="Creează un sondaj cu reacții", inline=False)
    embed.add_field(name="!curata [1-50]", value="Șterge ultimele mesaje (staff)", inline=False)
    embed.add_field(name="!profil [@membru]", value="Fișa membrului + Level / XP", inline=False)
    embed.add_field(name="!avatar [@membru]", value="Avatarul la rezoluție mare", inline=False)
    embed.add_field(name="!moneda", value="Aruncă moneda (Cap / Pajură)", inline=False)
    embed.add_field(name="!8ball [întrebare]", value="Întreabă globul magic", inline=False)
    embed.add_field(name="!xp [@membru]", value="Vezi level-ul și XP-ul tău", inline=False)
    embed.add_field(name="!topxp", value="Clasamentul XP din crew", inline=False)
    embed.add_field(name="!zilnic", value="Bonus zilnic de +75 XP", inline=False)
    embed.add_field(name="!zar", value="Aruncă zarul (6 = +15 XP)", inline=False)
    embed.add_field(name="!reguli", value="Regulile serverului SHD • CREW", inline=False)
    embed.add_field(name="!ajutor", value="Afișează această listă", inline=False)
    await ctx.send(embed=embed)


token = os.getenv("DISCORD_TOKEN")
bot.run(token)
