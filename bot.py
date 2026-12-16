import json
import os
import random
import time
import discord
from discord.ext import commands

XP_FILE = "xp_data.json"
MAX_LEVEL = 100
XP_PER_LEVEL = 100
MIHNEABEST12_COOLDOWN = 10.0

REPLICI_MIHNEABEST12 = [
    "Bă, {autor}, ai curaj să aduci vorba de `mihneabest12` aici? Vezi că te ia radarul SHD!",
    "Ia uite cine vorbește de `mihneabest12`... {autor}, mai ai mult până să ajungi la nivelul ăla!",
    "Stai cuminte, {autor}, că `mihneabest12` vede tot și nu iartă nimic!",
    "Auzi la {autor}, se ia de `mihneabest12` pe chat. Pe bune, {autor}, chiar vrei să începi?",
    "Notat, {autor}! `mihneabest12` tocmai a auzit ce ai zis — vezi cum te descurci acum!",
    "Ești curajos rău, {autor}, să pomenești de `mihneabest12` așa, din senin. Mai bagă o fisă!",
    "Calmează-te, {autor}, că `mihneabest12` joacă pe alt nivel față de ce zici tu acolo."
]

REPLICI_ROAST = [
    "{autor}, ai încercat să gândești azi sau ai lăsat creierul pe modul *power saving*?",
    "{autor}, ești dovada vie că și lag-ul are o personalitate.",
    "{autor}, dacă norocul ar fi o monedă, tu ai fi pe minus la bancă.",
    "{autor}, ai intrat pe server cu ping de 999 ms la glume bune."
]

CITATE_FUN = [
    "„Cine dă `!zilnic` la timp prinde XP fără să muncească.” — *Înțelepciunea SHD*",
    "„Nu contează de câte ori pici, contează să nu uiți să dai `!curata` după tine.” — *Codul Crew*",
    "„Un bot bun răspunde la `!ping`; un bot legendar se ia de cine zice `mihneabest12`.” — *Arhiva SHD*"
]

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents, help_command=None)
last_mihneabest12_reply = 0.0


def load_xp() -> dict:
    if not os.path.exists(XP_FILE):
        return {}
    try:
        with open(XP_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def save_xp(data: dict) -> None:
    with open(XP_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_user_record(data: dict, user_id: int) -> dict:
    key = str(user_id)
    if key not in data:
        data[key] = {"xp": 0, "level": 1, "last_daily": 0.0}
    return data[key]


def calc_level_and_xp(total_xp: int) -> tuple[int, int]:
    level = min(MAX_LEVEL, max(1, (total_xp // XP_PER_LEVEL) + 1))
    current_xp = total_xp if level >= MAX_LEVEL else (total_xp % XP_PER_LEVEL)
    return level, current_xp


async def add_xp(user_id: int, amount: int) -> tuple[int, int, bool]:
    data = load_xp()
    rec = get_user_record(data, user_id)
    old_level, _ = calc_level_and_xp(int(rec.get("xp", 0)))
    new_total = max(0, int(rec.get("xp", 0)) + amount)
    rec["xp"] = new_total
    new_level, cur_xp = calc_level_and_xp(new_total)
    rec["level"] = new_level
    save_xp(data)
    return new_level, cur_xp, new_level > old_level


def make_embed(title: str, description: str = "", color: discord.Color = discord.Color.blurple()) -> discord.Embed:
    emb = discord.Embed(title=f"SHD • CREW | {title}", description=description, color=color)
    emb.set_footer(text="SHD BOT • Prefix: !")
    return emb


@bot.event
async def on_ready():
    print(f"Botul este online ca {bot.user} (ID: {bot.user.id})")


@bot.event
async def on_message(message: discord.Message):
    global last_mihneabest12_reply
    if message.author.bot:
        return

    content_lower = message.content.lower()
    if "mihneabest12" in content_lower and not message.content.startswith("!"):
        now = time.time()
        if now - last_mihneabest12_reply >= MIHNEABEST12_COOLDOWN:
            last_mihneabest12_reply = now
            linie = random.choice(REPLICI_MIHNEABEST12).format(autor=message.author.mention)
            await message.channel.send(linie)

    if not message.content.startswith("!"):
        await add_xp(message.author.id, 5)

    await bot.process_commands(message)


# --- Cele 15 comenzi principale ---

@bot.command(name="crew")
async def crew_cmd(ctx: commands.Context):
    guild_name = ctx.guild.name if ctx.guild else "Server"
    member_count = ctx.guild.member_count if ctx.guild else 1
    emb = make_embed("Crew Info", f"Bun venit în **{guild_name}**!\nMembri totali: **{member_count}**\nNivel maxim XP: **{MAX_LEVEL}**.")
    await ctx.send(embed=emb)


@bot.command(name="duel")
async def duel_cmd(ctx: commands.Context, adversar: discord.Member = None):
    if adversar is None or adversar.bot or adversar.id == ctx.author.id:
        await ctx.send("Menționează un alt membru valid: `!duel @membru`")
        return
    castigator = random.choice([ctx.author, adversar])
    pierzator = adversar if castigator.id == ctx.author.id else ctx.author
    await add_xp(castigator.id, 25)
    emb = make_embed("Duel", f"{castigator.mention} l-a învins pe {pierzator.mention} și a primit **+25 XP**!")
    await ctx.send(embed=emb)


@bot.command(name="ruleta")
async def ruleta_cmd(ctx: commands.Context, pariu: str = "rosu"):
    optiuni = ["rosu", "negru", "verde"]
    ales = pariu.lower() if pariu.lower() in optiuni else random.choice(optiuni)
    rezultat = random.choices(optiuni, weights=[47, 47, 6], k=1)[0]
    if ales == rezultat:
        bonus = 60 if rezultat == "verde" else 20
        await add_xp(ctx.author.id, bonus)
        msg = f"A picat **{rezultat.upper()}**! Ai ghicit (`{ales}`) și ai luat **+{bonus} XP**."
    else:
        msg = f"A picat **{rezultat.upper()}** (ai ales `{ales}`). Mai încearcă!"
    await ctx.send(embed=make_embed("Ruletă", msg))


@bot.command(name="sondaj")
async def sondaj_cmd(ctx: commands.Context, *, intrebare: str = None):
    if not intrebare:
        await ctx.send("Folosește: `!sondaj Întrebarea ta`")
        return
    emb = make_embed("Sondaj", f"**{intrebare}**\n\n✅ Da\n❌ Nu")
    msg = await ctx.send(embed=emb)
    await msg.add_reaction("✅")
    await msg.add_reaction("❌")


@bot.command(name="curata")
@commands.has_permissions(manage_messages=True)
async def curata_cmd(ctx: commands.Context, numar: int = 5):
    limita = max(1, min(50, numar))
    stergeri = await ctx.channel.purge(limit=limita + 1)
    confirm = await ctx.send(f"Am șters **{max(0, len(stergeri) - 1)}** mesaje.", delete_after=4)
    _ = confirm


@curata_cmd.error
async def curata_error(ctx: commands.Context, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("Nu ai permisiunea **Manage Messages** pentru `!curata`.")


@bot.command(name="profil")
async def profil_cmd(ctx: commands.Context, membru: discord.Member = None):
    tinta = membru or ctx.author
    data = load_xp()
    rec = get_user_record(data, tinta.id)
    lvl, cur_xp = calc_level_and_xp(int(rec.get("xp", 0)))
    emb = make_embed("Profil", f"**Membru:** {tinta.mention}\n**Nivel:** {lvl}/{MAX_LEVEL}\n**XP curent:** {cur_xp}/{XP_PER_LEVEL}\n**XP total:** {int(rec.get('xp', 0))}")
    emb.set_thumbnail(url=tinta.display_avatar.url)
    await ctx.send(embed=emb)


@bot.command(name="avatar")
async def avatar_cmd(ctx: commands.Context, membru: discord.Member = None):
    tinta = membru or ctx.author
    emb = make_embed("Avatar", f"Avatarul lui {tinta.mention}")
    emb.set_image(url=tinta.display_avatar.url)
    await ctx.send(embed=emb)


@bot.command(name="moneda")
async def moneda_cmd(ctx: commands.Context):
    fata = random.choice(["Cap", "Pajură"])
    await ctx.send(embed=make_embed("Aruncă moneda", f"A ieșit: **{fata}**!"))


@bot.command(name="8ball")
async def eightball_cmd(ctx: commands.Context, *, intrebare: str = None):
    if not intrebare:
        await ctx.send("Pune o întrebare: `!8ball O să câștig azi?`")
        return
    raspunsuri = ["Da, clar.", "Nu prea pare.", "Întreabă mai târziu.", "Șanse mari!", "Puțin probabil.", "Sigur că da!"]
    await ctx.send(embed=make_embed("8-Ball", f"**Întrebare:** {intrebare}\n**Răspuns:** {random.choice(raspunsuri)}"))


@bot.command(name="xp")
async def xp_cmd(ctx: commands.Context, membru: discord.Member = None):
    tinta = membru or ctx.author
    data = load_xp()
    rec = get_user_record(data, tinta.id)
    lvl, cur_xp = calc_level_and_xp(int(rec.get("xp", 0)))
    await ctx.send(embed=make_embed("XP", f"{tinta.mention} are **Nivel {lvl}/{MAX_LEVEL}** și **{cur_xp}/{XP_PER_LEVEL} XP** (total: **{int(rec.get('xp', 0))} XP**)."))


@bot.command(name="topxp")
async def topxp_cmd(ctx: commands.Context):
    data = load_xp()
    sortat = sorted(data.items(), key=lambda item: int(item[1].get("xp", 0)), reverse=True)[:10]
    if not sortat:
        await ctx.send(embed=make_embed("Top XP", "Nu există încă date de XP salvate."))
        return
    linii = []
    for idx, (uid, info) in enumerate(sortat, start=1):
        total = int(info.get("xp", 0))
        lvl, _ = calc_level_and_xp(total)
        linii.append(f"**{idx}.** <@{uid}> — Nivel **{lvl}** ({total} XP)")
    await ctx.send(embed=make_embed("Top XP", "\n".join(linii)))


@bot.command(name="zilnic")
async def zilnic_cmd(ctx: commands.Context):
    data = load_xp()
    rec = get_user_record(data, ctx.author.id)
    now = time.time()
    last = float(rec.get("last_daily", 0.0))
    cooldown = 86400.0
    if now - last < cooldown:
        ramas = int(cooldown - (now - last))
        ore = ramas // 3600
        min_r = (ramas % 3600) // 60
        await ctx.send(f"Ai luat deja recompensa zilnică. Revino în **{ore}h {min_r}m**.")
        return
    rec["last_daily"] = now
    rec["xp"] = int(rec.get("xp", 0)) + 50
    lvl, cur_xp = calc_level_and_xp(int(rec["xp"]))
    rec["level"] = lvl
    save_xp(data)
    await ctx.send(embed=make_embed("Recompensă zilnică", f"Ai primit **+50 XP**! Acum ai **Nivel {lvl}** ({cur_xp}/{XP_PER_LEVEL} XP)."))


@bot.command(name="zar")
async def zar_cmd(ctx: commands.Context, fete: int = 6):
    fete_safe = max(2, min(100, fete))
    rez = random.randint(1, fete_safe)
    await ctx.send(embed=make_embed("Zar", f"Ai dat **{rez}** (zar de {fete_safe} fețe)."))


@bot.command(name="reguli")
async def reguli_cmd(ctx: commands.Context):
    reguli_text = (
        "1. Respectă membrii și staff-ul serverului.\n"
        "2. Fără spam, link-uri malițioase sau abuz de comenzi.\n"
        "3. Folosește canalele conform scopului lor."
    )
    await ctx.send(embed=make_embed("Reguli", reguli_text))


@bot.command(name="ajutor")
async def ajutor_cmd(ctx: commands.Context):
    comenzi_15 = "`!crew`, `!duel`, `!ruleta`, `!sondaj`, `!curata`, `!profil`, `!avatar`, `!moneda`, `!8ball`, `!xp`, `!topxp`, `!zilnic`, `!zar`, `!reguli`, `!ajutor`"
    comenzi_fun = "`!mihneabest12`, `!alege`, `!zaruri`, `!noroc`, `!quote`, `!roast`"
    emb = make_embed(
        "Ajutor (15 comenzi + 6 extra)",
        f"**Cele 15 comenzi:**\n{comenzi_15}\n\n**Comenzi extra & fun:**\n{comenzi_fun}\n\n*Menționarea `mihneabest12` pe chat declanșează și replici automate în română.*"
    )
    await ctx.send(embed=emb)


# --- Reacția la tine + 5 comenzi extra de fun ---

@bot.command(name="mihneabest12")
async def mihneabest12_cmd(ctx: commands.Context):
    linie = random.choice(REPLICI_MIHNEABEST12).format(autor=ctx.author.mention)
    await ctx.send(linie)


@bot.command(name="alege")
async def alege_cmd(ctx: commands.Context, *, optiuni: str = None):
    if not optiuni or "|" not in optiuni:
        await ctx.send("Folosește: `!alege opțiune 1 | opțiune 2 | opțiune 3`")
        return
    lista = [x.strip() for x in optiuni.split("|") if x.strip()]
    if len(lista) < 2:
        await ctx.send("Adaugă cel puțin două opțiuni separate prin `|`.")
        return
    await ctx.send(embed=make_embed("Alegere", f"Aleg: **{random.choice(lista)}**"))


@bot.command(name="zaruri")
async def zaruri_cmd(ctx: commands.Context, numar: int = 2):
    n = max(1, min(10, numar))
    aruncari = [random.randint(1, 6) for _ in range(n)]
    await ctx.send(embed=make_embed("Zaruri", f"Zaruri ({n}): `{aruncari}`\nSuma: **{sum(aruncari)}**"))


@bot.command(name="noroc")
async def noroc_cmd(ctx: commands.Context, membru: discord.Member = None):
    tinta = membru or ctx.author
    procent = random.randint(0, 100)
    await ctx.send(embed=make_embed("Nivel noroc", f"Norocul lui {tinta.mention} azi este de **{procent}%**."))


@bot.command(name="quote")
async def quote_cmd(ctx: commands.Context):
    await ctx.send(embed=make_embed("Citat SHD", random.choice(CITATE_FUN)))


@bot.command(name="roast")
async def roast_cmd(ctx: commands.Context, membru: discord.Member = None):
    tinta = membru or ctx.author
    linie = random.choice(REPLICI_ROAST).format(autor=tinta.mention)
    await ctx.send(embed=make_embed("Roast", linie))


token = os.getenv("DISCORD_TOKEN")
if not token:
    raise RuntimeError("Setează variabila de mediu DISCORD_TOKEN înainte de a porni bot.py.")
bot.run(token)
  REPLICI_MIHNEABEST12 = [
    "Bă, {autor}, ai avut tupeu să aduci vorba de `mihneabest12` pe chat fix acum? Vezi că radarul SHD a prins semnalul din prima secundă și deja se analizează fiecare cuvânt!",
    "Ia uite cine s-a trezit să vorbească de `mihneabest12` pe canal... {autor}, mai ai mult de tras, de citit și de exersat până să te apropii măcar de nivelul ăla!",
    "Stai cuminte pe loc, {autor}, că `mihneabest12` vede tot ce se mișcă pe server, ține minte fiecare mesaj și nu iartă nimic atunci când se trece limita!",
    "Auzi la {autor}, se ia de `mihneabest12` de parcă ar fi o glumă oarecare pe care o arunci la întâmplare. Pe bune, {autor}, chiar vrei să începi discuția asta chiar aici?",
    "Notat la dosar, {autor}! `mihneabest12` tocmai a aflat ce ai zis pe chat, așa că fii foarte atent pe unde calci și ce scrii de acum înainte!",
    "Ești curajos rău, {autor}, să pomenești de `mihneabest12` așa, din senin, fără niciun motiv întemeiat. Mai bagă o fisă și gândește-te de două ori data viitoare!",
    "Calmează-te un pic, {autor}, că `mihneabest12` joacă pe alt nivel față de ce încerci tu să spui aici și diferența se vede de la o poștă!",
    "Serios acum, {autor}, chiar credeai că poți arunca numele `mihneabest12` pe aici fără să se întoarcă nimeni să te întrebe de sănătate? Hai că ai curaj, nu glumă!",
    "Mare atenție, {autor}, că ai deschis un subiect greu pe server: când vine vorba de `mihneabest12`, glumele ieftine se întorc repede împotriva celui care le scrie!",
    "Păi bine, {autor}, intri pe chat, arunci `mihneabest12` în propoziție și te aștepți să treacă neobservat? Nicio șansă, echipa SHD a pus deja lupa pe mesajul tău!",
    "Nu te grăbi așa, {autor}, că `mihneabest12` are deja ochii pe discuția asta și știe exact cine încearcă să facă pe interesantul pe seama lui!",
    "Dacă tot ai pomenit de `mihneabest12`, {autor}, măcar fă-o cu cap, nu pe grabă și fără logică, că altfel rămâi doar cu ecoul pe canal!",
    ]
REPLICI_MIHNEABEST12 = [
    "Bă, {autor}, chiar credeai că te bagă cineva în seamă dacă pomenești de `mihneabest12`? Sună mai mult a disperare după atenție decât a glumă reușită!",
    "Ia uite-l pe {autor}, vorbește de `mihneabest12` de parcă ar avea el vreo greutate pe serverul ăsta. Realitatea e că abia te ții după ritm!",
    "Stai cuminte, {autor}, că să te iei de `mihneabest12` cu replici atât de slabe e ca și cum ai încerca să impresionezi fără să ai cu ce!",
    "Auzi la {autor}, aruncă numele `mihneabest12` pe chat crezând că prinde curaj din asta. Păi dacă asta e tot ce poți, e chiar trist!",
    "Serios, {autor}, de fiecare dată când deschizi gura pe tema `mihneabest12` scoți o variantă și mai obosită. Mai exersează înainte să intri în discuție!",
    "Nu te mai da mare, {autor}, că `mihneabest12` joacă în altă ligă, iar tu te împiedici chiar și în propriile mesaje pe canal!",
    "E amuzant cum {autor} crede că face valuri cu `mihneabest12`, când de fapt mesajul tău pare scris pe fugă, fără pic de logică și fără niciun efect!",
    "Vezi-ți de lungul nasului, {autor}, că ai pomenit de `mihneabest12` degeaba: nici măcar n-ai reușit să zici ceva memorabil, doar ai umplut chat-ul degeaba!",
    "Mare curaj pe {autor} tastatura în mână, dar când vine vorba de `mihneabest12` se vede clar că vorbești mult și spui nimic!",
    "Păi bine, {autor}, atâta imaginație ai avut să aduci `mihneabest12` în vorbă? Până și botul ăsta are replici mai ascuțite decât ce ai scris tu!",
    "Calmează-te, {autor}, că nu impresionezi pe nimeni cu glume răsuflate pe seama lui `mihneabest12` — pare mai mult că te dai singur de gol!",
    "Dacă tot încerci să-l înțepi pe `mihneabest12`, {autor}, măcar vino cu ceva care să nu sune ca o încercare ratată de a părea interesant!",
]

import random
import discord
from discord import app_commands
from discord.ext import commands

intents = discord.Intents.default()
intents.message_content = True


class SHDBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        # Sincronizează comenzile slash (/) la pornire
        await self.tree.sync()


bot = SHDBot()


@bot.tree.command(name="roast", description="Trimite o replică acidă către un utilizator")
@app_commands.describe(membru="Persoana vizată")
async def roast_slash(interaction: discord.Interaction, membru: discord.Member):
    linie = random.choice(REPLICI_ROAST).format(autor=membru.mention)
    await interaction.response.send_message(linie)


@bot.tree.command(name="mihneabest12", description="Aruncă o replică legată de mihneabest12")
async def mihneabest12_slash(interaction: discord.Interaction):
    linie = random.choice(REPLICI_MIHNEABEST12).format(autor=interaction.user.mention)
    await interaction.response.send_message(linie)
                         
