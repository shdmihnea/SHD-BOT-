import asyncio
import json
import os
import random
import re
import time
from datetime import timedelta
from pathlib import Path
import discord
from discord import app_commands
from discord.ext import commands

try:
    from google import genai
except ImportError:
    genai = None

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.voice_states = True

CREATOR_ID = 508218475328831488
CREATOR_DISPLAY_NAME = "MIHNEATHEBEST1"
CREATOR_USERNAME = "mihneabest12"

TIMEOUT_MINUTE_DEFAULT = 15
WARN_LIMIT_FOR_DAY_TIMEOUT = 30
DAY_TIMEOUT_DURATION = timedelta(days=1)

XP_FILE = Path("xp_data.json")
STATE_FILE = Path("bot_state.json")
XP_PER_LEVEL = 100
COOLDOWN_CHAT_SEC = 20
COOLDOWN_VC_SEC = 60

GEMINI_API_KEY = (os.getenv("GEMINI_API_KEY") or os.getenv("GEMINI_TOKEN") or "").strip()
GEMINI_CLIENT = genai.Client(api_key=GEMINI_API_KEY) if (genai and GEMINI_API_KEY) else None

# Cuvinte grave / injurii -> BAN automat
INJURATURI_BAN_DEFAULT = {
    "muie", "futu", "fututi", "futut", "coaie", "pula", "pizda", "curva", "curve",
    "bulangiu", "jigodie", "javra", "nenorocit", "nenorocita", "bitch", "fuck", "fucker",
    "motherfucker", "shit", "cunt", "whore", "slut", "bastard",
}

# Jigniri / cuvinte monitorizate -> Timeout 15 min + +1 warn (la 30 warn -> timeout 1 zi)
JIGNIRI_DEFAULT = {
    "prost", "proasta", "prostule", "proasto", "prostilor",
    "idiot", "idiota", "idiotule", "idioti",
    "imbecil", "imbecila", "imbecile",
    "cretin", "cretina", "cretinule",
    "dobitoc", "dobitoaca", "dobitocule",
    "tampit", "tampita", "tampitule",
    "papagal", "papagalule", "ratat", "ratatule",
    "terminat", "terminatule", "handicapat", "retardat",
    "jeg", "jegos", "gunoi", "scursura", "parazit", "mincinos", "mincinoasa",
    "tepar", "tepare", "scammer", "noob", "loser", "moron", "jerk", "creep",
}

LEET_MAP = str.maketrans({
    "0": "o",
    "1": "i",
    "!": "i",
    "|": "i",
    "3": "e",
    "4": "a",
    "@": "a",
    "5": "s",
    "$": "s",
    "7": "t",
    "+": "t",
    "8": "b",
    "9": "g",
})

REPLICI_COMUNITATE = [
    "Salutare, {autor}! Stăm de vorbă pe server — despre ce discutăm azi, ce mai joci sau ce subiect deschidem pe chat?",
    "Sunt pe fază, {autor}! Comunitatea prinde viață când vorbim deschis — spune-mi ce ai în minte și hai să facem atmosferă faină.",
    "Hai că sunt și eu aici, {autor}! Dacă vrei o părere, o glumă bună sau doar să stăm la povești cu restul serverului, sunt gata.",
    "Te aud, {autor}! Ce mai merge pe la tine azi și ce idei sau discuții ai vrea să vedem mai des pe server?",
]

PROVOCARI_COMUNITATE = [
    "Care este cel mai bun joc, film sau melodie pe care ai descoperit-o recent și de ce o recomanzi?",
    "Spune o părere nepopulară, dar respectuoasă, despre gaming, muzică sau internet.",
    "Dacă ai putea adăuga o funcție sau un eveniment nou pe server, ce ai propune?",
    "Care a fost cel mai amuzant moment al tău de săptămâna asta?",
]


def este_creator(user_id: int) -> bool:
    return int(user_id) == CREATOR_ID


def _incarca_json(path: Path, default):
    if not path.exists():
        return default
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, type(default)) else default
    except Exception:
        return default


def _salveaza_json(path: Path, data) -> None:
    try:
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    except Exception as exc:
        print(f"[SHD BOT] Eroare la salvarea {path.name}: {exc}")


XP_DB: dict = _incarca_json(XP_FILE, {})


def _get_user_xp(user_id: int) -> dict:
    key = str(user_id)
    if key not in XP_DB:
        XP_DB[key] = {"chat_xp": 0, "vc_xp": 0}
    XP_DB[key].setdefault("chat_xp", 0)
    XP_DB[key].setdefault("vc_xp", 0)
    return XP_DB[key]


def xp_to_level(xp: int) -> int:
    return max(0, int(xp) // XP_PER_LEVEL)


def adauga_xp(user_id: int, mod: str, cantitate: int) -> tuple[int, int, bool]:
    rec = _get_user_xp(user_id)
    camp = "chat_xp" if mod == "chat" else "vc_xp"
    vechi_xp = int(rec[camp])
    vechi_lv = xp_to_level(vechi_xp)
    nou_xp = max(0, vechi_xp + int(cantitate))
    rec[camp] = nou_xp
    nou_lv = xp_to_level(nou_xp)
    _salveaza_json(XP_FILE, XP_DB)
    return nou_xp, nou_lv, nou_lv > vechi_lv


def normalizeaza_simplu(text: str) -> str:
    s = text.lower()
    s = s.replace("ă", "a").replace("â", "a").replace("î", "i").replace("ș", "s").replace("ț", "t")
    return re.sub(r"[^a-z0-9]+", " ", s)


def curata_codat(text: str) -> str:
    s = text.lower()
    s = s.replace("ă", "a").replace("â", "a").replace("î", "i").replace("ș", "s").replace("ț", "t")
    s = s.translate(LEET_MAP)
    s = s.replace("ph", "f").replace("ks", "x").replace("sh", "s")
    s = re.sub(r"[^a-z0-9]+", "", s)
    s = re.sub(r"([a-z0-9])\1{2,}", r"\1\1", s)
    return s


def potriveste_cuvinte_normale(text: str, lista: set[str]) -> list[str]:
    cuvinte = set(normalizeaza_simplu(text).split())
    gasite = []
    for item in sorted(lista):
        norm = normalizeaza_simplu(item).strip()
        if norm and norm in cuvinte:
            gasite.append(item)
    return gasite


def potriveste_codat(text: str, lista: set[str]) -> list[str]:
    if not lista:
        return []
    are_codare = bool(re.search(r"[0-9!@$|+*._\-/\\]", text)) or bool(
        re.search(r"(?:\b[a-zA-Z]\s+){2,}[a-zA-Z]\b", text)
    )
    if not are_codare:
        return []
    compact = curata_codat(text)
    gasite = []
    for item in sorted(lista):
        c_norm = curata_codat(item)
        if len(c_norm) >= 3 and c_norm in compact:
            gasite.append(item)
    return gasite


def este_intrebare_creator(text: str) -> bool:
    s = text.lower()
    modele = (
        "cine e creatorul",
        "cine este creatorul",
        "cine te-a creat",
        "cine tea creat",
        "cine te a creat",
        "cine te-a facut",
        "cine te-a făcut",
        "cine te a facut",
        "cine te a făcut",
        "cine e owner",
        "cine este owner",
        "cine e fondatorul",
        "cine este fondatorul",
        "cine a facut botul",
        "cine a făcut botul",
        "cine a creat botul",
        "creatorul tau",
        "creatorul tău",
    )
    return any(m in s for m in modele)


def mesaj_creator(autor_mention: str) -> str:
    return (
        f"Salut, {autor_mention}! Creatorul meu este **{CREATOR_DISPLAY_NAME}** "
        f"(`@{CREATOR_USERNAME}`, <@{CREATOR_ID}> / `{CREATOR_ID}`). "
        f"El m-a creat, m-a configurat și ascult direct de el!"
    )


def _apeleaza_gemini_sync(prompt: str) -> str:
    if not GEMINI_CLIENT:
        return ""
    resp = GEMINI_CLIENT.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )
    return (getattr(resp, "text", None) or "").strip()


class SHDBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)
        stare = _incarca_json(STATE_FILE, {})
        self.filtru_activ: bool = bool(stare.get("filtru_activ", True))
        self.minute_timeout: int = int(stare.get("minute_timeout", TIMEOUT_MINUTE_DEFAULT))
        self.warns: dict[str, list[str]] = stare.get("warns", {})
        self.injuraturi_ban: set[str] = set(stare.get("injuraturi_ban", list(INJURATURI_BAN_DEFAULT)))
        self.jigniri_si_codate: set[str] = set(stare.get("jigniri_si_codate", list(JIGNIRI_DEFAULT)))
        self.last_chat_xp: dict[int, float] = {}
        self.last_bot_reply: dict[int, float] = {}
        self.vc_tasks: dict[tuple[int, int], asyncio.Task] = {}

    def salveaza_stare(self) -> None:
        _salveaza_json(
            STATE_FILE,
            {
                "filtru_activ": self.filtru_activ,
                "minute_timeout": self.minute_timeout,
                "warns": self.warns,
                "injuraturi_ban": sorted(self.injuraturi_ban),
                "jigniri_si_codate": sorted(self.jigniri_si_codate),
            },
        )

    async def setup_hook(self):
        await self.tree.sync()

    async def trimite_dm(self, user: discord.abc.Snowflake, text: str) -> bool:
        try:
            target = user if isinstance(user, (discord.User, discord.Member)) else await self.fetch_user(user.id)
            await target.send(text[:1950])
            return True
        except (discord.Forbidden, discord.HTTPException):
            return False

    async def notifica_creator(self, text: str) -> None:
        try:
            creator_user = await self.fetch_user(CREATOR_ID)
            await creator_user.send(text[:1950])
        except (discord.Forbidden, discord.HTTPException):
            pass

    async def aplica_timeout_cu_notificari(
        self,
        member: discord.Member,
        guild: discord.Guild,
        channel_name: str,
        motiv: str,
        mesaj_original: str,
        forta_zi: bool = False,
    ) -> str:
        uid_str = str(member.id)
        self.warns.setdefault(uid_str, []).append(motiv)
        nr_warn = len(self.warns[uid_str])
        este_zi = forta_zi or (nr_warn >= WARN_LIMIT_FOR_DAY_TIMEOUT)
        if este_zi and nr_warn >= WARN_LIMIT_FOR_DAY_TIMEOUT:
            self.warns[uid_str] = []

        durata = DAY_TIMEOUT_DURATION if este_zi else timedelta(minutes=self.minute_timeout)
        durata_label = "1 zi (24 ore)" if este_zi else f"{self.minute_timeout} minute"

        rezultat = f"Timeout {durata_label} (Warn #{nr_warn})"
        try:
            await member.timeout(durata, reason=motiv)
        except discord.Forbidden:
            rezultat = f"Eroare permisiune timeout (Warn #{nr_warn})"

        self.salveaza_stare()

        mesaj_curat = (mesaj_original or "[fără text]").strip()[:600]
        await self.trimite_dm(
            member,
            f"⏳ Ai primit **timeout ({durata_label})** pe serverul **{guild.name}**.\n"
            f"**Motiv:** {motiv}\n"
            f"**Mesajul tău:** {mesaj_curat}",
        )

        await self.notifica_creator(
            f"⏳ **Timeout aplicat pe {guild.name}** (#{channel_name})\n"
            f"**Utilizator:** {member} (`{member.id}`)\n"
            f"**Durată:** {durata_label}\n"
            f"**Motiv:** {motiv}\n"
            f"**Mesaj:** {mesaj_curat}"
        )
        return rezultat

    async def aplica_ban_cu_notificari(
        self,
        member: discord.Member,
        guild: discord.Guild,
        channel_name: str,
        motiv: str,
        mesaj_original: str,
    ) -> str:
        mesaj_curat = (mesaj_original or "[fără text]").strip()[:600]
        await self.trimite_dm(
            member,
            f"🔨 Ai primit **ban** pe serverul **{guild.name}**.\n"
            f"**Motiv:** {motiv}\n"
            f"**Mesajul tău:** {mesaj_curat}",
        )

        rezultat = "Ban aplicat"
        try:
            await member.ban(reason=motiv)
        except discord.Forbidden:
            rezultat = "Eroare permisiune ban"

        await self.notifica_creator(
            f"🔨 **Ban aplicat pe {guild.name}** (#{channel_name})\n"
            f"**Utilizator:** {member} (`{member.id}`)\n"
            f"**Status:** {rezultat}\n"
            f"**Motiv:** {motiv}\n"
            f"**Mesaj:** {mesaj_curat}"
        )
        return rezultat


bot = SHDBot()


async def raspunde_comunitate(message: discord.Message) -> None:
    continut = message.content.strip()
    if not continut or continut.startswith("/"):
        return

    lower = continut.lower()
    if este_intrebare_creator(lower):
        await message.reply(mesaj_creator(message.author.mention), mention_author=False)
        return

    este_mentionat = bot.user is not None and (
        bot.user.mentioned_in(message)
        or f"@{bot.user.name.lower()}" in lower
        or "shd" in lower
    )
    este_salut = any(
        k in lower
        for k in ("salut", "bună", "buna", "hello", "hey", "ce faci", "ce mai faci", "povestim", "vorbim")
    )

    if not este_mentionat and not este_salut:
        return

    acum = time.monotonic()
    if not este_mentionat and (acum - bot.last_bot_reply.get(message.channel.id, 0.0)) < 15:
        return
    bot.last_bot_reply[message.channel.id] = acum

    if GEMINI_CLIENT:
        try:
            nume_sv = message.guild.name if message.guild else "server"
            este_chiar_creatorul = este_creator(message.author.id)
            rol_vorbitor = (
                f"Vorbești chiar cu creatorul tău, {CREATOR_DISPLAY_NAME} (@{CREATOR_USERNAME}, ID {CREATOR_ID}) — ascultă-l și fii respectuos și direct."
                if este_chiar_creatorul
                else f"Vorbești cu membrul {message.author.display_name} din comunitate."
            )
            prompt = (
                f"Ești SHD Bot, asistentul prietenos și activ al comunității de pe serverul Discord '{nume_sv}'. "
                f"Creatorul tău este {CREATOR_DISPLAY_NAME} (username @{CREATOR_USERNAME}, ID {CREATOR_ID}, <@{CREATOR_ID}>). "
                f"{rol_vorbitor} "
                f"Răspunde în română, natural, prietenos și util (2-4 propoziții), fără să inventezi comenzi inexistente. "
                f"Mesaj: {continut}"
            )
            rasp = await asyncio.to_thread(_apeleaza_gemini_sync, prompt)
            if rasp:
                await message.reply(rasp[:1800], mention_author=False)
                return
        except Exception as exc:
            print(f"[SHD BOT] Gemini fallback: {exc}")

    await message.reply(random.choice(REPLICI_COMUNITATE).format(autor=message.author.mention), mention_author=False)


async def _bucla_vc_xp(member: discord.Member, channel_id: int) -> None:
    key = (member.guild.id, member.id)
    try:
        while True:
            await asyncio.sleep(COOLDOWN_VC_SEC)
            fresh = member.guild.get_member(member.id)
            if not fresh or not fresh.voice or not fresh.voice.channel or fresh.voice.channel.id != channel_id:
                break
            if fresh.voice.self_deaf or fresh.voice.deaf:
                continue
            activi = [m for m in fresh.voice.channel.members if not m.bot and not m.voice.self_deaf and not m.voice.deaf]
            if len(activi) < 2:
                continue
            _, nou_lv, a_urcat = adauga_xp(fresh.id, "vc", 10)
            if a_urcat:
                await bot.trimite_dm(fresh, f"🎉 Ai urcat la **Nivelul {nou_lv} (VC)** pe **{member.guild.name}**!")
    except asyncio.CancelledError:
        pass
    finally:
        bot.vc_tasks.pop(key, None)


@bot.event
async def on_voice_state_update(member: discord.Member, before: discord.VoiceState, after: discord.VoiceState):
    if member.bot:
        return
    key = (member.guild.id, member.id)
    if after.channel and not before.channel and key not in bot.vc_tasks:
        bot.vc_tasks[key] = asyncio.create_task(_bucla_vc_xp(member, after.channel.id))
    elif not after.channel and before.channel and key in bot.vc_tasks:
        bot.vc_tasks[key].cancel()


@bot.event
async def on_ready():
    await bot.change_presence(
        activity=discord.Activity(type=discord.ActivityType.watching, name="comunitatea | /ajutor")
    )
    print(f"Botul este activ: {bot.user} | Creator ID: {CREATOR_ID} | Gemini: {bool(GEMINI_CLIENT)}")


@bot.event
async def on_message(message: discord.Message):
    if message.author.bot or not message.guild:
        return

    # Creatorul (508218475328831488) nu este sancționat de filtru
    if bot.filtru_activ and not este_creator(message.author.id) and isinstance(message.author, discord.Member):
        injurat_normal = potriveste_cuvinte_normale(message.content, bot.injuraturi_ban)
        injurat_codat = potriveste_codat(message.content, bot.injuraturi_ban)
        toate_injurii = list(dict.fromkeys(injurat_normal + injurat_codat))

        if toate_injurii:
            try:
                await message.delete()
            except discord.Forbidden:
                pass
            motiv = f"Înjurături / limbaj grav ({', '.join(toate_injurii)})"
            status_ban = await bot.aplica_ban_cu_notificari(
                message.author, message.guild, message.channel.name, motiv, message.content
            )
            await message.channel.send(
                f"🔨 {message.author.mention} — **{status_ban}** | **Motiv:** {motiv}"
            )
            return

        jignire_normal = potriveste_cuvinte_normale(message.content, bot.jigniri_si_codate)
        codat_detectat = potriveste_codat(message.content, bot.jigniri_si_codate)
        toate_jigniri = list(dict.fromkeys(jignire_normal + codat_detectat))

        if toate_jigniri:
            try:
                await message.delete()
            except discord.Forbidden:
                pass
            este_cod = bool(codat_detectat) and not bool(jignire_normal)
            motiv = (
                f"Cuvinte codate ({', '.join(toate_jigniri)})"
                if este_cod
                else f"Jigniri ({', '.join(toate_jigniri)})"
            )
            rez_to = await bot.aplica_timeout_cu_notificari(
                message.author, message.guild, message.channel.name, motiv, message.content
            )
            await message.channel.send(
                f"⏳ {message.author.mention} — **{rez_to}** | **Motiv:** {motiv}"
            )
            return

    acum = time.monotonic()
    if (acum - bot.last_chat_xp.get(message.author.id, 0.0)) >= COOLDOWN_CHAT_SEC:
        bot.last_chat_xp[message.author.id] = acum
        _, nou_lv, a_urcat = adauga_xp(message.author.id, "chat", 15)
        if a_urcat:
            await message.channel.send(f"🎉 {message.author.mention} a urcat la **Nivelul {nou_lv} (Chat)**!")

    await raspunde_comunitate(message)
    await bot.process_commands(message)


# 1. /ajutor
@bot.tree.command(name="ajutor", description="Arată cele 20 de comenzi ale SHD Bot")
async def ajutor_cmd(interaction: discord.Interaction):
    embed = discord.Embed(
        title="SHD Bot — Cele 20 de comenzi",
        description=f"Creator: **{CREATOR_DISPLAY_NAME}** (`@{CREATOR_USERNAME}`, `{CREATOR_ID}`)",
        color=discord.Color.blurple(),
    )
    embed.add_field(
        name="Comunitate, LV & Banner",
        value="`/ajutor`, `/creator`, `/nivel`, `/top`, `/banner`, `/vorbeste`, `/anunt`, `/reguli`, `/sugestie`, `/sondaj`, `/provocare`, `/ruleta`, `/userinfo`, `/serverinfo`, `/ping`",
        inline=False,
    )
    embed.add_field(
        name="Moderație & Protecție",
        value="`/warn`, `/timeout`, `/ban`, `/sterge`, `/filtru`",
        inline=False,
    )
    await interaction.response.send_message(embed=embed)


# 2. /creator
@bot.tree.command(name="creator", description="Arată cine este creatorul botului SHD Bot")
async def creator_cmd(interaction: discord.Interaction):
    embed = discord.Embed(
        title="Creatorul SHD Bot",
        description=(
            f"Creatorul meu este **{CREATOR_DISPLAY_NAME}** (`@{CREATOR_USERNAME}`, <@{CREATOR_ID}> / `{CREATOR_ID}`).\n"
            f"Ascult de creatorul meu și protejez comunitatea prin LV/XP, filtre și notificări în privat."
        ),
        color=discord.Color.gold(),
    )
    await interaction.response.send_message(embed=embed)


# 3. /nivel
@bot.tree.command(name="nivel", description="Arată nivelul (LV) și XP-ul pe chat și voice")
@app_commands.describe(membru="Membrul vizat (opțional)")
async def nivel_cmd(interaction: discord.Interaction, membru: discord.User | None = None):
    tinta = membru or interaction.user
    rec = _get_user_xp(tinta.id)
    c_xp = int(rec["chat_xp"])
    v_xp = int(rec["vc_xp"])
    c_lv = xp_to_level(c_xp)
    v_lv = xp_to_level(v_xp)
    prog_c = c_xp % XP_PER_LEVEL
    prog_v = v_xp % XP_PER_LEVEL
    embed = discord.Embed(title=f"📊 LV & XP — {tinta.display_name}", color=discord.Color.gold())
    embed.add_field(name="💬 Chat LV", value=f"**LV {c_lv}** ({c_xp} XP • {prog_c}/{XP_PER_LEVEL} spre LV {
      
