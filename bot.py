import os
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
    # Română
    "pula", "puli", "pizda", "pizde", "coaie", "coi",
    "fut", "fute", "futut", "fututi", "muie", "muist", "muisti",
    "cur", "curva", "curve", "curvar", "cacat", "cacacios", "rahat",
    "dracu", "dracului", "mortii", "morti", "mata", "ma-ta",
    "tigan", "tigani", "tiganca", "boschetar", "cretin", "idiot",
    "imbecil", "prost", "proasta", "prostule", "prostilor",
    "jeg", "jegos", "gunoi", "retardat", "autist", "handicapat",
    # Engleză
    "fuck", "fucker", "fucking", "bitch", "bitches",
    "shit", "shitty", "asshole", "dick", "pussy",
    "whore", "slut", "retard", "dumbass",
}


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
    curat = re.sub(r"[^a-z0-9ăâîșț\s]+", " ", text.lower())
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

    if bot.filtru_activ and not message.author.guild_permissions.administrator:
        if contine_limbaj_interzis(message.content):
            try:
                await message.delete()
            except discord.Forbidden:
                pass

            uid = message.author.id
            bot.avertismente[uid] = bot.avertismente.get(uid, 0) + 1

            try:
                durata = timedelta(minutes=bot.minute_timeout)
                await message.author.timeout(
                    durata,
                    reason="Limbaj vulgar / cuvinte interzise pe chat",
                )
                text_alerta = (
                    f"🚫 {message.author.mention}, ai primit **time-out {bot.minute_timeout} minute** "
                    f"pentru limbaj neadecvat! (Avertisment #{bot.avertismente[uid]})"
                )
            except discord.Forbidden:
                text_alerta = (
                    f"⚠️ {message.author.mention}, limbajul vulgar este interzis! "
                    f"(Nu am permisiunea să dau time-out acestui rol)."
                )

            await message.channel.send(text_alerta, delete_after=8)
            return

    await bot.process_commands(message)


@bot.tree.command(name="ajutor", description="Afișează lista tuturor comenzilor botului")
async def ajutor(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🛡️ Comenzi SHD Bot",
        description="Bot de protecție chat, moderație și utilități pe server.",
        color=discord.Color.blue(),
    )
    embed.add_field(
        name="🔒 Moderație & Filtru",
        value="`/timeout`, `/untimeout`, `/kick`, `/ban`, `/sterge`, `/slowmode`, `/lock`, `/unlock`, `/warn`, `/warns`, `/clearwarns`",
        inline=False,
    )
    embed.add_field(
        name="⚙️ Setări Filtru",
        value="`/filtru_status`, `/filtru_toggle`, `/adauga_cuvant`, `/sterge_cuvant`",
        inline=False,
    )
    embed.add_field(
        name="📊 Info & Utile",
        value="`/ping`, `/serverinfo`, `/userinfo`, `/anunt`",
        inline=False,
    )
    await interaction.response.send_message(embed=embed, ephemeral=True)


@bot.tree.command(name="timeout", description="Dă time-out unui membru pentru un număr de minute")
@app_commands.describe(membru="Membrul vizat", minute="Durata în minute", motiv="Motivul sancțiunii")
@app_commands.checks.has_permissions(moderate_members=True)
async def timeout_cmd(interaction: discord.Interaction, membru: discord.Member, minute: int = 5, motiv: str = "Nerespectarea regulilor"):
    await membru.timeout(timedelta(minutes=minute), reason=motiv)
    await interaction.response.send_message(f"⏳ {membru.mention} a primit time-out **{minute} minute**. Motiv: {motiv}")


@bot.tree.command(name="untimeout", description="Scoate time-out-ul unui membru")
@app_commands.describe(membru="Membrul căruia îi scoți time-out-ul")
@app_commands.checks.has_permissions(moderate_members=True)
async def untimeout_cmd(interaction: discord.Interaction, membru: discord.Member):
    await membru.timeout(None, reason="Time-out ridicat de moderator")
    await interaction.response.send_message(f"✅ Time-out-ul pentru {membru.mention} a fost scos.")


@bot.tree.command(name="kick", description="Dă afară un membru de pe server")
@app_commands.describe(membru="Membrul vizat", motiv="Motivul")
@app_commands.checks.has_permissions(kick_members=True)
async def kick_cmd(interaction: discord.Interaction, membru: discord.Member, motiv: str = "Fără motiv specificat"):
    await membru.kick(reason=motiv)
    await interaction.response.send_message(f"👢 {membru} a primit kick. Motiv: {motiv}")


@bot.tree.command(name="ban", description="Banează un membru de pe server")
@app_commands.describe(membru="Membrul vizat", motiv="Motivul")
@app_commands.checks.has_permissions(ban_members=True)
async def ban_cmd(interaction: discord.Interaction, membru: discord.Member, motiv: str = "Fără motiv specificat"):
    await membru.ban(reason=motiv)
    await interaction.response.send_message(f"🔨 {membru} a fost banat. Motiv: {motiv}")


@bot.tree.command(name="sterge", description
   SFATURI_SUSTINERE = [
    "Ia o pauză scurtă de la ecrane și respiră adânc — nu trebuie să rezolvi totul într-o singură minută.",
    "Fii blând cu tine și cu ceilalți: un mesaj calm rezolvă mai mult decât o ceartă pe chat.",
    "Dacă ai o zi grea, spune pe scurt ce te apasă — uneori ajută doar să scoți gândul la iveală.",
    "Progresul mic, făcut zi de zi, contează mai mult decât perfecțiunea de moment.",
]


@bot.tree.command(name="sustinere", description="Primește un mesaj de susținere și încurajare")
async def sustinere_cmd(interaction: discord.Interaction):
    linie = random.choice(RASPUNSURI_SUSTINERE).format(autor=interaction.user.mention)
    await interaction.response.send_message(linie)


@bot.tree.command(name="sfat", description="Primește un sfat calm și motivant")
async def sfat_cmd(interaction: discord.Interaction):
    sfat = random.choice(SFATURI_SUSTINERE)
    await interaction.response.send_message(f"💡 {interaction.user.mention}, {sfat}")


@bot.tree.command(name="zar", description="Aruncă un zar de la 1 la 6")
async def zar_cmd(interaction: discord.Interaction):
    rezultat = random.randint(1, 6)
    await interaction.response.send_message(f"🎲 {interaction.user.mention} a dat **{rezultat}**.")


@bot.tree.command(name="moneda", description="Aruncă cu banul: Cap sau Pajură")
async def moneda_cmd(interaction: discord.Interaction):
    rezultat = random.choice(["Cap", "Pajură"])
    await interaction.response.send_message(f"🪙 {interaction.user.mention} a obținut: **{rezultat}**.")


@bot.tree.command(name="alege", description="Alege o variantă dintr-o listă separată prin virgulă")
@app_commands.describe(optiuni="Exemplu: pizza, burger, shaorma")
async def alege_cmd(interaction: discord.Interaction, optiuni: str):
    variante = [item.strip() for item in optiuni.split(",") if item.strip()]
    if len(variante) < 2:
        await interaction.response.send_message("Scrie cel puțin două opțiuni separate prin virgulă.", ephemeral=True)
        return
    aleasa = random.choice(variante)
    await interaction.response.send_message(f"🎯 Din variantele alese, merg pe: **{aleasa}**.")


@bot.tree.command(name="avatar", description="Arată avatarul unui membru")
@app_commands.describe(membru="Membrul (opțional)")
async def avatar_cmd(interaction: discord.Interaction, membru: discord.Member = None):
    m = membru or interaction.user
    embed = discord.Embed(title=f"🖼️ Avatar — {m.display_name}", color=discord.Color.purple())
    embed.set_image(url=m.display_avatar.url)
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="set_timeout", description="Setează câte minute durează time-out-ul automat la filtru")
@app_commands.describe(minute="Durata în minute (1 - 1440)")
@app_commands.checks.has_permissions(administrator=True)
async def set_timeout_cmd(interaction: discord.Interaction, minute: app_commands.Range[int, 1, 1440]):
    bot.minute_timeout = minute
    await interaction.response.send_message(f"⏱️ Time-out-ul automat a fost setat la **{minute} minute**.")
       COMPLIMENTE = [
    "{membru}, aduci o energie foarte bună pe server — mulțumim că ești aici!",
    "{membru}, prezența ta face chatul mult mai fain și mai prietenos!",
    "{membru}, meriți apreciere pentru felul calm și respectuos în care vorbești!",
    "{membru}, ești un membru de bază al comunității — ține-o tot așa!",
]

RASPUNSURI_8BALL = [
    "Da, cu siguranță! ✅",
    "Totul indică spre da. 👍",
    "Momentan e neclar, încearcă mai târziu. 🤔",
    "Mai bine nu te bazezi pe asta. ⚠️",
    "Nu, deloc. ❌",
]


@bot.tree.command(name="sondaj", description="Creează un sondaj rapid cu voturi Da / Nu")
@app_commands.describe(intrebare="Întrebarea sondajului")
async def sondaj_cmd(interaction: discord.Interaction, intrebare: str):
    embed = discord.Embed(
        title="📊 Sondaj Nou",
        description=intrebare,
        color=discord.Color.gold(),
    )
    embed.set_footer(text=f"Inițiat de {interaction.user.display_name}")
    await interaction.response.send_message(embed=embed)
    mesaj = await interaction.original_response()
    await mesaj.add_reaction("✅")
    await mesaj.add_reaction("❌")


@bot.tree.command(name="compliment", description="Trimite un mesaj de apreciere unui membru")
@app_commands.describe(membru="Membrul pe care vrei să îl încurajezi")
async def compliment_cmd(interaction: discord.Interaction, membru: discord.Member):
    text = random.choice(COMPLIMENTE).format(membru=membru.mention)
    await interaction.response.send_message(f"🌟 {text}")


@bot.tree.command(name="8ball", description="Pune o întrebare și primește un răspuns")
@app_commands.describe(intrebare="Întrebarea ta")
async def eightball_cmd(interaction: discord.Interaction, intrebare: str):
    raspuns = random.choice(RASPUNSURI_8BALL)
    await interaction.response.send_message(f"🎱 **Întrebare:** {intrebare}\n**Răspuns:** {raspuns}")


@bot.tree.command(name="numar_aleator", description="Alege un număr aleatoriu între minim și maxim")
@app_commands.describe(minim="Valoarea minimă", maxim="Valoarea maximă")
async def numar_aleator_cmd(interaction: discord.Interaction, minim: int = 1, maxim: int = 100):
    if minim >= maxim:
        await interaction.response.send_message("Minimul trebuie să fie mai mic decât maximul.", ephemeral=True)
        return
    ales = random.randint(minim, maxim)
    await interaction.response.send_message(f"🔢 Numărul ales între **{minim}** și **{maxim}** este: **{ales}**.")


@bot.tree.command(name="nick", description="Schimbă porecla unui membru pe server")
@app_commands.describe(membru="Membrul vizat", porecla="Noua poreclă")
@app_commands.checks.has_permissions(manage_nicknames=True)
async def nick_cmd(interaction: discord.Interaction, membru: discord.Member, porecla: str):
    await membru.edit(nick=porecla)
    await interaction.response.send_message(f"✏️ Porecla pentru {membru.mention} a fost schimbată în **{porecla}**.")


@bot.tree.command(name="rol_adauga", description="Adaugă un rol unui membru")
@app_commands.describe(membru="Membrul vizat", rol="Rolul de adăugat")
@app_commands.checks.has_permissions(manage_roles=True)
async def rol_adauga_cmd(interaction: discord.Interaction, membru: discord.Member, rol: discord.Role):
    await membru.add_roles(rol)
    await interaction.response.send_message(f"➕ Am adăugat rolul {rol.mention} lui {membru.mention}.")


@bot.tree.command(name="rol_scoate", description="Scoate un rol de la un membru")
@app_commands.describe(membru="Membrul vizat", rol="Rolul de scos")
@app_commands.checks.has_permissions(manage_roles=True)
async def rol_scoate_cmd(interaction: discord.Interaction, membru: discord.Member, rol: discord.Role):
    await membru.remove_roles(rol)
    await interaction.response.send_message(f"➖ Am scos rolul {rol.mention} de la {membru.mention}.")


@bot.tree.command(name="lista_cuvinte", description="Vezi privat cuvintele blocate în filtru")
@app_commands.checks.has_permissions(administrator=True)
async def lista_cuvinte_cmd(interaction: discord.Interaction):
    lista = ", ".join(sorted(CUVINTE_INTERZISE))
    await interaction.response.send_message(f"🚫 **Cuvinte blocate ({len(CUVINTE_INTERZISE)}):**\n{lista}", ephemeral=True)


@bot.tree.command(name="sterge_user", description="Șterge ultimele mesaje ale unui membru din canal")
@app_commands.describe(membru="Membrul vizat", limita="Câte mesaje recente să verifice (1-100)")
@app_commands.checks.has_permissions(manage_messages=True)
async def sterge_user_cmd(interaction: discord.Interaction, membru: discord.Member, limita: app_commands.Range[int, 1, 100] = 30):
    await interaction.response.defer(ephemeral=True)
    sterse = await interaction.channel.purge(limit=limita, check=lambda m: m.author.id == membru.id)
    await interaction.followup.send(f"🧹 Am șters **{len(sterse)}** mesaje de la {membru.mention}.", ephemeral=True)


@bot.tree.command(name="status_bot", description="Arată starea completă a botului")
async def status_bot_cmd(interaction: discord.Interaction):
    f_stare = "Activ ✅" if bot.filtru_activ else "Oprit ❌"
         INTREBARI_CEARTA = [
    "Hei {autor}, de ce te cerți pe chat? Hai să păstrăm o atmosferă liniștită, fără jigniri.",
    "De ce vă certați, {autor}? Dacă aveți ceva de împărțit, faceți-o cu respect sau luați o pauză.",
    "Stai puțin, {autor} — de ce te cerți? Limbajul urât nu ajută cu nimic și duce la time-out.",
]

RASPUNSURI_SUSTINERE = [
    "Sunt aici pentru tine, {autor}! Spune-mi ce ai pe suflet sau cu ce te pot ajuta azi.",
    "Te ascult, {autor}. Orice ar fi, o luăm pas cu pas — ești pe mâini bune aici.",
    "Salut, {autor}! Sunt activ și gata de vorbă. Cu ce îți pot da o mână de ajutor?",
    "Nu ești singur pe server, {autor}. Vorbește deschis, dar păstrăm respectul față de toată lumea.",
    "Capul sus, {autor}! Fie că e o zi mai grea sau vrei doar să schimbăm o vorbă, sunt aici.",
]

COMPLIMENTE = [
    "{membru}, aduci o energie foarte bună pe server — mulțumim că ești aici!",
    "{membru}, prezența ta face chatul mult mai fain și mai prietenos!",
    "{membru}, meriți apreciere pentru felul calm și respectuos în care vorbești!",
    "{membru}, ești o parte importantă din comunitate — ține-o tot așa!",
]
        if contine_limbaj_interzis(message.content):
            try:
                await message.delete()
            except discord.Forbidden:
                pass

            uid = message.author.id
            bot.avertismente[uid] = bot.avertismente.get(uid, 0) + 1
            intrebare = random.choice(INTREBARI_CEARTA).format(autor=message.author.mention)

            # 1. Mesaj privat ție (dacă ai setat OWNER_ID în mediu)
            if OWNER_ID:
                try:
                    owner_user = await bot.fetch_user(OWNER_ID)
                    await owner_user.send(
                        f"⚠️ **Alertă ceartă / limbaj pe chat**\n"
                        f"• **Membru:** {message.author} (`{message.author.id}`)\n"
                        f"• **Server / Canal:** {message.guild.name} / {message.channel.mention}\n"
                        f"• **Avertisment:** #{bot.avertismente[uid]}\n"
                        f"• **Întrebare trimisă:** {intrebare}"
                    )
                except discord.Forbidden:
                    pass

            # 2. Time-out + mesaj privat membrului cu motivul și scuzele
            try:
                durata = timedelta(minutes=bot.minute_timeout)
                await message.author.timeout(
                    durata,
                    reason="Limbaj vulgar / ceartă pe chat",
                )
                try:
                    await message.author.send(
                        f"⏳ Ai primit **time-out {bot.minute_timeout} minute** pe **{message.guild.name}** "
                        f"pentru că ai folosit limbaj vulgar / ai intrat într-o ceartă pe chat.\n"
                        f"Îmi pare sincer rău că a trebuit să aplic aceste reguli, dar este nevoie să păstrăm "
                        f"un chat respectuos și liniștit pentru toată lumea."
                    )
                except discord.Forbidden:
                    pass

                text_alerta = (
                    f"💬 {intrebare}\n"
                    f"🚫 {message.author.mention}, ai primit **time-out {bot.minute_timeout} minute** "
                    f"(Avertisment #{bot.avertismente[uid]})."
                )
            except discord.Forbidden:
                text_alerta = (
                    f"💬 {intrebare}\n"
                    f"⚠️ {message.author.mention}, limbajul vulgar este interzis! "
                    f"(Nu am permisiunea să dau time-out acestui rol)."
                )

            await message.channel.send(text_alerta, delete_after=10)
            return
            ROLURI_ALERTA = {
    "OWNER SECUNDAT",
    "👑 | Regele Piraților",
    "Regele Piraților",
            }
                        # 1. Mesaj privat celor cu rolurile OWNER SECUNDAT și rolul tău
            destinatari = {}
            for membru in message.guild.members:
                if membru.bot:
                    continue
                if any(rol.name in ROLURI_ALERTA for rol in membru.roles):
                    destinatari[membru.id] = membru

            if OWNER_ID:
                try:
                    owner_extra = await bot.fetch_user(OWNER_ID)
                    destinatari.setdefault(owner_extra.id, owner_extra)
                except discord.Forbidden:
                    pass

            alerta_dm = (
                f"⚠️ **Alertă ceartă / limbaj pe chat**\n"
                f"• **Membru:** {message.author} (`{message.author.id}`)\n"
                f"• **Server / Canal:** {message.guild.name} / {message.channel.mention}\n"
                f"• **Avertisment:** #{bot.avertismente[uid]}\n"
                f"• **Întrebare trimisă:** {intrebare}"
            )

            for tinta in destinatari.values():
                try:
                    await tinta.send(alerta_dm)
                except discord.Forbidden:
                    pass
                    
def genereaza_raspuns_sustinere(message: discord.Message) -> str:
    text = message.content.lower()
    autor = message.author.mention
    guild = message.guild

    # Întrebări despre time-out / reguli / certuri
    if any(k in text for k in ["time-out", "timeout", "regul", "ceart", "cert", "injur", "urât", "urat"]):
        stare_filtru = "activ" if bot.filtru_activ else "oprit"
        return (
            f"Da, {autor} — filtrul meu este **{stare_filtru}** și aplic automat **{bot.minute_timeout} minute** "
            f"de time-out la limbaj vulgar sau certuri, plus mesaj privat cu explicații și alertă către conducere. "
            f"Dacă s-a luat cineva de tine, spune-mi ce s-a întâmplat și păstrăm discuția calmă."
        )

    # Întrebări despre cum este serverul
    if any(k in text for k in ["cum este sv", "cum e sv", "cum este server", "cum e server", "serverul", "comunitat"]):
        membri = guild.member_count if guild else "?"
        canale = len(guild.text_channels) if guild else "?"
        return (
            f"Serverul **{guild.name}** are **{membri}** membri și **{canale}** canale text. "
            f"Încercăm să ținem atmosfera prietenoasă și activă, cu reguli clare și sprijin între membri."
        )

    # Când spune că s-a luat cineva de el / că are o problemă
    if any(k in text for k in ["s-a luat", "luat de mine", "ma supara", "mă supără", "problem", "stres", "rau", "rău", "trist"]):
        return (
            f"Îmi pare rău că treci prin asta, {autor}. Dacă cineva te-a jignit sau s-a luat de tine pe server, "
            f"anunță un moderator sau spune-mi pe scurt ce s-a întâmplat — suntem aici să menținem respectul."
        )

    # Salutări simple
    if any(k in text for k in ["salut", "buna", "bună", "hei", "hello", "neata", "neața"]):
        return f"Salut, {autor}! Sunt aici — întreabă-mă despre server, reguli/time-out sau hai să vorbim."

    return random.choice(RASPUNSURI_SUSTINERE).format(autor=autor)
    if bot.sustinere_activa and bot.user in message.mentions:
        linie = genereaza_raspuns_sustinere(message)
        await message.channel.send(linie)
        cd ~/SHD-BOT-
git status
git add bot.py
git commit -m "Adauga raspunsuri sustinere si integrare Gemini API"
git push
import asyncio
import os

try:
    from google import genai
except ImportError:
    genai = None

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
gemini_client = genai.Client(api_key=GEMINI_API_KEY) if (genai and GEMINI_API_KEY) else None


def genereaza_raspuns_sustinere(message: discord.Message) -> str:
    text = message.content.lower()
    autor = message.author.mention
    guild = message.guild

    # Întrebări despre time-out / reguli / certuri
    if any(k in text for k in ["time-out", "timeout", "regul", "ceart", "cert", "injur", "urât", "urat"]):
        stare_filtru = "activ" if bot.filtru_activ else "oprit"
        return (
            f"Da, {autor} — filtrul meu este **{stare_filtru}** și aplic automat **{bot.minute_timeout} minute** "
            f"de time-out la limbaj vulgar sau certuri, plus mesaj privat cu explicații și alertă către conducere. "
            f"Dacă s-a luat cineva de tine, spune-mi ce s-a întâmplat și păstrăm discuția calmă."
        )

    # Întrebări despre cum este serverul
    if any(k in text for k in ["cum este sv", "cum e sv", "cum este server", "cum e server", "serverul", "comunitat"]):
        membri = guild.member_count if guild else "?"
        canale = len(guild.text_channels) if guild else "?"
        nume_sv = guild.name if guild else "acest server"
        return (
            f"Serverul **{nume_sv}** are **{membri}** membri și **{canale}** canale text. "
            f"Încercăm să ținem atmosfera prietenoasă și activă, cu reguli clare și sprijin între membri."
        )

    # Când spune că s-a luat cineva de el / că are o problemă
    if any(k in text for k in ["s-a luat", "luat de mine", "ma supara", "mă supără", "problem", "stres", "rau", "rău", "trist"]):
        return (
            f"Îmi pare rău că treci prin asta, {autor}. Dacă cineva te-a jignit sau s-a luat de tine pe server, "
            f"anunță un moderator sau spune-mi pe scurt ce s-a întâmplat — suntem aici să menținem respectul."
        )

    # Salutări simple
    if any(k in text for k in ["salut", "buna", "bună", "hei", "hello", "neata", "neața"]):
        return f"Salut, {autor}! Sunt aici — întreabă-mă despre server, reguli/time-out sau hai să vorbim."

    return random.choice(RASPUNSURI_SUSTINERE).format(autor=autor)


def _apeleaza_gemini_sync(prompt: str) -> str:
    raspuns = gemini_client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )
    return (raspuns.text or "").strip()


async def raspunde_cu_gemini(message: discord.Message) -> str:
    text_curat = (
        message.content
        .replace(f"<@{bot.user.id}>", "")
        .replace(f"<@!{bot.user.id}>", "")
        .strip()
    )
    if not text_curat:
        return random.choice(RASPUNSURI_SUSTINERE).format(autor=message.author.mention)

    # Dacă este o întrebare clară despre reguli/time-out/server/probleme, răspundem direct și rapid local
    low = text_curat.lower()
    if any(k in low for k in [
        "time-out", "timeout", "regul", "ceart", "cert", "injur", "urât", "urat",
        "cum este sv", "cum e sv", "cum este server", "cum e server", "serverul", "comunitat",
        "s-a luat", "luat de mine", "ma supara", "mă supără", "trist", "stres"
    ]):
        return genereaza_raspuns_sustinere(message)

    if not gemini_client:
        return genereaza_raspuns_sustinere(message)

    guild_info = (
        f"Serverul se numește {message.guild.name} și are {message.guild.member_count} membri. "
        if message.guild else ""
    )
    prompt = (
        f"Ești SHD BOT, un asistent prietenos, calm și de susținere pe un server de Discord, în limba română. "
        f"{guild_info}"
        f"Răspunde scurt (maxim 3-4 propoziții), natural și util pentru {message.author.display_name}. "
        f"Nu inventa comenzi sau acțiuni automate pe care nu le faci. Mesaj: {text_curat}"
    )

    try:
        raspuns = await asyncio.to_thread(_apeleaza_gemini_sync, prompt)
        if not raspuns:
            return genereaza_raspuns_sustinere(message)
        return raspuns[:1900]
    except Exception:
        return genereaza_raspuns_sustinere(message)
    if bot.sustinere_activa and bot.user in message.mentions:
        async with message.channel.typing():
            linie = await raspunde_cu_gemini(message)
        await message.channel.send(linie)
cd ~/SHD-BOT-
if [ -f bot.py.bak3 ]; then cp bot.py.bak3 bot.py; fi

python - << 'EOF'
from pathlib import Path

p = Path("bot.py")
text = p.read_text(encoding="utf-8")

vechi_gen = """    if any(k in text_msg for k in ["salut", "buna", "bună", "hei", "hello", "neata", "neața"]):"""
nou_gen = """    if any(k in text_msg for k in ["cine te-a creat", "cine te a facut", "cine te-a făcut", "creator", "autor", "cine te a creat"]):
        return f"Creatorul meu este **mihneabest12** (pe Discord: **MIHNEATHEBEST1**), {autor}."

    if any(k in text_msg for k in ["salut", "buna", "bună", "hei", "hello", "neata", "neața"]):"""

assert vechi_gen in text, "Nu am găsit blocul de salut în genereaza_raspuns_sustinere"
text = text.replace(vechi_gen, nou_gen, 1)

vechi_low = """        "s-a luat", "luat de mine", "ma supara", "mă supără", "trist", "stres" """.strip()
nou_low = """        "s-a luat", "luat de mine", "ma supara", "mă supără", "trist", "stres",
        "cine te-a creat", "cine te a facut", "cine te-a făcut", "creator", "autor", "cine te a creat" """.strip()

assert vechi_low in text, "Nu am găsit lista de cuvinte cheie în raspunde_cu_gemini"
text = text.replace(vechi_low, nou_low, 1)

vechi_prompt = """        f"Răspunde scurt (maxim 3-4 propoziții), natural și util pentru {message.author.display_name}. " """.strip()
nou_prompt = """        f"Creatorul tău are username-ul mihneabest12 și numele pe Discord MIHNEATHEBEST1. Dacă ești întrebat cine te-a creat, spune clar că creatorul tău este mihneabest12 (pe Discord: MIHNEATHEBEST1). "
        f"Răspunde scurt (maxim 3-4 propoziții), natural și util pentru {message.author.display_name}. " """.strip()

assert vechi_prompt in text, "Nu am găsit linia de prompt pentru Gemini"
text = text.replace(vechi_prompt, nou_prompt, 1)

p.write_text(text, encoding="utf-8")
print("Actualizat cu mihneabest12 si MIHNEATHEBEST1.")
EOF

python -m py_compile bot.py


