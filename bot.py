import os
import random
import re
from datetime import timedelta
import discord
from discord import app_commands
from discord.ext import commands

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

MINUTE_TIMEOUT_DEFAULT = 5

CUVINTE_INTERZISE = {
    "pula", "puli", "pizda", "pizde", "coaie", "fut", "fute", "futut", "fututi",
    "muie", "curva", "curve", "cacat", "dracu", "dracului", "mortii", "mortii_mei",
    "tigan", "tigani", "tiganca", "boschetar", "imbecil", "prost", "proasta", "prostule",
    "jeg", "jegos", "gunoi", "retardat", "idioti",
    "fuck", "fucker", "fucking", "bitch", "shit", "shitty", "asshole", "dick",
    "pussy", "whore", "slut", "retard", "dumbass",
}

SFATURI_SUSTINERE = [
    "Ia o pauză scurtă de la ecran și respiră adânc câteva secunde.",
    "Fii blând cu tine și cu ceilalți: un pas mic înainte tot contează.",
    "Dacă ai o zi grea, spune pe scurt ce te apasă — nu trebuie să duci totul singur.",
    "Progresul mic, făcut zi de zi, contează mai mult decât perfecțiunea.",
]

RASPUNSURI_SUSTINERE = [
    "Sunt aici pentru tine, {autor}! Spune-mi ce ai pe suflet.",
    "Te ascult, {autor}. Orice ar fi, o luăm pas cu pas.",
    "Salut, {autor}! Sunt activ și gata de treabă pe server.",
    "Nu ești singur pe server, {autor}. Vorbim când vrei tu.",
]

COMPLIMENTE = [
    "{member}, aduci o energie foarte bună pe server!",
    "{member}, prezența ta face chatul mult mai fain.",
    "{member}, meriți aprecieri pentru felul în care comunici.",
    "{member}, ești o parte importantă din comunitate.",
]

RASPUNSURI_8BALL = [
    "Da, cu siguranță!",
    "Totul indică spre da.",
    "Momentan e neclar, încearcă mai târziu.",
    "Mai bine nu te bazezi pe asta.",
    "Nu, deloc.",
]

PROVOCARI_RAPIDE = [
    "Spune o părere nepopulară, dar pașnică, despre jocuri sau filme.",
    "Care a fost cel mai amuzant moment al tău de săptămâna asta?",
    "Dacă ai putea schimba un singur lucru pe un server, ce ai schimba?",
    "Ce melodie asculți când vrei să te relaxezi sau să te încarci?",
]


class SHDBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)
        self.filtru_activ = True
        self.minute_timeout = MINUTE_TIMEOUT_DEFAULT
        self.avertismente = {}

    async def setup_hook(self):
        await self.tree.sync()


bot = SHDBot()


def contine_limbaj_interzis(text: str) -> bool:
    curat = re.sub(r"[^a-z0-9ăâîșț]+", " ", text.lower())
    cuvinte = set(curat.split())
    return any(cuvant in cuvinte for cuvant in CUVINTE_INTERZISE)


@bot.event
async def on_ready():
    await bot.change_presence(
        activity=discord.Activity(
            type=discord.ActivityType.watching,
            name="chatul | /ajutor",
        )
    )
    print(f"Botul este activ: {bot.user}")


@bot.event
async def on_message(message: discord.Message):
    if message.author.bot or not message.guild:
        return

    if bot.filtru_activ and contine_limbaj_interzis(message.content):
        try:
            await message.delete()
        except discord.Forbidden:
            pass

        uid = message.author.id
        bot.avertismente[uid] = bot.avertismente.get(uid, 0) + 1
        nr_warn = bot.avertismente[uid]

        if isinstance(message.author, discord.Member):
            try:
                durata = timedelta(minutes=bot.minute_timeout)
                await message.author.timeout(durata, reason="Limbaj vulgar / neadecvat")
                text_alerta = (
                    f"{message.author.mention} a primit timeout ({bot.minute_timeout} min) "
                    f"pentru limbaj neadecvat. (Avertisment #{nr_warn})"
                )
            except discord.Forbidden:
                text_alerta = (
                    f"{message.author.mention} a folosit limbaj neadecvat. "
                    f"(Nu am permisiunea să aplic timeout. Avertisment #{nr_warn})"
                )
        else:
            text_alerta = f"{message.author.mention} a folosit limbaj neadecvat. (Avertisment #{nr_warn})"

        await message.channel.send(text_alerta)
        return

    await bot.process_commands(message)


@bot.tree.command(name="ajutor", description="Arată lista comenzilor SHD Bot")
async def ajutor_cmd(interaction: discord.Interaction):
    embed = discord.Embed(
        title="Comenzi SHD Bot",
        description="Bot de protecție chat, moderație, utile și distracție.",
        color=discord.Color.blue(),
    )
    embed.add_field(
        name="Moderație & Filtru",
        value=(
            "`/timeout`, `/untimeout`, `/kick`, `/ban`, `/sterge`, `/sterge_user`, "
            "`/set_timeout`, `/lista_cuvinte`, `/nick`, `/rol_adauga`, `/rol_scoate`"
        ),
        inline=False,
    )
    embed.add_field(
        name="Comunitate & Distracție",
        value=(
            "`/sustinere`, `/sfat`, `/compliment`, `/8ball`, `/zar`, `/moneda`, "
            "`/alege`, `/numar_aleator`, `/vibe`, `/ruleta`, `/provocare`, `/sondaj`, `/ticket`"
        ),
        inline=False,
    )
    embed.add_field(
        name="Info",
        value="`/avatar`, `/status_bot`, `/statusbot`, `/sugestie`",
        inline=False,
    )
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="timeout", description="Aplică timeout unui membru")
@app_commands.describe(membru="Membrul vizat", minute="Durata în minute", motiv="Motivul")
@app_commands.checks.has_permissions(moderate_members=True)
async def timeout_cmd(
    interaction: discord.Interaction,
    membru: discord.Member,
    minute: int = MINUTE_TIMEOUT_DEFAULT,
    motiv: str = "Încălcarea regulilor",
):
    await membru.timeout(timedelta(minutes=minute), reason=motiv)
    await interaction.response.send_message(f"{membru.mention} a primit timeout {minute} min. Motiv: {motiv}")


@bot.tree.command(name="untimeout", description="Scoate timeout-ul unui membru")
@app_commands.describe(membru="Membrul vizat")
@app_commands.checks.has_permissions(moderate_members=True)
async def untimeout_cmd(interaction: discord.Interaction, membru: discord.Member):
    await membru.timeout(None, reason="Timeout scos de moderator")
    await interaction.response.send_message(f"Timeout-ul a fost scos pentru {membru.mention}.")


@bot.tree.command(name="kick", description="Dă kick unui membru")
@app_commands.describe(membru="Membrul vizat", motiv="Motivul")
@app_commands.checks.has_permissions(kick_members=True)
async def kick_cmd(interaction: discord.Interaction, membru: discord.Member, motiv: str = "Fără motiv"):
    await membru.kick(reason=motiv)
    await interaction.response.send_message(f"{membru.mention} a primit kick. Motiv: {motiv}")


@bot.tree.command(name="ban", description="Banează un membru")
@app_commands.describe(membru="Membrul vizat", motiv="Motivul")
@app_commands.checks.has_permissions(ban_members=True)
async def ban_cmd(interaction: discord.Interaction, membru: discord.Member, motiv: str = "Fără motiv"):
    await membru.ban(reason=motiv)
    await interaction.response.send_message(f"{membru.mention} a fost banat. Motiv: {motiv}")


@bot.tree.command(name="sterge", description="Șterge un număr de mesaje din canal")
@app_commands.describe(numar="Numărul de mesaje (1-100)")
@app_commands.checks.has_permissions(manage_messages=True)
async def sterge_cmd(interaction: discord.Interaction, numar: int):
    if numar < 1 or numar > 100:
        await interaction.response.send_message("Alege un număr între 1 și 100.", ephemeral=True)
        return
    sters = await interaction.channel.purge(limit=numar)
    await interaction.response.send_message(f"Am șters {len(sters)} mesaje.", ephemeral=True)


@bot.tree.command(name="sterge_user", description="Șterge mesajele recente ale unui membru")
@app_commands.describe(membru="Membrul vizat", limita="Câte mesaje să verifice (1-100)")
@app_commands.checks.has_permissions(manage_messages=True)
async def sterge_user_cmd(interaction: discord.Interaction, membru: discord.Member, limita: int = 50):
    limita = max(1, min(100, limita))
    await interaction.response.defer(ephemeral=True)
    sterse = await interaction.channel.purge(limit=limita, check=lambda m: m.author.id == membru.id)
    await interaction.followup.send(f"Am șters {len(sterse)} mesaje de la {membru.mention}.", ephemeral=True)


@bot.tree.command(name="sustinere", description="Primești un mesaj de susținere")
async def sustinere_cmd(interaction: discord.Interaction):
    linie = random.choice(RASPUNSURI_SUSTINERE).format(autor=interaction.user.mention)
    await interaction.response.send_message(linie)


@bot.tree.command(name="sfat", description="Primești un sfat util")
async def sfat_cmd(interaction: discord.Interaction):
    sfat = random.choice(SFATURI_SUSTINERE)
    await interaction.response.send_message(sfat)


@bot.tree.command(name="compliment", description="Oferă un compliment")
@app_commands.describe(membru="Membrul căruia îi dai compliment")
async def compliment_cmd(interaction: discord.Interaction, membru: discord.Member):
    text = random.choice(COMPLIMENTE).format(member=membru.mention)
    await interaction.response.send_message(text)


@bot.tree.command(name="8ball", description="Pune o întrebare bilei magice 8ball")
@app_commands.describe(intrebare="Întrebarea ta")
async def eightball_cmd(interaction: discord.Interaction, intrebare: str):
    raspuns = random.choice(RASPUNSURI_8BALL)
    await interaction.response.send_message(f"**Întrebare:** {intrebare}\n**Răspuns:** {raspuns}")


@bot.tree.command(name="zar", description="Aruncă un zar cu 6 fețe")
async def zar_cmd(interaction: discord.Interaction):
    rezultat = random.randint(1, 6)
    await interaction.response.send_message(f"A picat **{rezultat}**.")


@bot.tree.command(name="moneda", description="Dă cu banul (Cap sau Pajură)")
async def moneda_cmd(interaction: discord.Interaction):
    rezultat = random.choice(["Cap", "Pajură"])
    await interaction.response.send_message(f"A ieșit **{rezultat}**.")


@bot.tree.command(name="alege", description="Alege o opțiune dintr-o listă separată prin virgulă")
@app_commands.describe(optiuni="Ex: pizza, paste, burger")
async def alege_cmd(interaction: discord.Interaction, optiuni: str):
    lista = [x.strip() for x in optiuni.split(",") if x.strip()]
    if len(lista) < 2:
        await interaction.response.send_message("Introdu cel puțin două opțiuni separate prin virgulă.", ephemeral=True)
        return
    ales = random.choice(lista)
    await interaction.response.send_message(f"Din opțiunile ({', '.join(lista)}), aleg: **{ales}**.")


@bot.tree.command(name="numar_aleator", description="Generează un număr aleator între două valori")
@app_commands.describe(minim="Valoarea minimă", maxim="Valoarea maximă")
async def numar_aleator_cmd(interaction: discord.Interaction, minim: int, maxim: int):
    if minim >= maxim:
        await interaction.response.send_message("Minimul trebuie să fie mai mic decât maximul.", ephemeral=True)
        return
    ales = random.randint(minim, maxim)
    await interaction.response.send_message(f"Număr ales ({minim}–{maxim}): **{ales}**.")


@bot.tree.command(name="avatar", description="Arată avatarul unui utilizator")
@app_commands.describe(membru="Utilizatorul vizat")
async def avatar_cmd(interaction: discord.Interaction, membru: discord.User | None = None):
    tinta = membru or interaction.user
    embed = discord.Embed(title=f"Avatar - {tinta.display_name}", color=discord.Color.blurple())
    embed.set_image(url=tinta.display_avatar.url)
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="set_timeout", description="Setează durata implicită de timeout (în minute)")
@app_commands.describe(minute="Durata în minute (1-1440)")
@app_commands.checks.has_permissions(moderate_members=True)
async def set_timeout_cmd(interaction: discord.Interaction, minute: int):
    if minute < 1 or minute > 1440:
        await interaction.response.send_message("Alege o valoare între 1 și 1440.", ephemeral=True)
        return
    bot.minute_timeout = minute
    await interaction.response.send_message(f"Durata de timeout a fost setată la **{minute}** minute.")


@bot.tree.command(name="nick", description="Schimbă porecla unui membru")
@app_commands.describe(membru="Membrul vizat", porecla="Noua poreclă")
@app_commands.checks.has_permissions(manage_nicknames=True)
async def nick_cmd(interaction: discord.Interaction, membru: discord.Member, porecla: str):
    await membru.edit(nick=porecla)
    await interaction.response.send_message(f"Porecla pentru {membru.mention} a devenit **{porecla}**.")


@bot.tree.command(name="rol_adauga", description="Adaugă un rol unui membru")
@app_commands.describe(membru="Membrul vizat", rol="Rolul de adăugat")
@app_commands.checks.has_permissions(manage_roles=True)
async def rol_adauga_cmd(interaction: discord.Interaction, membru: discord.Member, rol: discord.Role):
    await membru.add_roles(rol)
    await interaction.response.send_message(f"Rolul **{rol.name}** a fost adăugat lui {membru.mention}.")


@bot.tree.command(name="rol_scoate", description="Scoate un rol de la un membru")
@app_commands.describe(membru="Membrul vizat", rol="Rolul de scos")
@app_commands.checks.has_permissions(manage_roles=True)
async def rol_scoate_cmd(interaction: discord.Interaction, membru: discord.Member, rol: discord.Role):
    await membru.remove_roles(rol)
    await interaction.response.send_message(f"Rolul **{rol.name}** a fost scos de la {membru.mention}.")


@bot.tree.command(name="lista_cuvinte", description="Arată cuvintele din filtrul de limbaj")
@app_commands.checks.has_permissions(manage_messages=True)
async def lista_cuvinte_cmd(interaction: discord.Interaction):
    lista = ", ".join(sorted(CUVINTE_INTERZISE))
    await interaction.response.send_message(f"Cuvinte filtrate ({len(CUVINTE_INTERZISE)}): `{lista}`", ephemeral=True)


@bot.tree.command(name="sondaj", description="Creează un sondaj rapid cu două opțiuni")
@app_commands.describe(intrebare="Întrebarea sondajului")
async def sondaj_cmd(interaction: discord.Interaction, intrebare: str):
    embed = discord.Embed(
        title="Sondaj nou",
        description=intrebare,
        color=discord.Color.gold(),
    )
    embed.set_footer(text=f"Inițiat de {interaction.user.display_name}")
    await interaction.response.send_message(embed=embed)
    mesaj = await interaction.original_response()
    await mesaj.add_reaction("👍")
    await mesaj.add_reaction("👎")


class VibeSelect(discord.ui.Select):
    def __init__(self):
        optiuni = [
            discord.SelectOption(label="Energic", emoji="⚡"),
            discord.SelectOption(label="Chill", emoji="🌿"),
            discord.SelectOption(label="Concentrat", emoji="🎯"),
            discord.SelectOption(label="Obosit", emoji="😴"),
        ]
        super().__init__(placeholder="Alege vibe-ul tău...", options=optiuni)

    async def callback(self, interaction: discord.Interaction):
        aleasa = self.values[0]
        await interaction.response.send_message(f"{interaction.user.mention} este acum în vibe: **{aleasa}**.")


@bot.tree.command(name="vibe", description="Setează-ți starea / vibe-ul")
async def vibe_cmd(interaction: discord.Interaction):
    view = discord.ui.View(timeout=120)
    view.add_item(VibeSelect())
    await interaction.response.send_message("Alege vibe-ul tău:", view=view, ephemeral=True)


@bot.tree.command(name="ruleta", description="Alege aleatoriu un membru non-bot din server")
async def ruleta_cmd(interaction: discord.Interaction):
    if not interaction.guild:
        await interaction.response.send_message("Funcționează doar pe un server.", ephemeral=True)
        return
    membri = [m for m in interaction.guild.members if not m.bot]
    if not membri:
        await interaction.response.send_message("Nu am găsit membri eligibili.", ephemeral=True)
        return
    ales = random.choice(membri)
    await interaction.response.send_message(f"Ruleta s-a oprit pe {ales.mention}!")


class ProvocareView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=180)

    @discord.ui.button(label="Altă provocare", style=discord.ButtonStyle.primary)
    async def alta_provocare(self, interaction: discord.Interaction, button: discord.ui.Button):
        text_prov = random.choice(PROVOCARI_RAPIDE)
        await interaction.response.edit_message(content=f"**Provocare:** {text_prov}", view=self)


@bot.tree.command(name="provocare", description="Primești o provocare sau întrebare de discuție")
async def provocare_cmd(interaction: discord.Interaction):
    text_prov = random.choice(PROVOCARI_RAPIDE)
    await interaction.response.send_message(
        f"{interaction.user.mention} — **Provocare:** {text_prov}",
        view=ProvocareView(),
    )


@bot.tree.command(name="ticket", description="Deschide un thread privat pentru suport")
async def ticket_cmd(interaction: discord.Interaction):
    if not isinstance(interaction.channel, discord.TextChannel):
        await interaction.response.send_message("Folosește comanda într-un canal text.", ephemeral=True)
        return
    thread = await interaction.channel.create_thread(
        name=f"ticket-{interaction.user.name[:20]}",
        type=discord.ChannelType.private_thread,
        invitable=False,
    )
    await thread.add_user(interaction.user)
    await thread.send(f"Salut {interaction.user.mention}! Descrie aici problema ta.")
    await interaction.response.send_message(f"Am deschis ticket-ul {thread.mention}.", ephemeral=True)


@bot.tree.command(name="status_bot", description="Arată starea curentă a botului")
async def status_bot_cmd(interaction: discord.Interaction):
    stare_filtru = "Activ" if bot.filtru_activ else "Oprit"
    embed = discord.Embed(title="Status SHD Bot", color=discord.Color.green())
    embed.add_field(name="Filtru limbaj", value=stare_filtru, inline=True)
    embed.add_field(name="Timeout implicit", value=f"{bot.minute_timeout} min", inline=True)
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="statusbot", description="Arată statusul live al botului")
async def statusbot_cmd(interaction: discord.Interaction):
    embed = discord.Embed(title="Status - SHD Bot", color=discord.Color.teal())
    embed.add_field(name="Filtru moderare", value="Activ" if bot.filtru_activ else "Oprit", inline=True)
    embed.add_field(name="Durată timeout", value=f"{bot.minute_timeout} min", inline=True)
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="sugestie", description="Trimite o sugestie pe server")
@app_commands.describe(text="Ideea sau sugestia ta")
async def sugestie_cmd(interaction: discord.Interaction, text: str):
    embed = discord.Embed(title="Sugestie nouă", description=text, color=discord.Color.teal())
    embed.set_footer(text=f"Trimisă de {interaction.user.display_name}")
    await interaction.response.send_message(embed=embed)


token = os.getenv("DISCORD_TOKEN") or os.getenv("BOT_TOKEN")
if not token:
    raise RuntimeError("Setează variabila de mediu DISCORD_TOKEN înainte de a porni bot.py.")

bot.run(token)
cd ~/SHD-BOT-
git pull origin main
export ADMIN_USER_ID="508218475328831488"
python -m py_compile bot.py && python bot.py
CODURI_ASCUNSE_DEFAULT = {
    "pula", "puli", "pizda", "pizde", "coaie", "fut", "fute", "futut", "muie",
    "curva", "curve", "cacat", "dracu", "mortii", "tigan", "tigani", "boschetar",
    "imbecil", "prost", "proasta", "jeg", "jegos", "gunoi", "retardat", "idioti",
    "fuck", "fucker", "bitch", "shit", "asshole", "dick", "pussy", "whore", "slut", "retard",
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


def curata_codat(text: str) -> str:
    s = text.lower()
    s = s.replace("ă", "a").replace("â", "a").replace("î", "i").replace("ș", "s").replace("ț", "t")
    s = s.translate(LEET_MAP)
    s = s.replace("ph", "f").replace("ks", "x").replace("sh", "s")
    # Scoate tot ce nu e litera sau cifra (prinde p.u.l.a, p-u-l-a, p_u_l_a, p u l a)
    s = re.sub(r"[^a-z0-9]+", "", s)
    # Reduce literele lipite repetate de mai mult de 2 ori (ex: puuuula -> puula)
    s = re.sub(r"([a-z0-9])\1{2,}", r"\1\1", s)
    return s


def gaseste_mesaj_codat(text: str, lista_coduri: set[str]) -> list[str]:
    # Verificam doar daca exista simboluri/spatii/cifre suspecte sau incercari de codare
    are_caractere_codate = bool(re.search(r"[0-9!@$|+*._\-/\\]", text)) or bool(
        re.search(r"(?:\b[a-zA-Z]\s+){2,}[a-zA-Z]\b", text)
    )
    if not are_caractere_codate:
        return []

    compact = curata_codat(text)
    gasite = []
    for cod in sorted(lista_coduri):
        cod_curat = curata_codat(cod)
        if len(cod_curat) >= 4 and cod_curat in compact:
            gasite.append(cod)
    return gasite
self.coduri_ascunse: set[str] = set(CODURI_ASCUNSE_DEFAULT)
gasite_codate = gaseste_mesaj_codat(message.content, bot.coduri_ascunse)
if gasite_codate:
    coduri_text = ", ".join(f"`{w}`" for w in gasite_codate)
    motiv = f"Mesaj codat / ocolire filtru: {', '.join(gasite_codate)}"

    try:
        await message.delete()
    except discord.Forbidden:
        pass

    uid = message.author.id
    bot.avertismente.setdefault(uid, []).append(f"Codat ({', '.join(gasite_codate)})")
    nr_warn = len(bot.avertismente[uid])

    sanctiune_text = f"Avertisment #{nr_warn}"
    if isinstance(message.author, discord.Member):
        try:
            durata = timedelta(minutes=bot.minute_timeout)
            await message.author.timeout(durata, reason=motiv)
            sanctiune_text = f"Timeout {bot.minute_timeout} min (Avertisment #{nr_warn})"
        except discord.Forbidden:
            sanctiune_text = f"Fără permisiune timeout (Avertisment #{nr_warn})"

    dm_user_ok = await bot.trimite_dm_sigur(
        message.author,
        f"⚠️ Ai primit sancțiune pe serverul **{message.guild.name}** pentru **mesaj codat**.\n"
        f"**Motiv:** {motiv}\n"
        f"**Forma / cuvântul codat detectat:** {coduri_text}\n"
        f"**Sancțiune:** {sanctiune_text}",
    )

    extras_dm = "" if dm_user_ok else "\n*(Nu i-am putut trimite DM utilizatorului — are mesajele private blocate.)*"
    await bot.notifica_admin_pv(
        f"🕵️ **Alertă mesaj codat pe {message.guild.name}** (#{message.channel.name})\n"
        f"**Utilizator:** {message.author} (`{message.author.id}`)\n"
        f"**Forma codată detectată:** {coduri_text}\n"
        f"**Sancțiune aplicată:** {sanctiune_text}\n"
        f"**Mesaj original:** {message.content[:500]}{extras_dm}"
    )

    await message.channel.send(
        f"{message.author.mention} a primit **{sanctiune_text}** pentru **mesaj codat**.\n"
        f"**Motiv:** {motiv} | **Detectat:** {coduri_text}"
    )
    return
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

MINUTE_TIMEOUT_DEFAULT = 5
XP_FILE = Path("xp_data.json")
XP_PER_LEVEL = 100
COOLDOWN_CHAT_SEC = 20
COOLDOWN_VC_SEC = 60

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_CLIENT = genai.Client(api_key=GEMINI_API_KEY) if (genai and GEMINI_API_KEY) else None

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

SFATURI_SUSTINERE = [
    "Ia o pauză scurtă de la ecran și respiră adânc câteva secunde.",
    "Fii blând cu tine și cu ceilalți: un pas mic înainte tot contează.",
    "Dacă ai o zi grea, spune pe scurt ce te apasă — nu trebuie să duci totul singur.",
    "Progresul mic, făcut zi de zi, contează mai mult decât perfecțiunea.",
]

RASPUNSURI_SUSTINERE = [
    "Sunt aici pentru tine, {autor}! Spune-mi ce ai pe suflet.",
    "Te ascult, {autor}. Orice ar fi, o luăm pas cu pas.",
    "Salut, {autor}! Sunt activ și gata de treabă pe server.",
    "Nu ești singur pe server, {autor}. Vorbim când vrei tu.",
]

REPLICI_NATURALE_CHAT = [
    "Sunt pe fază, {autor}! Despre ce povestim azi?",
    "Hai că stau și eu pe lângă voi, {autor}. Ce mai merge?",
    "Îmi place atmosfera de pe chat, {autor}! Ce mai e nou?",
    "Te aud, {autor}! Zi-mi, la ce te gândești acum?",
]

COMPLIMENTE = [
    "{member}, aduci o energie foarte bună pe server!",
    "{member}, prezența ta face chatul mult mai fain.",
    "{member}, meriți aprecieri pentru felul în care comunici.",
    "{member}, ești o parte importantă din comunitate.",
]

RASPUNSURI_8BALL = [
    "Da, cu siguranță!",
    "Totul indică spre da.",
    "Momentan e neclar, încearcă mai târziu.",
    "Mai bine nu te bazezi pe asta.",
    "Nu, deloc.",
]

PROVOCARI_RAPIDE = [
    "Spune o părere nepopulară, dar pașnică, despre jocuri sau filme.",
    "Care a fost cel mai amuzant moment al tău de săptămâna asta?",
    "Dacă ai putea schimba un singur lucru pe un server, ce ai schimba?",
    "Ce melodie asculți când vrei să te relaxezi sau să te încarci?",
]


def parse_admin_id() -> int | None:
    raw = (os.getenv("ADMIN_USER_ID") or os.getenv("OWNER_ID") or "508218475328831488").strip()
    if raw.isdigit():
        return int(raw)
    return None


def _incarca_xp_db() -> dict:
    if not XP_FILE.exists():
        return {}
    try:
        data = json.loads(XP_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _salveaza_xp_db(data: dict) -> None:
    try:
        XP_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    except Exception as exc:
        print(f"[SHD BOT] Eroare la salvarea xp_data.json: {exc}")


XP_DB: dict = _incarca_xp_db()


def _get_user_xp_record(user_id: int) -> dict:
    key = str(user_id)
    if key not in XP_DB:
        XP_DB[key] = {"chat_xp": 0, "vc_xp": 0}
    rec = XP_DB[key]
    rec.setdefault("chat_xp", 0)
    rec.setdefault("vc_xp", 0)
    return rec


def xp_to_level(xp: int) -> int:
    return max(0, int(xp) // XP_PER_LEVEL)


def adauga_xp(user_id: int, mod: str, cantitate: int) -> tuple[int, int, bool]:
    rec = _get_user_xp_record(user_id)
    camp = "chat_xp" if mod == "chat" else "vc_xp"
    vechi_xp = int(rec[camp])
    vechi_lv = xp_to_level(vechi_xp)
    nou_xp = max(0, vechi_xp + int(cantitate))
    rec[camp] = nou_xp
    nou_lv = xp_to_level(nou_xp)
    _salveaza_xp_db(XP_DB)
    return nou_xp, nou_lv, nou_lv > vechi_lv


class SHDBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)
        self.filtru_activ = True
        self.minute_timeout = MINUTE_TIMEOUT_DEFAULT
        self.avertismente: dict[int, list[str]] = {}
        self.coduri_ascunse: set[str] = set()
        self.admin_id: int | None = parse_admin_id()
        self.last_chat_xp: dict[int, float] = {}
        self.last_bot_reply: dict[int, float]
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

MINUTE_TIMEOUT_DEFAULT = 5
XP_FILE = Path("xp_data.json")
XP_PER_LEVEL = 100
COOLDOWN_CHAT_SEC = 20
COOLDOWN_VC_SEC = 60

GEMINI_API_KEY = (os.getenv("GEMINI_API_KEY") or os.getenv("GEMINI_TOKEN") or "").strip()
GEMINI_CLIENT = genai.Client(api_key=GEMINI_API_KEY) if (genai and GEMINI_API_KEY) else None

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

SFATURI_SUSTINERE = [
    "Ia o pauză scurtă de la ecran, bea un pahar cu apă și respiră adânc de câteva ori — nu trebuie să rezolvi totul dintr-odată.",
    "Fii blând cu tine și cu ceilalți: chiar și un pas mic făcut azi contează mai mult decât să stai pe loc.",
    "Dacă ai o zi mai încărcată sau te apasă ceva, spune pe scurt aici pe chat — suntem o comunitate și mai stăm de vorbă.",
    "Nu te compara cu zilele bune ale altora; fiecare are ritmul lui, iar progresul constant face diferența.",
]

RASPUNSURI_SUSTINERE = [
    "Sunt aici pentru tine, {autor}! Spune-mi ce ai pe suflet sau ce te frământă, și o luăm pas cu pas.",
    "Te ascult cu atenție, {autor}. Orice ar fi, nu ești singur pe server — povestește-mi cum e ziua ta.",
    "Salut, {autor}! Sunt activ, sunt pe chat și gata să stăm de vorbă despre orice ai chef.",
    "Hai că sunt aici, {autor}. Dacă vrei doar să te descarci sau să schimbi vorba, zi-mi liniștit.",
]

REPLICI_NATURALE_CHAT = [
    "Sunt pe fază, {autor}! Stăm la povești pe server — despre ce discutăm azi, la ce lucrezi sau ce te mai binedispune?",
    "Hai că sunt și eu prin zonă, {autor}. Ce mai merge pe la tine, ai avut o zi liniștită sau mai agitată?",
    "Îmi place când e viață pe chat, {autor}! Zi-mi, la ce te gândești acum sau ce subiect deschidem?",
    "Te aud, {autor}! Sunt gata de conversație — spune-mi ce ai în minte și povestim pe îndelete.",
]

COMPLIMENTE = [
    "{member}, aduci o energie foarte bună pe server și se simte în felul în care vorbești cu ceilalți!",
    "{member}, prezența ta face chatul mult mai fain și mai prietenos pentru toată lumea.",
    "{member}, meriți aprecieri pentru felul în care comunici și contribui la atmosfera de aici.",
    "{member}, ești o parte importantă din comunitate — continuă tot așa!",
]

RASPUNSURI_8BALL = [
    "Da, cu siguranță — semnele arată foarte clar în direcția asta.",
    "Totul indică spre da, dar merită să fii atent la detalii.",
    "Momentan e cam neclar; mai lasă puțin timp și întreabă din nou.",
    "Mai bine nu te bazezi pe asta acum, s-ar putea să se schimbe planurile.",
    "Nu prea pare să meargă în direcția asta de data aceasta.",
]

PROVOCARI_RAPIDE = [
    "Spune o părere nepopulară, dar pașnică, despre jocuri, filme sau muzică — și de ce crezi asta.",
    "Care a fost cel mai amuzant sau neașteptat moment al tău de săptămâna asta?",
    "Dacă ai putea adăuga o regulă sau o idee nouă pe un server, care ar fi aceea?",
    "Ce melodie sau playlist asculți când vrei să te relaxezi sau să te încarci cu energie?",
]


def parse_admin_id() -> int | None:
    raw = (os.getenv("ADMIN_USER_ID") or os.getenv("OWNER_ID") or "508218475328831488").strip()
    if raw.isdigit():
        return int(raw)
    return None


def _incarca_xp_db() -> dict:
    if not XP_FILE.exists():
        return {}
    try:
        data = json.loads(XP_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _salveaza_xp_db(data: dict) -> None:
    try:
        XP_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    except Exception as exc:
        print(f"[SHD BOT] Eroare la salvarea xp_data.json: {exc}")


XP_DB: dict = _incarca_xp_db()


def _get_user_xp_record(user_id: int) -> dict:
    key = str(user_id)
    if key not in XP_DB:
        XP_DB[key] = {"chat_xp": 0, "vc_xp": 0}
    rec = XP_DB[key]
    rec.setdefault("chat_xp", 0)
    rec.setdefault("vc_xp", 0)
    return rec


def xp_to_level(xp: int) -> int:
    return max(0, int(xp) // XP_PER_LEVEL)


def adauga_xp(user_id: int, mod: str, cantitate: int) -> tuple[int, int, bool]:
    rec = _get_user_xp_record(user_id)
    camp = "chat_xp" if mod == "chat" else "vc_xp"
    vechi_xp = int(rec[camp])
    vechi_lv = xp_to_level(vechi_xp)
    nou_xp = max(0, vechi_xp + int(cantitate))
    rec[camp] = nou_xp
    nou_lv = xp_to_level(nou_xp)
    _salveaza_xp_db(XP_DB)
    return nou_xp, nou_lv, nou_lv > vechi_lv


class SHDBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)
        self.filtru_activ = True
        self.minute_timeout = MINUTE_TIMEOUT_DEFAULT
        self.avertismente: dict[int, list[str]] = {}
        self.coduri_ascunse: set[str] = set()
        self.admin_id: int | None = parse_admin_id()
        self.last_chat_xp: dict[int, float] = {}
        self.last_bot_reply: dict[int, float] = {}
        self.vc_tasks: dict[tuple[int, int], asyncio.Task] = {}

    async def setup_hook(self):
        await self.tree.sync()

    async def trimite_dm_sigur(self, user: discord.abc.Snowflake, text: str) -> bool:
        try:
            target = user if isinstance(user, (discord.User, discord.Member)) else await self.fetch_user(user.id)
            await target.send(text)
            return True
        except (discord.Forbidden, discord.HTTPException):
            return False

    async def notifica_admin_pv(self, text: str) -> None:
        if not self.admin_id:
            return
        try:
            admin_user = await self.fetch_user(self.admin_id)
            await admin_user.send(text)
        except (discord.Forbidden, discord.HTTPException):
            pass


bot = SHDBot()


def curata_codat(text: str) -> str:
    s = text.lower()
    s = s.replace("ă", "a").replace("â", "a").replace("î", "i").replace("ș", "s").replace("ț", "t")
    s = s.translate(LEET_MAP)
    s = s.replace("ph", "f").replace("ks", "x").replace("sh", "s")
    s = re.sub(r"[^a-z0-9]+", "", s)
    s = re.sub(r"([a-z0-9])\1{2,}", r"\1\1", s)
    return s


def gaseste_mesaj_codat(text: str, lista_coduri: set[str]) -> list[str]:
    if not lista_coduri:
        return []
    are_caractere_codate = bool(re.search(r"[0-9!@$|+*._\-/\\]", text)) or bool(
        re.search(r"(?:\b[a-zA-Z]\s+){2,}[a-zA-Z]\b", text)
    )
    if not are_caractere_codate:
        return []

    compact = curata_codat(text)
    gasite = []
    for cod in sorted(lista_coduri):
        cod_curat = curata_codat(cod)
        if len(cod_curat) >= 3 and cod_curat in compact:
            gasite.append(cod)
    return gasite


def _apeleaza_gemini_sync(prompt: str) -> str:
    if not GEMINI_CLIENT:
        return ""
    resp = GEMINI_CLIENT.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )
    return (getattr(resp, "text", None) or "").strip()


async def raspunde_cu_membrii(message: discord.Message) -> None:
    continut = message.content.strip()
    if not continut or continut.startswith("/"):
        return

    este_mentionat = bot.user is not None and (
        bot.user.mentioned_in(message)
        or f"@{bot.user.name.lower()}" in continut.lower()
        or "shd" in continut.lower()
    )
    lower = continut.lower()
    este_salut = any(k in lower for k in ("salut", "bună", "buna", "hello", "hey", "ce faci", "ce mai faci", "povestim"))

    if not este_mentionat and not este_salut:
        return

    acum = time.monotonic()
    ultim = bot.last_bot_reply.get(message.channel.id, 0.0)
    if not este_mentionat and (acum - ultim) < 25:
        return

    bot.last_bot_reply[message.channel.id] = acum

    if GEMINI_CLIENT:
        try:
            nume_sv = message.guild.name if message.guild else "server"
            prompt = (
                f"Ești SHD Bot, un membru/asistent prietenos, cald și natural pe serverul Discord '{nume_sv}'. "
                f"Vorbește în română, răspunde mai detaliat și mai cursiv (2-4 propoziții), cu un ton prietenos și relaxat, "
                f"fără să inventezi comenzi care nu există și fără limbaj vulgar. "
                f"Utilizatorul {message.author.display_name} spune: {continut}"
            )
            rasp = await asyncio.to_thread(_apeleaza_gemini_sync, prompt)
            if rasp:
                await message.reply(rasp[:1800], mention_author=False)
                return
        except Exception as exc:
            print(f"[SHD BOT] Gemini fallback: {exc}")

    if "ajutor" in lower or "comenzi" in lower:
        await message.reply(
            f"Salut, {message.author.mention}! Poți folosi comenzile mele direct cu `/` — începe cu `/ajutor` ca să vezi toată lista, iar dacă vrei să stăm la povești, sunt aici.",
            mention_author=False,
        )
        return

    if este_salut:
        linie = random.choice(RASPUNSURI_SUSTINERE).format(autor=message.author.mention)
        await message.reply(linie, mention_author=False)
        return

    linie = random.choice(REPLICI_NATURALE_CHAT).format(autor=message.author.mention)
    await message.reply(linie, mention_author=False)


async def _bucla_vc_xp(member: discord.Member, channel_id: int) -> None:
    key = (member.guild.id, member.id)
    try:
        while True:
            await asyncio.sleep(COOLDOWN_VC_SEC)
            guild = member.guild
            fresh = guild.get_member(member.id)
            if not fresh or not fresh.voice or not fresh.voice.channel or fresh.voice.channel.id != channel_id:
                break
            if fresh.voice.self_deaf or fresh.voice.deaf:
                continue
            activi = [m for m in fresh.voice.channel.members if not m.bot and not m.voice.self_deaf and not m.voice.deaf]
            if len(activi) < 2:
                continue
            _, nou_lv, a_urcat = adauga_xp(fresh.id, "vc", 10)
            if a_urcat:
                try:
                    await fresh.send(f"🎉 Ai urcat la **Nivelul {nou_lv} (VC)** pe **{guild.name}**!")
                except Exception:
                    pass
    except asyncio.CancelledError:
        pass
    finally:
        bot.vc_tasks.pop(key, None)


@bot.event
async def on_voice_state_update(member: discord.Member, before: discord.VoiceState, after: discord.VoiceState):
    if member.bot:
        return
    key = (member.guild.id, member.id)
    in_vc_acum = bool(after.channel)
    era_in_vc = bool(before.channel)

    if in_vc_acum and not era_in_vc and key not in bot.vc_tasks:
        bot.vc_tasks[key] = asyncio.create_task(_bucla_vc_xp(member, after.channel.id))
    elif not in_vc_acum and era_in_vc and key in bot.vc_tasks:
        bot.vc_tasks[key].cancel()


@bot.event
async def on_ready():
    await bot.change_presence(
        activity=discord.Activity(
            type=discord.ActivityType.watching,
            name="chatul | /ajutor",
        )
    )
    print(f"Botul este activ: {bot.user} | Gemini activ: {bool(GEMINI_CLIENT)}")


@bot.event
async def on_message(message: discord.Message):
    if message.author.bot or not message.guild:
        return

    if bot.filtru_activ:
        gasite_codate = gaseste_mesaj_codat(message.content, bot.coduri_ascunse)
        if gasite_codate:
            coduri_text = ", ".join(f"`{w}`" for w in gasite_codate)
            motiv = f"Mesaj codat / ocolire filtru: {', '.join(gasite_codate)}"

            try:
                await message.delete()
            except discord.Forbidden:
                pass

            uid = message.author.id
            bot.avertismente.setdefault(uid, []).append(motiv)
            nr_warn = len(bot.avertismente[uid])

            sanctiune_text = f"Avertisment #{nr_warn}"
            if isinstance(message.author, discord.Member):
                try:
                    durata = timedelta(minutes=bot.minute_timeout)
                    await message.author.timeout(durata, reason=motiv)
                    sanctiune_text = f"Timeout {bot.minute_timeout} min (Avertisment #{nr_warn})"
                except discord.Forbidden:
                    sanctiune_text = f"Fără permisiune timeout (Avertisment #{nr_warn})"

            dm_user_ok = await bot.trimite_dm_sigur(
                message.author,
                f"⚠️ Ai primit sancțiune pe serverul **{message.guild.name}**.\n"
                f"**Motiv:** {motiv}\n"
                f"**Forma codată detectată:** {coduri_text}\n"
                f"**Sancțiune:** {sanctiune_text}",
            )

            extras_dm = "" if dm_user_ok else "\n*(Nu i-am putut trimite DM utilizatorului — are mesajele private blocate.)*"
            await bot.notifica_admin_pv(
                f"🕵️ **Alertă mesaj codat pe {message.guild.name}** (#{message.channel.name})\n"
                f"**Utilizator:** {message.author} (`{message.author.id}`)\n"
                f"**Detectat:** {coduri_text}\n"
                f"**Sancțiune aplicată:** {sanctiune_text}\n"
                f"**Mesaj original:** {message.content[:500]}{extras_dm}"
            )

            await message.channel.send(
                f"{message.author.mention} a primit **{sanctiune_text}**.\n"
                f"**Motiv:** {motiv} | **Detectat:** {coduri_text}"
            )
            return

    acum = time.monotonic()
    if (acum - bot.last_chat_xp.get(message.author.id, 0.0)) >= COOLDOWN_CHAT_SEC:
        bot.last_chat_xp[message.author.id] = acum
        _, nou_lv, a_urcat = adauga_xp(message.author.id, "chat", 15)
        if a_urcat:
            await message.channel.send(f"🎉 {message.author.mention} a urcat la **Nivelul {nou_lv} (Chat)**!")

    await raspunde_cu_membrii(message)
    await bot.process_commands(message)


@bot.tree.command(name="ajutor", description="Arată lista comenzilor SHD Bot")
async def ajutor_cmd(interaction: discord.Interaction):
    embed = discord.Embed(
        title="Comenzi SHD Bot",
        description="Bot de conversație, XP, protecție chat, moderație, utile și distracție.",
        color=discord.Color.blue(),
    )
    embed.add_field(
        name="Moderație & Mesaje Codate",
        value=(
            "`/timeout`, `/untimeout`, `/kick`, `/ban`, `/sterge`, `/sterge_user`, "
            "`/set_timeout`, `/filtru_toggle`, `/cod_adauga`, `/cod_sterge`, `/cod_lista`, `/verifica_cod`, "
            "`/nick`, `/rol_adauga`, `/rol_scoate`"
        ),
        inline=False,
    )
    embed.add_field(
        name="Comunitate, XP & Distracție",
        value=(
            "`/nivel`, `/sustinere`, `/sfat`, `/compliment`, `/8ball`, `/zar`, `/moneda`, "
            "`/alege`, `/numar_aleator`, `/vibe`, `/ruleta`, `/provocare`, `/sondaj`, `/ticket`"
        ),
        inline=False,
    )
    embed.add_field(
        name="Info",
        value="`/avatar`, `/status_bot`, `/statusbot`, `/sugestie`",
        inline=False,
    )
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="nivel", description="Arată nivelul și XP-ul pe chat și voice")
@app_commands.describe(membru="Membrul vizat (opțional)")
async def nivel_cmd(interaction: discord.Interaction, membru: discord.User | None = None):
    tinta = membru or interaction.user
    rec = _get_user_xp_record(tinta.id)
    chat_xp = int(rec["chat_xp"])
    vc_xp = int(rec["vc_xp"])
    embed = discord.Embed(title=f"Nivel & XP — {tinta.display_name}", color=discord.Color.gold())
    embed.add_field(name="💬 Chat", value=f"Nivel **{xp_to_level(chat_xp)}** ({chat_xp} XP)", inline=True)
    embed.add_field(name="🎙️ Voice", value=f"Nivel **{xp_to_level(vc_xp)}** ({vc_xp} XP)", inline=True)
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="timeout", description="Aplică timeout unui membru")
@app_commands.describe(membru="Membrul vizat", minute="Durata în minute", motiv="Motivul")
@app_commands.checks.has_permissions(moderate_members=True)
async def timeout_cmd(
    interaction: discord.Interaction,
    membru: discord.Member,
    minute: int = MINUTE_TIMEOUT_DEFAULT,
    motiv: str = "Încălcarea regulilor",
):
    await membru.timeout(timedelta(minutes=minute), reason=motiv)
    await bot.trimite_dm_sigur(
        membru,
        f"⏳ Ai primit **timeout ({minute} min)** pe **{interaction.guild.name if interaction.guild else 'server'}**.\n"
        f"**Motiv:** {motiv}",
    )
    await bot.notifica_admin_pv(
        f"⏳ **Timeout** aplicat lui {membru} (`{membru.id}`) — **{minute} min**.\n"
        f"**Motiv:** {motiv}\n**De către:** {interaction.user}"
    )
    await interaction.response.send_message(f"{membru.mention} a primit timeout {minute} min. Motiv: {motiv}")


@bot.tree.command(name="untimeout", description="Scoate timeout-ul unui membru")
@app_commands.describe(membru="Membrul vizat")
@app_commands.checks.has_permissions(moderate_members=True)
async def untimeout_cmd(interaction: discord.Interaction, membru: discord.Member):
    await membru.timeout(None, reason="Timeout scos de moderator")
    await bot.trimite_dm_sigur(
        membru,
        f"✅ Timeout-ul tău de pe **{interaction.guild.name if interaction.guild else 'server'}** a fost scos.",
    )
    await interaction.response.send_message(f"Timeout-ul a fost scos pentru {membru.mention}.")


@bot.tree.command(name="kick", description="Dă kick unui membru")
@app_commands.describe(membru="Membrul vizat", motiv="Motivul")
@app_commands.checks.has_permissions(kick_members=True)
async def kick_cmd(interaction: discord.Interaction, membru: discord.Member, motiv: str = "Fără motiv"):
    await bot.trimite_dm_sigur(
        membru,
        f"👢 Ai primit **kick** de pe **{interaction.guild.name if interaction.guild else 'server'}**.\n"
        f"**Motiv:** {motiv}",
    )
    await membru.kick(reason=motiv)
    await bot.notifica_admin_pv(
        f"👢 **Kick** aplicat lui {membru} (`{membru.id}`).\n"
        f"**Motiv:** {motiv}\n**De către:** {interaction.user}"
    )
    await interaction.response.send_message(f"{membru.mention} a primit kick. Motiv: {motiv}")


@bot.tree.command(name="ban", description="Banează un membru")
@app_commands.describe(membru="Membrul vizat", motiv="Motivul")
@app_commands.checks.has_permissions(ban_members=True)
async def ban_cmd(interaction: discord.Interaction, membru: discord.Member, motiv: str = "Fără motiv"):
    await bot.trimite_dm_sigur(
        membru,
        f"🔨 Ai primit **ban** pe **{interaction.guild.name if interaction.guild else 'server'}**.\n"
        f"**Motiv:** {motiv}",
    )
    await membru.ban(reason=motiv)
    await bot.notifica_admin_pv(
        f"🔨 **Ban** aplicat lui {membru} (`{membru.id}`).\n"
        f"**Motiv:** {motiv}\n**De către:** {interaction.user}"
    )
    await interaction.response.send_message(f"{membru.mention} a fost banat. Motiv: {motiv}")


@bot.tree.command(name="sterge", description="Șterge un număr de mesaje din canal")
@app_commands.describe(numar="Numărul de mesaje (1-100)")
@app_commands.checks.has_permissions(manage_messages=True)
async def sterge_cmd(interaction: discord.Interaction, numar: int):
    if numar < 1 or numar > 100:
        await interaction.response.send_message("Alege un număr între 1 și 100.", ephemeral=True)
        return
    sters = await interaction.channel.purge(limit=numar)
    await interaction.response.send_message(f"Am șters {len(sters)} mesaje.", ephemeral=True)


@bot.tree.command(name="sterge_user", description="Șterge mesajele recente ale unui membru")
@app_commands.describe(membru="Membrul vizat", limita="Câte mesaje să verifice (1-100)")
@app_commands.cimport asyncio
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

MINUTE_TIMEOUT_DEFAULT = 5
XP_FILE = Path("xp_data.json")
XP_PER_LEVEL = 100
COOLDOWN_CHAT_SEC = 20
COOLDOWN_VC_SEC = 60
CREATOR_ID_DEFAULT = 508218475328831488

GEMINI_API_KEY = (os.getenv("GEMINI_API_KEY") or os.getenv("GEMINI_TOKEN") or "").strip()
GEMINI_CLIENT = genai.Client(api_key=GEMINI_API_KEY) if (genai and GEMINI_API_KEY) else None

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

SFATURI_SUSTINERE = [
    "Ia o pauză scurtă de la ecran, bea un pahar cu apă și respiră adânc de câteva ori — nu trebuie să rezolvi totul dintr-odată și ai tot timpul din lume să îți pui gândurile în ordine.",
    "Fii blând cu tine și cu ceilalți: chiar și un pas mic făcut azi contează mai mult decât să stai pe loc sau să te stresezi că nu iese totul perfect din prima.",
    "Dacă ai o zi mai încărcată sau te apasă ceva, spune pe scurt aici pe chat — suntem o comunitate unită, stăm de vorbă și mai destindem atmosfera împreună.",
    "Nu te compara cu zilele bune ale altora; fiecare are ritmul lui, iar consecvența și răbdarea aduc cele mai bune rezultate pe termen lung.",
]

RASPUNSURI_SUSTINERE = [
    "Sunt aici pentru tine, {autor}! Spune-mi ce ai pe suflet sau ce te frământă, și o luăm pas cu pas, fără grabă și fără judecată.",
    "Te ascult cu atenție, {autor}. Orice ar fi, nu ești singur pe server — povestește-mi cum a fost ziua ta și ce îți mai trece prin gând.",
    "Salut, {autor}! Sunt activ, sunt pe chat și gata să stăm la povești despre orice ai chef, fie că e vorba de o zi bună sau de una mai grea.",
    "Hai că sunt aici, {autor}. Dacă vrei doar să te descarci, să schimbi vorba sau să râdem puțin pe chat, zi-mi liniștit și povestim pe îndelete.",
]

REPLICI_NATURALE_CHAT = [
    "Sunt pe fază, {autor}! Stăm la povești pe server — despre ce discutăm azi, la ce lucrezi sau ce te mai binedispune în perioada asta?",
    "Hai că sunt și eu prin zonă, {autor}. Ce mai merge pe la tine, ai avut o zi liniștită sau mai agitată și ce planuri ai pentru restul zilei?",
    "Îmi place când e viață și atmosferă faină pe chat, {autor}! Zi-mi, la ce te gândești acum sau ce subiect deschidem ca să intre mai multă lume în vorbă?",
    "Te aud, {autor}! Sunt gata de conversație pe îndelete — spune-mi ce ai în minte, ce mai joci sau ce mai asculți și povestim frumos.",
]

COMPLIMENTE = [
    "{member}, aduci o energie foarte bună pe server și se simte în felul în care vorbești cu ceilalți și contribui la discuții!",
    "{member}, prezența ta face chatul mult mai fain, mai viu și mai prietenos pentru toată lumea de aici.",
    "{member}, meriți aprecieri pentru felul în care comunici, glumești și aduci o notă plăcută în comunitate.",
    "{member}, ești o parte importantă din comunitatea asta — continuă tot așa și mai hai pe la povești!",
]

RASPUNSURI_8BALL = [
    "Da, cu siguranță — semnele arată foarte clar în direcția asta, așa că merită să ai încredere.",
    "Totul indică spre da, dar merită să fii atent la detalii și să nu te grăbești aiurea.",
    "Momentan e cam neclar; mai lasă puțin timp să se așeze lucrurile și mai întreabă o dată.",
    "Mai bine nu te bazezi pe asta acum, s-ar putea să se schimbe planurile pe parcurs.",
    "Nu prea pare să meargă în direcția asta de data aceasta, dar poți încerca o altă abordare.",
]

PROVOCARI_RAPIDE = [
    "Spune o părere nepopulară, dar pașnică, despre jocuri, filme sau muzică — și explică pe scurt de ce crezi asta.",
    "Care a fost cel mai amuzant sau neașteptat moment al tău de săptămâna asta și cum s-a terminat?",
    "Dacă ai putea adăuga o regulă, un canal sau o idee nouă pe server, care ar fi aceea și de ce?",
    "Ce melodie, artist sau playlist asculți când vrei să te relaxezi sau să te încarci cu energie?",
]


def parse_admin_id() -> int | None:
    raw = (os.getenv("ADMIN_USER_ID") or os.getenv("OWNER_ID") or str(CREATOR_ID_DEFAULT)).strip()
    if raw.isdigit():
        return int(raw)
    return CREATOR_ID_DEFAULT


def _incarca_xp_db() -> dict:
    if not XP_FILE.exists():
        return {}
    try:
        data = json.loads(XP_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _salveaza_xp_db(data: dict) -> None:
    try:
        XP_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    except Exception as exc:
        print(f"[SHD BOT] Eroare la salvarea xp_data.json: {exc}")


XP_DB: dict = _incarca_xp_db()


def _get_user_xp_record(user_id: int) -> dict:
    key = str(user_id)
    if key not in XP_DB:
        XP_DB[key] = {"chat_xp": 0, "vc_xp": 0}
    rec = XP_DB[key]
    rec.setdefault("chat_xp", 0)
    rec.setdefault("vc_xp", 0)
    return rec


def xp_to_level(xp: int) -> int:
    return max(0, int(xp) // XP_PER_LEVEL)


def adauga_xp(user_id: int, mod: str, cantitate: int) -> tuple[int, int, bool]:
    rec = _get_user_xp_record(user_id)
    camp = "chat_xp" if mod == "chat" else "vc_xp"
    vechi_xp = int(rec[camp])
    vechi_lv = xp_to_level(vechi_xp)
    nou_xp = max(0, vechi_xp + int(cantitate))
    rec[camp] = nou_xp
    nou_lv = xp_to_level(nou_xp)
    _salveaza_xp_db(XP_DB)
    return nou_xp, nou_lv, nou_lv > vechi_lv


class SHDBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)
        self.filtru_activ = True
        self.minute_timeout = MINUTE_TIMEOUT_DEFAULT
        self.avertismente: dict[int, list[str]] = {}
        self.coduri_ascunse: set[str] = set()
        self.admin_id: int | None = parse_admin_id()
        self.last_chat_xp: dict[int, float] = {}
        self.last_bot_reply: dict[int, float] = {}
        self.vc_tasks: dict[tuple[int, int], asyncio.Task] = {}

    async def setup_hook(self):
        await self.tree.sync()

    async def trimite_dm_sigur(self, user: discord.abc.Snowflake, text: str) -> bool:
        try:
            target = user if isinstance(user, (discord.User, discord.Member)) else await self.fetch_user(user.id)
            await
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

MINUTE_TIMEOUT_DEFAULT = 5
XP_FILE = Path("xp_data.json")
XP_PER_LEVEL = 100
COOLDOWN_CHAT_SEC = 20
COOLDOWN_VC_SEC = 60

CREATOR_ID_DEFAULT = 508218475328831488
CREATOR_DISPLAY_NAME = "MIHNEATHEBEST1"
CREATOR_USERNAME = "mihneabest12"

GEMINI_API_KEY = (os.getenv("GEMINI_API_KEY") or os.getenv("GEMINI_TOKEN") or "").strip()
GEMINI_CLIENT = genai.Client(api_key=GEMINI_API_KEY) if (genai and GEMINI_API_KEY) else None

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

SFATURI_SUSTINERE = [
    "Ia o pauză scurtă de la ecran, bea un pahar cu apă și respiră adânc de câteva ori — nu trebuie să rezolvi totul dintr-odată și ai tot timpul din lume să îți pui gândurile în ordine.",
    "Fii blând cu tine și cu ceilalți: chiar și un pas mic făcut azi contează mai mult decât să stai pe loc sau să te stresezi că nu iese totul perfect din prima.",
    "Dacă ai o zi mai încărcată sau te apasă ceva, spune pe scurt aici pe chat — suntem o comunitate unită, stăm de vorbă și mai destindem atmosfera împreună.",
    "Nu te compara cu zilele bune ale altora; fiecare are ritmul lui, iar consecvența și răbdarea aduc cele mai bune rezultate pe termen lung.",
]

RASPUNSURI_SUSTINERE = [
    "Sunt aici pentru tine, {autor}! Spune-mi ce ai pe suflet sau ce te frământă, și o luăm pas cu pas, fără grabă și fără judecată.",
    "Te ascult cu atenție, {autor}. Orice ar fi, nu ești singur pe server — povestește-mi cum a fost ziua ta și ce îți mai trece prin gând.",
    "Salut, {autor}! Sunt activ, sunt pe chat și gata să stăm la povești despre orice ai chef, fie că e vorba de o zi bună sau de una mai grea.",
    "Hai că sunt aici, {autor}. Dacă vrei doar să te descarci, să schimbi vorba sau să râdem puțin pe chat, zi-mi liniștit și povestim pe îndelete.",
]

REPLICI_NATURALE_CHAT = [
    "Sunt pe fază, {autor}! Stăm la povești pe server — despre ce discutăm azi, la ce lucrezi sau ce te mai binedispune în perioada asta?",
    "Hai că sunt și eu prin zonă, {autor}. Ce mai merge pe la tine, ai avut o zi liniștită sau mai agitată și ce planuri ai pentru restul zilei?",
    "Îmi place când e viață și atmosferă faină pe chat, {autor}! Zi-mi, la ce te gândești acum sau ce subiect deschidem ca să intre mai multă lume în vorbă?",
    "Te aud, {autor}! Sunt gata de conversație pe îndelete — spune-mi ce ai în minte, ce mai joci sau ce mai asculți și povestim frumos.",
]

COMPLIMENTE = [
    "{member}, aduci o energie foarte bună pe server și se simte în felul în care vorbești cu ceilalți și contribui la discuții!",
    "{member}, prezența ta face chatul mult mai fain, mai viu și mai prietenos pentru toată lumea de aici.",
    "{member}, meriți aprecieri pentru felul în care comunici, glumești și aduci o notă plăcută în comunitate.",
    "{member}, ești o parte importantă din comunitatea asta — continuă tot așa și mai hai pe la povești!",
]

RASPUNSURI_8BALL = [
    "Da, cu siguranță — semnele arată foarte clar în direcția asta, așa că merită să ai încredere.",
    "Totul indică spre da, dar merită să fii atent la detalii și să nu te grăbești aiurea.",
    "Momentan e cam neclar; mai lasă puțin timp să se așeze lucrurile și mai întreabă o dată.",
    "Mai bine nu te bazezi pe asta acum, s-ar putea să se schimbe planurile pe parcurs.",
    "Nu prea pare să meargă în direcția asta de data aceasta, dar poți încerca o altă abordare.",
]

PROVOCARI_RAPIDE = [
    "Spune o părere nepopulară, dar pașnică, despre jocuri, filme sau muzică — și explică pe scurt de ce crezi asta.",
    "Care a fost cel mai amuzant sau neașteptat moment al tău de săptămâna asta și cum s-a terminat?",
    "Dacă ai putea adăuga o regulă, un canal sau o idee nouă pe server, care ar fi aceea și de ce?",
    "Ce melodie, artist sau playlist asculți când vrei să te relaxezi sau să te încarci cu energie?",
]


def parse_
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

MINUTE_TIMEOUT_DEFAULT = 5
XP_FILE = Path("xp_data.json")
XP_PER_LEVEL = 100
COOLDOWN_CHAT_SEC = 20
COOLDOWN_VC_SEC = 60

CREATOR_ID_DEFAULT = 508218475328831488
CREATOR_DISPLAY_NAME = "MIHNEATHEBEST1"
CREATOR_USERNAME = "mihneabest12"

GEMINI_API_KEY = (os.getenv("GEMINI_API_KEY") or os.getenv("GEMINI_TOKEN") or "").strip()
GEMINI_CLIENT = genai.Client(api_key=GEMINI_API_KEY) if (genai and GEMINI_API_KEY) else None

CUVINTE_JIGNITOARE_DEFAULT = {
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

SFATURI_SUSTINERE = [
    "Ia o pauză scurtă de la ecran, bea un pahar cu apă și respiră adânc de câteva ori — nu trebuie să rezolvi totul dintr-odată și ai tot timpul din lume să îți pui gândurile în ordine.",
    "Fii blând cu tine și cu ceilalți: chiar și un pas mic făcut azi contează mai mult decât să stai pe loc sau să te stresezi că nu iese totul perfect din prima.",
    "Dacă ai o zi mai încărcată sau te apasă ceva, spune pe scurt aici pe chat — suntem o comunitate unită, stăm de vorbă și mai destindem atmosfera împreună.",
    "Nu te compara cu zilele bune ale altora; fiecare are ritmul lui, iar consecvența și răbdarea aduc cele mai bune rezultate pe termen lung.",
]

RASPUNSURI_SUSTINERE = [
    "Sunt aici pentru tine, {autor}! Spune-mi ce ai pe suflet sau ce te frământă, și o luăm pas cu pas, fără grabă și fără judecată.",
    "Te ascult cu atenție, {autor}. Orice ar fi, nu ești singur pe server — povestește-mi cum a fost ziua ta și ce îți mai trece prin gând.",
    "Salut, {autor}! Sunt activ, sunt pe chat și gata să stăm la povești despre orice ai chef, fie că e vorba de o zi bună sau de una mai grea.",
    "Hai că sunt aici, {autor}. Dacă vrei doar să te descarci, să schimbi vorba sau să râdem puțin pe chat, zi-mi liniștit și povestim pe îndelete.",
]

REPLICI_NATURALE_CHAT = [
    "Sunt pe fază, {autor}! Stăm la povești pe server — despre ce discutăm azi, la ce lucrezi sau ce te mai binedispune în perioada asta?",
    "Hai că sunt și eu prin zonă, {autor}. Ce mai merge pe la tine, ai avut o zi liniștită sau mai agitată și ce planuri ai pentru restul zilei?",
    "Îmi place când e viață și atmosferă faină pe chat, {autor}! Zi-mi, la ce te gândești acum sau ce subiect deschidem ca să intre mai multă lume în vorbă?",
    "Te aud, {autor}! Sunt gata de conversație pe îndelete — spune-mi ce ai în minte, ce mai joci sau ce mai asculți și povestim frumos.",
]

COMPLIMENTE = [
    "{member}, aduci o energie foarte bună pe server și se simte în felul în care vorbești cu ceilalți și contribui la discuții!",
    "{member}, prezența ta face chatul mult mai fain, mai viu și mai prietenos pentru toată lumea de aici.",
    "{member}, meriți aprecieri pentru felul în care comunici, glumești și aduci o notă plăcută în comunitate.",
    "{member}, ești o parte importantă din comunitatea asta — continuă tot așa și mai hai pe la povești!",
]

RASPUNSURI_8BALL = [
    "Da, cu siguranță — semnele arată foarte clar în direcția asta, așa că merită să ai încredere.",
    "Totul indică spre da, dar merită să fii atent la detalii și să nu te grăbești aiurea.",
    "Momentan e cam neclar; mai lasă puțin timp să se așeze lucrurile și mai întreabă o dată.",
    "Mai bine nu te bazezi pe asta acum, s-ar putea să se schimbe planurile pe parcurs.",
    "Nu prea pare să meargă în direcția asta de data aceasta, dar poți încerca o altă abordare.",
]

PROVOCARI_RAPIDE = [
    "Spune o părere nepopulară, dar pașnică, despre jocuri, filme sau muzică — și explică pe scurt de ce crezi asta.",
    "Care a fost cel mai amuzant sau neașteptat moment al tău de săptămâna asta și cum s-a terminat?",
    "Dacă ai putea adăuga o regulă, un canal sau o idee nouă pe server, care ar fi aceea și de ce?",
    "Ce melodie, artist sau playlist asculți când vrei să te relaxezi sau să te încarci cu energie?",
]


def parse_admin_id() -> int | None:
    raw = (os.getenv("ADMIN_USER_ID") or os.getenv("OWNER_ID") or str(CREATOR_ID_DEFAULT)).strip()
    if raw.isdigit():
        return int(raw)
    return CREATOR_ID_DEFAULT


def _incarca_xp_db() -> dict:
    if not XP_FILE.exists():
        return {}
    try:
        data = json.loads(XP_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _salveaza_xp_db(data: dict) -> None:
    try:
        XP_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    except Exception as exc:
        print(f"[SHD BOT] Eroare la salvarea xp_data.json: {exc}")


XP_DB: dict = _incarca_xp_db()


def _get_user_xp_record(user_id: int) -> dict:
    key = str(user_id)
    if key not in XP_DB:
        XP_DB[key] = {"chat_xp": 0, "vc_xp": 0}
    rec = XP_DB[key]
    rec.setdefault("chat_xp", 0)
    rec.setdefault("vc_xp", 0)
    return rec


def xp_to_level(xp: int) -> int:
    return max(0, int(xp) // XP_PER_LEVEL)


def adauga_xp(user_id: int, mod: str, cantitate: int) -> tuple[int, int, bool]:
    rec = _get_user_xp_record(user_id)
    camp = "chat_xp" if mod == "chat" else "vc_xp"
    vechi_xp = int(rec[camp])
    vechi_lv = xp_to_level(vechi_xp)
    nou_xp = max(0, vechi_xp + int(cantitate))
    rec[camp] = nou_xp
    nou_lv = xp_to_level(nou_xp)
    _salveaza_xp_db(XP_DB)
    return nou_xp, nou_lv, nou_lv > vechi_lv


class SHDBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)
        self.filtru_activ = True
        self.minute_timeout = MINUTE_TIMEOUT_DEFAULT
        self.avertismente: dict[int, list[str]] = {}
        self.cuvinte_jignitoare: set[str] = set(CUVINTE_JIGNITOARE_DEFAULT)
        self.coduri_ascunse: set[str] = set()
        self.admin_id: int | None = parse_admin_id()
        self.last_chat_xp: dict[int, float] = {}
        self.last_bot_reply: dict[int, float] = {}
        self.vc_tasks: dict[tuple[int, int], asyncio.Task] = {}

    async def setup_hook(self):
        await self.tree.sync()

    async def trimite_dm_sigur(self, user: discord.abc.Snowflake, text: str) -> bool:
        try:
            target = user if isinstance(user, (discord.User, discord.Member)) else await self.fetch_user(user.id)
            await target.send(text)
            return True
        except (discord.Forbidden, discord.HTTPException):
            return False

    async def notifica_admin_pv(self, text: str) -> None:
        if not self.admin_id:
            return
        try:
            admin_user = await self.fetch_user(self.admin_id)
            await admin_user.send(text)
        except (discord.Forbidden, discord.HTTPException):
            pass


bot = SHDBot()


def normalizeaza_simplu(text: str) -> str:
    s = text.lower()
    s = s.replace("ă", "a").replace("â", "a").replace("î", "i").replace("ș", "s").replace("ț", "t")
    return re.sub(r"[^a-z0-9]+", " ", s)


def gaseste_jigniri(text: str, lista_jigniri: set[str]) -> list[str]:
    if not lista_jigniri:
        return []
    cuvinte = set(normalizeaza_simplu(text).split())
    return [cuvant for cuvant in sorted(lista_jigniri) if normalizeaza_simplu(cuvant).strip() in cuvinte]


def curata_codat(text: str) -> str:
    s = text.lower()
    s = s.replace("ă", "a").replace("â", "a").replace("î", "i").replace("ș", "s").replace("ț", "t")
    s = s.translate(LEET_MAP)
    s = s.replace("ph", "f").replace("ks", "x").replace("sh", "s")
    s = re.sub(r"[^a-z0-9]+", "", s)
    s = re.sub(r"([a-z0-9])\1{2,}", r"\1\1", s)
    return s


def gaseste_mesaj_codat(text: str, lista_coduri: set[str], lista_jigniri: set[str]) -> list[str]:
    toate_tintele = set(lista_coduri) | set(lista_jigniri)
    if not toate_tintele:
        return []
    are_caractere_codate = bool(re.search(r"[0-9!@$|+*._\-/\\]", text)) or bool(
        re.search(r"(?:\b[a-zA-Z]\s+){2,}[a-zA-Z]\b", text)
    )
    if not are_caractere_codate:
        return []

    compact = curata_codat(text)
    gasite = []
    for cod in sorted(toate_tintele):
        cod_curat = curata_codat(cod)
        if len(cod_curat) >= 4 and cod_curat in compact:
            gasite.append(cod)
    return gasite


def este_intrebare_despre_creator(text: str) -> bool:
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
        "cine e dezvoltatorul",
        "cine este dezvoltatorul",
        "cine a facut botul",
        "cine a făcut botul",
        "cine a creat botul",
        "creatorul tau",
        "creatorul tău",
    )
    return any(m in s for m in modele)


def mesaj_creator_text(autor_mention: str) -> str:
    cid = bot.admin_id or CREATOR_ID_DEFAULT
    return (
        f"Salut, {autor_mention}! Creatorul meu este **{CREATOR_DISPLAY_NAME}** (`@{CREATOR_USERNAME}`, <@{cid}> / `{cid}`). "
        f"El m-a creat, m-a configurat și se ocupă de comenzile, sistemul de XP, protecția chatului și noutățile de pe server. "
        f"Dacă vrei să vezi ce pot face, poți folosi `/ajutor` sau `/creator`!"
    )


def _apeleaza_gemini_sync(prompt: str) -> str:
    if not GEMINI_CLIENT:
        return ""
    resp = GEMINI_CLIENT.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )
    return (getattr(resp, "text", None) or "").strip()


async def raspunde_cu_membrii(message: discord.Message) -> None:
    continut = message.content.strip()
    if not continut or continut.startswith("/"):
        return

    este_mentionat = bot.user is not None and (
        bot.user.mentioned_in(message)
        or f"@{bot.user.name.lower()}" in continut.lower()
        or "shd" in continut.lower()
    )
    lower = continut.lower()
    este_intrebare_creator = este_intrebare_despre_creator(lower)
    este_salut = any(
        k in lower
        for k in (
            "salut",
            "bună",
            "buna",
            "hello",
            "hey",
            "ce faci",
            "ce mai faci",
            "povestim",
            "vorbim",
            "stăm la povești",
            "stam la povesti",
        )
    )

    if not este_mentionat and not este_salut and not este_intrebare_creator:
        return

    if este_intrebare_creator:
        await message.reply(mesaj_creator_text(message.author.mention), mention_author=False)
        return

    acum = time.monotonic()
    ultim = bot.last_bot_reply.get(message.channel.id, 0.0)
    if not este_mentionat and (acum - ultim) < 20:
        return

    bot.last_bot_reply[message.channel.id] = acum

    if GEMINI_CLIENT:
        try:
            nume_sv = message.guild.name if message.guild else "server"
            cid = bot.admin_id or CREATOR_ID_DEFAULT
            prompt = (
                f"Ești SHD Bot, un membru/asistent prietenos, cald, glumeț și natural pe serverul Discord '{nume_sv}'. "
                f"Creatorul tău este {CREATOR_DISPLAY_NAME} (username: @{CREATOR_USERNAME}, ID: {cid}, mențiune: <@{cid}>) — "
                f"dacă te întreabă cine te-a creat sau cine e creatorul tău, menționează clar numele afișat {CREATOR_DISPLAY_NAME}, username-ul @{CREATOR_USERNAME} și ID-ul {cid}. "
                f"Vorbește în română, răspunde mai bogat, mai detaliat și mai cursiv (3-5 propoziții), cu un ton apropiat

