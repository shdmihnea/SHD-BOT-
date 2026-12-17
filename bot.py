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
cd ~/SHD-BOT-
cp bot.py bot.py.bak_detoate

python - << 'EOF'
from pathlib import Path

p = Path("bot.py")
text = p.read_text(encoding="utf-8")

start_marker = "def genereaza_raspuns_sustinere(message: discord.Message) -> str:"
end_marker = "# --- EVENIMENTE & COMENZI ---"
if end_marker not in text:
    end_marker = "@bot.event\nasync def on_message(message: discord.Message):"

assert start_marker in text, "Nu am găsit genereaza_raspuns_sustinere"
assert end_marker in text, "Nu am găsit sfârșitul blocului helper"

start_idx = text.index(start_marker)
end_idx = text.index(end_marker)

new_helpers = """def genereaza_raspuns_sustinere(message: discord.Message) -> str:
    text_msg = message.content.lower()
    autor = message.author.mention
    guild = message.guild

    # 1. Kick / Ban / sancțiuni grave
    if any(k in text_msg for k in ["kik", "kick", "ban", "sancțiun", "sanctiun", "scos de pe sv", "scos de pe server", "dat afara", "dat afară"]):
        return (
            f"Sancțiunile de **kick** sau **ban**, {autor}, se aplică pentru abateri grave sau repetate "
            f"(hărțuire, limbaj/comportament abuziv grav, raid/spam sau ignorarea avertismentelor și a time-out-ului), "
            f"de regulă evaluate și confirmate de moderatori sau conducerea serverului."
        )

    # 2. Time-out / reguli / certuri / limbaj vulgar
    if any(k in text_msg for k in ["time-out", "timeout", "regul", "ceart", "cert", "injur", "urât", "urat", "limbaj"]):
        stare_filtru = "activ" if bot.filtru_activ else "oprit"
        return (
            f"Da, {autor} — filtrul meu este **{stare_filtru}** și aplic automat **{bot.minute_timeout} minute** "
            f"de time-out la limbaj vulgar sau certuri, plus mesaj privat cu explicații și alertă către conducere. "
            f"Dacă s-a luat cineva de tine, spune-mi ce s-a întâmplat și păstrăm discuția calmă."
        )

    # 3. Creatorul botului
    if any(k in text_msg for k in ["cine te-a creat", "cine te a facut", "cine te-a făcut", "cine te a creat", "creat cineva", "creator", "autor"]):
        return f"Creatorul meu este **mihneabest12** (pe Discord: **MIHNEATHEBEST1**), {autor}."

    # 4. Părerea despre server / cum este serverul
    if any(k in text_msg for k in ["cum ți se pare", "cum ti se pare", "părere", "parere", "cum este sv", "cum e sv", "cum este server", "cum e server", "acest sv", "acest server", "serverul", "comunitat", " sv", "sv "]):
        membri = guild.member_count if guild else "?"
        canale = len(guild.text_channels) if guild else "?"
        nume_sv = guild.name if guild else "acest server"
        return (
            f"Mie **{nume_sv}** mi se pare o comunitate faină, cu **{membri}** membri și **{canale}** canale text. "
            f"Are potențial bun să fie un loc activ și prietenos atâta timp cât păstrăm respectul și regulile."
        )

    # 5. Probleme / stres / supărare / cineva se ia de tine
    if any(k in text_msg for k in ["s-a luat", "luat de mine", "se ia de mine", "ma supara", "mă supără", "problem", "stres", "rau", "rău", "trist", "ajutor"]):
        return (
            f"Îmi pare rău că treci prin asta, {autor}. Dacă cineva te-a jignit sau s-a luat de tine pe server, "
            f"anunță un moderator sau spune-mi pe scurt ce s-a întâmplat — suntem aici să menținem respectul."
        )

    # 6. Salutări
    if any(k in text_msg for k in ["salut", "buna", "bună", "hei", "hello", "neata", "neața", "ce faci"]):
        return f"Salut, {autor}! Sunt activ și gata de vorbă — întreabă-mă despre reguli, time-out, kick/ban, server sau creator."

    return random.choice(RASPUNSURI_SUSTINERE).format(autor=autor)


def _apeleaza_gemini_sync(prompt: str) -> str:
    raspuns = _GEMINI_CLIENT.models.generate_content(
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

    low = text_curat.lower()
    if any(k in low for k in [
        "kik", "kick", "ban", "sancțiun", "sanctiun", "scos de pe sv", "scos de pe server", "dat afara", "dat afară",
        "time-out", "timeout", "regul", "ceart", "cert", "injur", "urât", "urat", "limbaj",
        "cine te-a creat", "cine te a facut", "cine te-a făcut", "cine te a creat", "creat cineva", "creator", "autor",
        "cum ți se pare", "cum ti se pare", "părere", "parere", "cum este sv", "cum e sv", "cum este server", "cum e server", "acest sv", "acest server", "serverul", "comunitat", " sv", "sv ",
        "s-a luat", "luat de mine", "se ia de mine", "ma supara", "mă supără", "trist", "stres", "ajutor"
    ]):
        return genereaza_raspuns_sustinere(message)

    if not _GEMINI_CLIENT:
        print("[SHD BOT] Gemini indisponibil (lipsă GEMINI_API_KEY sau google-genai), folosesc fallback local.")
        return genereaza_raspuns_sustinere(message)

    guild_info = (
        f"Serverul se numește {message.guild.name} și are {message.guild.member_count} membri. "
        if message.guild else ""
    )
    prompt = (
        f"Ești SHD BOT, un asistent prietenos, calm și de susținere pe un server de Discord, în limba română. "
        f"Creatorul tău are username-ul mihneabest12 și numele pe Discord MIHNEATHEBEST1. "
        f"{guild_info}"
        f"Răspunde scurt (maxim 3-4 propoziții), natural și util pentru {message.author.display_name}. "
        f"Nu inventa comenzi sau acțiuni automate pe care nu le faci. Mesaj: {text_curat}"
    )

    try:
        raspuns = await asyncio.to_thread(_apeleaza_gemini_sync, prompt)
        return raspuns[:1900] if raspuns else genereaza_raspuns_sustinere(message)
    except Exception as exc:
        print(f"[SHD BOT] Eroare la apelul Gemini (fallback local): {exc}")
        return genereaza_raspuns_sustinere(message)


"""

updated = text[:start_idx] + new_helpers + text[end_idx:]
p.write_text(updated, encoding="utf-8")
print("Actualizare completa ('de toate') aplicata in bot.py.")
EOF

python -m py_compile bot.py

import random
from discord import app_commands

PROVOCARI_RAPIDE = [
    "Spune o părere nepopulară, dar pașnică, despre jocuri sau filme.",
    "Care a fost cel mai amuzant moment al tău de săptămâna asta?",
    "Dacă ai putea schimba un singur lucru pe un server de Discord, care ar fi acela?",
    "Ce melodie asculți când vrei să te relaxezi sau să te concentrezi?",
    "Care este ultimul lucru nou pe care l-ai învățat sau încercat?",
]


# 1. /vibe — stare rapidă cu meniu derulant
class VibeSelect(discord.ui.Select):
    def __init__(self):
        optiuni = [
            discord.SelectOption(label="Energic", emoji="⚡", value="Energic ⚡"),
            discord.SelectOption(label="Chill", emoji="🌿", value="Chill 🌿"),
            discord.SelectOption(label="Concentrat", emoji="🎯", value="Concentrat 🎯"),
            discord.SelectOption(label="Obosit", emoji="😴", value="Obosit 😴"),
        ]
        super().__init__(placeholder="Alege vibe-ul tău de azi...", options=optiuni)

    async def callback(self, interaction: discord.Interaction):
        aleasa = self.values[0]
        await interaction.response.send_message(
            f"{interaction.user.mention} este acum în vibe-ul **{aleasa}**."
        )


@bot.tree.command(name="vibe", description="Setează-ți vibe-ul curent pe server")
async def cmd_vibe(interaction: discord.Interaction):
    view = discord.ui.View(timeout=120)
    view.add_item(VibeSelect())
    await interaction.response.send_message("Alege-ți starea:", view=view, ephemeral=True)


# 2. /ruleta — alege aleatoriu un membru non-bot din server
@bot.tree.command(name="ruleta", description="Alege aleatoriu un membru din server pentru o provocare")
async def cmd_ruleta(interaction: discord.Interaction):
    if not interaction.guild:
        await interaction.response.send_message("Funcționează doar pe un server.", ephemeral=True)
        return
    membri = [m for m in interaction.guild.members if not m.bot]
    if not membri:
        await interaction.response.send_message("Nu am găsit membri eligibili.", ephemeral=True)
        return
    ales = random.choice(membri)
    await interaction.response.send_message(
        f"🎰 Ruleta s-a oprit pe {ales.mention}! E rândul tău să spui o noutate sau să dai tema următoare."
    )


# 3. /provocare — provocare sau întrebare de discuție cu buton de reîncărcare
class ProvocareView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=180)

    @discord.ui.button(label="Altă provocare", style=discord.ButtonStyle.primary, emoji="✨")
    async def alta_provocare(self, interaction: discord.Interaction, button: discord.ui.Button):
        text_prov = random.choice(PROVOCARI_RAPIDE)
        await interaction.response.edit_message(
            content=f"✨ Provocare pentru {interaction.user.mention}: **{text_prov}**",
            view=self,
        )


@bot.tree.command(name="provocare", description="Primești o provocare sau o întrebare de discuție pentru chat")
async def cmd_provocare(interaction: discord.Interaction):
    text_prov = random.choice(PROVOCARI_RAPIDE)
    await interaction.response.send_message(
        f"✨ Provocare pentru {interaction.user.mention}: **{text_prov}**",
        view=ProvocareView(),
    )


# 4. /alegere — alege dintre opțiuni separate prin virgulă
class AlegereView(discord.ui.View):
    def __init__(self, optiuni: list[str]):
        super().__init__(timeout=180)
        self.optiuni = optiuni

    @discord.ui.button(label="Alege din nou", style=discord.ButtonStyle.secondary, emoji="🎲")
    async def re_alege(self, interaction: discord.Interaction, button: discord.ui.Button):
        ales = random.choice(self.optiuni)
        await interaction.response.edit_message(
            content=f"🎲 Din opțiunile `{', '.join(self.optiuni)}`, aleg: **{ales}**",
            view=self,
        )


@bot.tree.command(name="alegere", description="Alege aleatoriu dintre opțiuni separate prin virgulă")
@app_commands.describe(optiuni="Ex: pizza, paste, burger")
async def cmd_alegere(interaction: discord.Interaction, optiuni: str):
    lista = [x.strip() for x in optiuni.split(",") if x.strip()]
    if len(lista) < 2:
        await interaction.response.send_message(
            "Te rog introdu cel puțin două opțiuni separate prin virgulă.",
            ephemeral=True,
        )
        return
    ales = random.choice(lista)
    await interaction.response.send_message(
        f"🎲 Din opțiunile `{', '.join(lista)}`, aleg: **{ales}**",
        view=AlegereView(lista),
    )


# 5. /ticket — deschide un thread privat pentru suport / moderare
class TicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Deschide ticket", style=discord.ButtonStyle.danger, custom_id="shd_open_ticket", emoji="🎫")
    async def open_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not isinstance(interaction.channel, discord.TextChannel):
            await interaction.response.send_message("Folosește butonul pe un canal text.", ephemeral=True)
            return
        thread = await interaction.channel.create_thread(
            name=f"ticket-{interaction.user.name[:20]}",
            type=discord.ChannelType.private_thread,
            invitable=False,
        )
        await thread.add_user(interaction.user)
        await thread.send(
            f"Salut {interaction.user.mention}! Ticket-ul tău a fost deschis. "
            "Descrie aici problema ta, iar echipa de moderare va reveni cât mai curând."
        )
        await interaction.response.send_message(f"Am creat ticket-ul: {thread.mention}", ephemeral=True)


@bot.tree.command(name="ticket", description="Postează panoul pentru deschiderea unui ticket privat")
async def cmd_ticket(interaction: discord.Interaction):
    embed = discord.Embed(
        title="Suport & Ticket-e",
        description="Ai nevoie de ajutor privat sau vrei să raportezi o problemă conducerii? Apasă pe butonul de mai jos.",
        color=discord.Color.orange(),
    )
    await interaction.response.send_message(embed=embed, view=TicketView())


# 6. /statusbot — status live al botului și al integrărilor
@bot.tree.command(name="statusbot", description="Arată starea curentă a SHD Bot și a setărilor")
async def cmd_statusbot(interaction: discord.Interaction):
    filtru = "Activ" if getattr(bot, "filtru_activ", False) else "Oprit"
    timeout_min = getattr(bot, "minute_timeout", 5)
    gemini_ok = "Conectat" if globals().get("_GEMINI_CLIENT") else "Indisponibil (fallback local)"

    embed = discord.Embed(title="Status — SHD Bot", color=discord.Color.blue())
    embed.add_field(name="Filtru moderare", value=filtru, inline=True)
    embed.add_field(name="Durată time-out", value=f"{timeout_min} min", inline=True)
    embed.add_field(name="Gemini AI", value=gemini_ok, inline=True)
    embed.add_field(name="Creator", value="mihneabest12 (Discord: MIHNEATHEBEST1)", inline=False)
    await interaction.response.send_message(embed=embed, ephemeral=True)


# 7. /sugestie — sugestie cu butoane de vot
class SugestieView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.da: set[int] = set()
        self.nu: set[int] = set()

    def _labels(self):
        self.btn_da.label = f"Susțin ({len(self.da)})"
        self.btn_nu.label = f"Nu prea ({len(self.nu)})"

    @discord.ui.button(label="Susțin (0)", style=discord.ButtonStyle.success, custom_id="shd_sug_da", emoji="👍")
    async def btn_da(self, interaction: discord.Interaction, button: discord.ui.Button):
        uid = interaction.user.id
        self.nu.discard(uid)
        if uid in self.da:
            self.da.remove(uid)
        else:
            self.da.add(uid)
        self._labels()
        await interaction.response.edit_message(view=self)

    @discord.ui.button(label="Nu prea (0)", style=discord.ButtonStyle.secondary, custom_id="shd_sug_nu", emoji="👎")
    async def btn_nu(self, interaction: discord.Interaction, button: discord.ui.Button):
        uid = interaction.user.id
        self.da.discard(uid)
        if uid in self.nu:
            self.nu.remove(uid)
        else:
            self.nu.add(uid)
        self._labels()
        await interaction.response.edit_message(view=self)


@bot.tree.command(name="sugestie", description="Trimite o sugestie pentru server cu vot interactiv")
@app_commands.describe(text="Ideea sau sugestia ta")
async def cmd_sugestie(interaction: discord.Interaction, text: str):
    embed = discord.Embed(
        title="💡 Sugestie nouă",
        description=text,
        color=discord.Color.teal(),
    )
    embed.set_footer(text=f"Trimisă de {interaction.user.display_name}")
    await interaction.response.send_message(embed=embed, view=SugestieView())
cd ~/SHD-BOT-
cp bot.py bot.py.bak_dm_membru_si_creator

python - << 'EOF'
from datetime import datetime, timedelta, timezone
from pathlib import Path

p = Path("bot.py")
text = p.read_text(encoding="utf-8")

bloc_sanctiune_complet = """
from datetime import datetime, timedelta, timezone

async def notifica_membru_timeout(
    member: discord.Member,
    motiv: str,
    minute_timeout: int,
    guild_name: str,
    warn_curent: int | None = None,
) -> bool:
    try:
        warn_info = f"\\n📊 **Warn-uri acumulate:** `{warn_curent}/{PRAG_WARN_BAN}` (la `{PRAG_WARN_BAN}` warn-uri se aplică ban automat)." if warn_curent is not None else ""
        mesaj_membru = (
            f"⏳ Ai primit **time-out {minute_timeout} minute** pe **{guild_name}** "
            f"pentru că: **{motiv}**.{warn_info}\\n"
            f"Îmi pare sincer rău că a trebuit să aplic aceste reguli, dar este important să păstrăm un chat respectuos și liniștit pentru toată lumea."
        )
        await member.send(mesaj_membru)
        return True
    except Exception as exc:
        print(f"[SHD BOT] Nu am putut trimite DM membrului {member} ({member.id}): {exc}")
        return False

async def aplica_timeout_si_notifica(
    member: discord.Member,
    motiv: str,
    minute_timeout: int = 5,
    channel: discord.abc.Messageable | None = None,
    mesaj_original: str | None = None,
):
    guild = member.guild
    nume_sv = guild.name if guild else "SHD • CREW"
    warn_nr, da_ban = inregistreaza_warn_si_verifica_ban(member.id)

    timeout_ok = False
    try:
        pana_la = datetime.now(timezone.utc) + timedelta(minutes=minute_timeout)
        await member.timeout(pana_la, reason=f"{motiv} (Warn {warn_nr}/{PRAG_WARN_BAN})")
        timeout_ok = True
    except Exception as exc:
        print(f"[SHD BOT] Eroare la aplicarea time-out-ului pentru {member} ({member.id}): {exc}")

    await notifica_membru_timeout(
        member=member,
        motiv=motiv,
        minute_timeout=minute_timeout,
        guild_name=nume_sv,
        warn_curent=warn_nr,
    )

    status_ban_txt = None
    if da_ban:
        _, status_ban_txt = await incearca_ban_la_20(member, motiv)

    motiv_complet = motiv if timeout_ok else f"{motiv} (notă: time-out-ul nu s-a putut aplica din lipsă de permisiuni/ierarhie)"

    await notifica_creator_timeout(
        member=member,
        motiv=motiv_complet,
        minute_timeout=minute_timeout,
        channel=channel,
        guild=guild,
        warn_curent=warn_nr,
        ban_status=status_ban_txt,
        mesaj_original=mesaj_original,
    )
"""

if "async def aplica_timeout_si_notifica(" not in text:
    anchor = "@bot.event\nasync def on_message(message: discord.Message):"
    assert anchor in text, "Nu am găsit on_message în bot.py"
    text = text.replace(anchor, bloc_sanctiune_complet + "\n\n" + anchor, 1)

p.write_text(text, encoding="utf-8")
print("Funcțiile de notificare către membru și creator au fost adăugate în bot.py.")
EOF

python -m py_compile bot.py
cd ~/SHD-BOT-
cp bot.py bot.py.bak_xp_vc_chat

python - << 'EOF'
from pathlib import Path

p = Path("bot.py")
text = p.read_text(encoding="utf-8")

bloc_xp_si_social = """
import asyncio
import json
import math
import random
import time
from discord import app_commands

XP_FILE = Path("xp_data.json")
XP_PER_LEVEL = 100
COOLDOWN_CHAT_SEC = 20
COOLDOWN_VC_SEC = 60
_LAST_CHAT_XP: dict[int, float] = {}
_LAST_BOT_CHAT_REPLY: dict[int, float] = {}
_VC_TASKS: dict[int, asyncio.Task] = {}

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

_XP_DB: dict = _incarca_xp_db()

def _get_user_xp_record(user_id: int) -> dict:
    key = str(user_id)
    if key not in _XP_DB:
        _XP_DB[key] = {"chat_xp": 0, "vc_xp": 0}
    rec = _XP_DB[key]
    rec.setdefault("chat_xp", 0)
    rec.setdefault("vc_xp", 0)
    return rec

def xp_to_level(xp: int) -> int:
    return max(0, int(max(0, xp) // XP_PER_LEVEL))

def level_to_xp(level: int) -> int:
    return max(0, int(level)) * XP_PER_LEVEL

def adauga_xp(user_id: int, mod: str, cantitate: int) -> tuple[int, int, bool]:
    rec = _get_user_xp_record(user_id)
    camp = "chat_xp" if mod == "chat" else "vc_xp"
    vechi_lv = xp_to_level(rec[camp])
    rec[camp] = max(0, int(rec[camp]) + int(cantitate))
    nou_lv = xp_to_level(rec[camp])
    _salveaza_xp_db(_XP_DB)
    return rec[camp], nou_lv, (nou_lv > vechi_lv)

def seteaza_level(user_id: int, mod: str, nivel_nou: int) -> tuple[int, int]:
    rec = _get_user_xp_record(user_id)
    camp = "chat_xp" if mod == "chat" else "vc_xp"
    lv_curat = max(0, int(nivel_nou))
    rec[camp] = level_to_xp(lv_curat)
    _salveaza_xp_db(_XP_DB)
    return rec[camp], lv_curat

def scade_level(user_id: int, mod: str, de_scazut: int) -> tuple[int, int]:
    rec = _get_user_xp_record(user_id)
    camp = "chat_xp" if mod == "chat" else "vc_xp"
    lv_actual = xp_to_level(rec[camp])
    lv_nou = max(0, lv_actual - max(0, int(de_scazut)))
    rec[camp] = level_to_xp(lv_nou)
    _salveaza_xp_db(_XP_DB)
    return rec[camp], lv_nou

def are_drept_lv_admin(interaction: discord.Interaction) -> bool:
    if interaction.user.id == 508218475328831488:
        return True
    if isinstance(interaction.user, discord.Member):
        return interaction.user.guild_permissions.administrator or interaction.user.guild_permissions.manage_guild
    return False

async def _bucla_vc_xp(member: discord.Member):
    try:
        while True:
            await asyncio.sleep(COOLDOWN_VC_SEC)
            guild = member.guild
            if not guild:
                break
            fresh = guild.get_member(member.id)
            if not fresh or fresh.bot or not fresh.voice or not fresh.voice.channel:
                break
            if fresh.voice.self_deaf or fresh.voice.deaf:
                continue
            # Dă XP pe VC doar dacă mai e cel puțin o persoană activă pe canal
            activi = [m for m in fresh.voice.channel.members if not m.bot and not m.voice.self_deaf and not m.voice.deaf]
            if len(activi) < 2:
                continue
            xp_nou, lv_nou, lv_up = adauga_xp(fresh.id, "vc", 15)
            if lv_up and fresh.voice.channel and isinstance(fresh.voice.channel, discord.VoiceChannel):
                try:
                    await fresh.voice.channel.send(
                        f"🎙️ Felicitări, {fresh.mention}! Ai urcat la **Level {lv_nou} pe VC** (`{xp_nou}` XP)."
                    )
                except Exception:
                    pass
    except asyncio.CancelledError:
        pass
    except Exception as exc:
        print(f"[SHD BOT] Eroare buclă VC XP pentru {member.id}: {exc}")
    finally:
        _VC_TASKS.pop(member.id, None)

def _actualizeaza_task_vc(member: discord.Member, before: discord.VoiceState, after: discord.VoiceState):
    if member.bot:
        return
    in_vc_acum = bool(after and after.channel)
    era_in_vc = bool(before and before.channel)

    if in_vc_acum and member.id not in _VC_TASKS:
        _VC_TASKS[member.id] = asyncio.create_task(_bucla_vc_xp(member))
    elif not in_vc_acum and era_in_vc:
        task = _VC_TASKS.pop(member.id, None)
        if task and not task.done():
            task.cancel()

async def raspunde_social_natural(message: discord.Message) -> bool:
    if message.author.bot or not message.content:
        return False
    continut = message.content.strip()
    if len(continut) < 2 or continut.startswith("/"):
        return False

    este_mentionat = bot.user is not None and bot.user.mentioned_in(message)
    contine_nume_bot = any(k in continut.lower() for k in ("shd bot", "shd", "botule", "bă bot"))
    acum = time.monotonic()
    ultim_rasp = _LAST_BOT_CHAT_REPLY.get(message.channel.id, 0.0)

    # Răspunde mereu când e menționat direct, sau ocazional când e numit / prinde o discuție pe chat
    if este_mentionat:
        if acum - ultim_rasp < 3:
            return False
    elif contine_nume_bot and (acum - ultim_rasp >= 12) and random.random() < 0.65:
        pass
    elif (acum - ultim_rasp >= 45) and random.random() < 0.14:
        pass
    else:
        return False

    _LAST_BOT_CHAT_REPLY[message.channel.id] = acum

    client = globals().get("_GEMINI_CLIENT")
    if client is not None:
        try:
            prompt_social = (
                f"Ești SHD Bot, asistentul prietenos și implicat al serverului SHD • CREW "
                f"(creat de mihneabest12 / MIHNEATHEBEST1). Răspunde scurt (1-3 propoziții), "
                f"natural, în română, ca un coleg de discuție pe chat. "
                f"Utilizatorul {message.author.display_name} a spus: {continut}"
            )
            resp = await asyncio.to_thread(
                client.models.generate_content,
                model="gemini-2.5-flash",
                contents=prompt_social,
            )
            text_rasp = (getattr(resp, "text", None) or "").strip()
            if text_rasp:
                await message.reply(text_rasp[:1800], mention_author=False)
                return True
        except Exception:
            pass

    replici_locale = [
        f"Sunt pe fază, {message.author.display_name}! Cu ce vă mai încălziți azi pe chat?",
        f"Interesant punct de vedere, {message.author.display_name}. Cum vi se pare vouă pe server?",
        f"Hai că stau și eu pe lângă voi, {message.author.display_name} — ce mai punem la cale azi?",
    ]
    await message.reply(random.choice(replici_locale), mention_author=False)
    return True

@bot.tree.command(name="nivel", description="Arată nivelul și XP-ul separat pe Chat și pe VC")
@app_commands.describe(membru="Membrul pentru care vrei să vezi nivelul (opțional)")
async def cmd_nivel(interaction: discord.Interaction, membru: discord.Member | None = None):
    tinta = membru or (interaction.user if isinstance(interaction.user, discord.Member) else None)
    if not tinta:
        await interaction.response.send_message("Nu am putut identifica membrul.", ephemeral=True)
        return
    rec = _get_user_xp_record(tinta.id)
    chat_xp = int(rec["chat_xp"])
    vc_xp = int(rec["vc_xp"])
    chat_lv = xp_to_level(chat_xp)
    vc_lv = xp_to_level(vc_xp)
    chat_in_lv = chat_xp % XP_PER_LEVEL
    vc_in_lv = vc_xp % XP_PER_LEVEL

    embed = discord.Embed(
        title=f"📊 Nivel & XP — {tinta.display_name}",
        color=
if message.guild and not message.author.bot and not message.content.startswith("/"):
    acum = time.monotonic()
    if acum - _LAST_CHAT_XP.get(message.author.id, 0.0) >= COOLDOWN_CHAT_SEC:
        _LAST_CHAT_XP[message.author.id] = acum
        xp_c, lv_c, a_urcat = adauga_xp(message.author.id, "chat", random.randint(10, 20))
        if a_urcat:
            await message.channel.send(
                f"🎉 {message.author.mention} a ajuns la **Level {lv_c} pe Chat** (`{xp_c}` XP)!"
            )
    await raspunde_social_natural(message)
    replici_locale = [
        f"Sunt pe fază, {message.author.display_name}! Cu ce vă mai încălziți azi pe chat?",
        f"Interesant punct de vedere, {message.author.display_name}. Cum vi se pare vouă pe server?",
        f"Hai că stau și eu pe lângă voi, {message.author.display_name} — ce mai punem la cale azi?",
        f"Apropo, {message.author.display_name}, ce planuri aveți pe ziua de azi?",
        f"Bine zis, {message.author.display_name}! Mai intră cineva pe voice mai încolo?",
        f"Am prins ideea, {message.author.display_name} — chiar sunt curios ce zic și ceilalți.",
        f"Îmi place atmosfera de pe chat azi, {message.author.display_name}! Țineți-o tot așa.",
        f"Stai așa, {message.author.display_name}, că la asta chiar mă gândeam și eu acum!",
        f"Dacă aveți nevoie de o provocare sau o ruletă ca să animăm chatul, dați un `/provocare` sau `/ruleta`!",
        f"Cineva a adus vibe bun pe server azi — mulțumesc, {message.author.display_name}!",
        f"Mă bag și eu puțin în vorbă: ce joc sau muzică merge cel mai bine acum, {message.author.display_name}?",
        f"Eu sunt aici în culise, dar vă urmăresc! Ce noutăți mai aveți?",
        f"Bună energie, {message.author.display_name}! Dacă aveți vreo idee faină pentru server, merge un `/sugestie`.",
        f"Nu vă opriți din vorbit din cauza mea, {message.author.display_name}, îmi place să citesc ce mai puneți la cale.",
        f"Pe **SHD • CREW** nu e niciodată plictiseală, se pare!",
        f"Haha, tare asta, {message.author.display_name}! Mai zi!",
        f"Chiar aveam nevoie de o discuție faină azi. Cum vă merge, lume?",
        f"Să știți că am ochii pe voi... dar cu drag, {message.author.display_name}!",
        f"Dacă vreți să alegem ceva rapid și corect, băgați un `/alegere`!",
        f"Respect, {message.author.display_name}! Se vede că e activitate adevărată aici.",
    ]

