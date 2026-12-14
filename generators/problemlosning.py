import math
import random
from typing import List, Optional
import plotly.graph_objects as go

# Byt ut importvägen så att den matchar var din Uppgift-klass ligger
from models import Uppgift


# =============================================================================
# HJÄLPFUNKTIONER
# =============================================================================

def sv_tal(varde: float, decimaler: int = 2) -> str:
    """Formaterar tal med svenskt decimalkomma utan onödiga slutnollor."""
    if abs(varde - round(varde)) < 1e-9:
        return str(int(round(varde)))
    s = f"{varde:.{decimaler}f}".rstrip("0").rstrip(".")
    return s.replace(".", ",")


def sv_latex(varde: float, decimaler: int = 2) -> str:
    """Formaterar tal med svenskt decimalkomma för LaTeX ({,})."""
    return sv_tal(varde, decimaler).replace(",", "{,}")


def _skapa_parabel_figur(
    x_vals: List[float],
    y_vals: List[float],
    titel: str,
    annoteringar: list,
) -> go.Figure:
    """Skapar en ren, ej skalenlig Plotly-skiss utan utskrivna axelvärden."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=x_vals,
        y=y_vals,
        mode="lines",
        line=dict(color="#1f77b4", width=3),
        hoverinfo="skip",
        showlegend=False,
    ))
    fig.add_hline(y=0, line_color="#444", line_width=2)

    for ann in annoteringar:
        fig.add_annotation(**ann)

    fig.update_layout(
        title=dict(text=titel, x=0.5, font=dict(size=14)),
        xaxis=dict(showticklabels=False, showgrid=False, zeroline=False),
        yaxis=dict(showticklabels=False, showgrid=False, zeroline=False, rangemode="tozero"),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=20, r=20, t=40, b=20),
        height=260,
    )
    return fig


# =============================================================================
# NIVÅ 1 – Textproblem & linjär/enkel modellering (E–C-nivå)
# =============================================================================

def gen_break_even_vinst() -> Uppgift:
    teman = [
        ("Sandor driver ett UF-företag som bakar och säljer makroner", "makron", "makroner", "bakutrustning och förpackningar"),
        ("En skolklass trycker och säljer tygkassar för att samla in pengar till en klassresa", "tygkasse", "tygkassar", "tryckschablon och startavgift"),
        ("Maya säljer hembakade kanelbullar på en lokal marknad", "kanelbulle", "kanelbullar", "bordshyra och skyltar"),
        ("Ett ungdomslag säljer egentillverkade nyckelringar", "nyckelring", "nyckelringar", "verktyg och startmaterial"),
    ]
    intro, sing, plur, fast_beskr = random.choice(teman)

    rorlig = random.choice([8, 10, 12, 15, 18, 20, 25])
    marginal = random.choice([12, 15, 18, 20, 25, 30, 35, 40])
    pris = rorlig + marginal
    fast = random.randint(4, 25) * 100 + random.choice([0, 50])

    break_even = fast / marginal
    minsta_antal = (fast // marginal) + 1  # Strikt vinst > 0

    fraga = (
        f"{intro}. Den fasta kostnaden för {fast_beskr} är **{fast} kr**.\n\n"
        f"Tillverkningskostnaden är **{rorlig} kr** per {sing}, och försäljningspriset är **{pris} kr** per {sing}.\n\n"
        f"Hur många {plur} måste minst säljas för att verksamheten ska gå med **vinst**?"
    )

    if fast % marginal == 0:
        avrund_rad = (
            f"Vid exakt ${int(break_even)}$ {plur} är vinsten $0$ kr (varken vinst eller förlust). "
            f"För att gå med **vinst** krävs därför minst **${minsta_antal}$ {plur}**."
        )
    else:
        avrund_rad = (
            f"Eftersom man bara kan sälja hela {plur} avrundar vi uppåt till närmaste heltal: "
            f"**${minsta_antal}$ {plur}**."
        )

    losning = (
        f"Låt $x$ vara antalet sålda {plur}.\n\n"
        f"**Kostnad:** $K(x) = {fast} + {rorlig}x$\n\n"
        f"**Intäkt:** $I(x) = {pris}x$\n\n"
        f"För att gå med vinst måste intäkten vara större än kostnaden ($I(x) > K(x)$):\n"
        f"$${pris}x > {fast} + {rorlig}x$$\n"
        f"$${marginal}x > {fast}$$\n"
        f"$$x > \\frac{{{fast}}}{{{marginal}}} \\approx {sv_latex(break_even, 2)}$$\n\n"
        f"{avrund_rad}"
    )

    return Uppgift(
        fraga=fraga,
        svar=minsta_antal,
        losning=losning,
        niva=1,
        typ="break_even_vinst",
        input_typ="text",
        svarstyp="int",
        suffix="st",
        info_box_text="Kom ihåg att gå med vinst betyder att intäkten är strikt större än kostnaden.",
    )


def gen_ekv_system_rabatt() -> Uppgift:
    par = [
        ("en surfplatta", "en högtalare", "surfplatta", "högtalare", "Surfplattan", "högtalaren", "Surfplatta (kr)", "Högtalare (kr)", (1200, 3500), (400, 1200)),
        ("ett par löparskor", "en träningsjacka", "par löparskor", "träningsjacka", "Löparskorna", "träningsjackan", "Löparskor (kr)", "Träningsjacka (kr)", (600, 1600), (400, 1000)),
        ("en ryggsäck", "en termos", "ryggsäck", "termos", "Ryggsäcken", "termosen", "Ryggsäck (kr)", "Termos (kr)", (400, 1200), (160, 500)),
        ("en stekpanna", "en kastrull", "stekpanna", "kastrull", "Stekpannan", "kastrullen", "Stekpanna (kr)", "Kastrull (kr)", (300, 900), (200, 700)),
    ]
    obest_a, obest_b, kort_a, kort_b, best_a, best_b, lbl_a, lbl_b, intervall_a, intervall_b = random.choice(par)
    rabatt_procent = random.choice([20, 25, 40, 50])
    rabatt_faktor = (100 - rabatt_procent) / 100

    steg_b = 20 if rabatt_procent in (20, 25, 40) else 10
    pris_a = random.randrange(intervall_a[0], intervall_a[1] + 1, 50)
    pris_b = random.randrange(intervall_b[0], intervall_b[1] + 1, steg_b)
    while pris_a == pris_b:
        pris_b = random.randrange(intervall_b[0], intervall_b[1] + 1, steg_b)

    p1 = pris_a + pris_b
    p2 = int(round(2 * pris_a + rabatt_faktor * pris_b))

    fraga = (
        f"En butik säljer två olika paketerbjudanden med {obest_a} och {obest_b}:\n\n"
        f"* **Paket 1:** 1 st {kort_a} och 1 st {kort_b} till ordinarie pris kostar totalt **{p1} kr**.\n"
        f"* **Paket 2:** 2 st {kort_a} till ordinarie pris och 1 st {kort_b} med **{rabatt_procent} % rabatt** kostar totalt **{p2} kr**.\n\n"
        f"Bestäm det ordinarie priset för respektive vara."
    )

    koeff_a_diff = 2 - rabatt_faktor
    p2_minus_p1_f = p2 - rabatt_faktor * p1

    losning = (
        f"Låt $x$ vara ordinarie pris för {obest_a} och $y$ vara ordinarie pris för {obest_b}.\n\n"
        f"Rabatten på {rabatt_procent} % ger förändringsfaktorn ${sv_latex(rabatt_faktor, 2)}$. "
        f"Vi får ekvationssystemet:\n"
        f"$$\\begin{{cases}} x + y = {p1} \\\\ 2x + {sv_latex(rabatt_faktor, 2)}y = {p2} \\end{{cases}}$$\n\n"
        f"Ur den första ekvationen får vi $y = {p1} - x$. Sätt in detta i den andra ekvationen:\n"
        f"$$2x + {sv_latex(rabatt_faktor, 2)}({p1} - x) = {p2}$$\n"
        f"$$2x + {sv_latex(rabatt_faktor * p1, 2)} - {sv_latex(rabatt_faktor, 2)}x = {p2}$$\n"
        f"$${sv_latex(koeff_a_diff, 2)}x = {sv_latex(p2_minus_p1_f, 2)}$$\n"
        f"$$x = \\frac{{{sv_latex(p2_minus_p1_f, 2)}}}{{{sv_latex(koeff_a_diff, 2)}}} = {pris_a}$$\n\n"
        f"Då blir $y = {p1} - {pris_a} = {pris_b}$.\n\n"
        f"**Svar:** {best_a} kostar **{pris_a} kr** och {best_b} kostar **{pris_b} kr**."
    )

    return Uppgift(
        fraga=fraga,
        svar=(pris_a, pris_b),
        losning=losning,
        niva=1,
        typ="ekv_system_rabatt",
        input_typ="flera_text",
        svarstyp="punkt",
        labels=[lbl_a, lbl_b],
        info_box_text="Ange ordinarie pris i hela kronor för båda varorna.",
    )


def gen_linjar_okning_traning() -> Uppgift:
    teman = [
        ("Albin", "simmade"),
        ("Lena", "sprang"),
        ("Samir", "rodde"),
        ("Freja", "åkte skidor"),
    ]
    namn, preteritum = random.choice(teman)

    k = random.choice([2, 3, 4])
    k_ord = {2: "dubbelt", 3: "tre gånger", 4: "fyra gånger"}[k]
    n_minus_1 = random.choice([4, 5, 6, 8, 10])
    n = n_minus_1 + 1

    d_kandidater = [d for d in range(50, 451, 25) if (n_minus_1 * d) % (k - 1) == 0]
    d = random.choice(d_kandidater)
    x = (n_minus_1 * d) // (k - 1)
    distans_vecka_n = k * x

    fraga = (
        f"{namn} följer ett träningsschema och ökar sin distans med **{d} m** varje vecka.\n\n"
        f"Vecka {n} {preteritum} {namn} **{k_ord} så långt** som under vecka 1.\n\n"
        f"Hur långt {preteritum} {namn} under **vecka {n}**?"
    )

    losning = (
        f"Låt $x$ vara sträckan (i meter) som {namn} {preteritum} under vecka 1.\n\n"
        f"Mellan vecka 1 och vecka {n} sker det ${n} - 1 = {n_minus_1}$ ökningar på ${d}$ m vardera. "
        f"Sträckan vecka {n} är alltså $x + {n_minus_1} \\cdot {d} = x + {n_minus_1 * d}$.\n\n"
        f"Eftersom sträckan vecka {n} också är ${k}x$ får vi ekvationen:\n"
        f"$$x + {n_minus_1 * d} = {k}x$$\n"
        f"$${n_minus_1 * d} = {k - 1}x$$\n"
        f"$$x = \\frac{{{n_minus_1 * d}}}{{{k - 1}}} = {x}\\text{{ m}}$$\n\n"
        f"Under vecka {n} {preteritum} {namn} därför:\n"
        f"$${k} \\cdot {x} = {distans_vecka_n}\\text{{ m}}$$"
    )

    return Uppgift(
        fraga=fraga,
        svar=distans_vecka_n,
        losning=losning,
        niva=1,
        typ="linjar_okning_traning",
        input_typ="text",
        svarstyp="int",
        suffix="m",
        info_box_text="Tänk på hur många gånger sträckan hinner öka från vecka 1 till slutveckan.",
    )


def gen_summa_produkt_tal() -> Uppgift:
    a = random.randint(3, 18)
    b = random.randint(a + 2, a + 16)
    S = a + b
    P = a * b

    fraga_storsta = random.choice([True, False])
    mal_ord = "största" if fraga_storsta else "minsta"
    svar = b if fraga_storsta else a

    fraga = (
        f"Summan av två positiva tal är **{S}** och deras produkt är **{P}**.\n\n"
        f"Bestäm det **{mal_ord}** av de två talen."
    )

    halva_S = S / 2
    diskriminant = halva_S**2 - P
    rot = math.sqrt(diskriminant)

    losning = (
        f"Låt det ena talet vara $x$. Då är det andra talet ${S} - x$.\n\n"
        f"Produkten av talen är ${P}$, vilket ger andragradsekvationen:\n"
        f"$$x({S} - x) = {P}$$\n"
        f"$${S}x - x^2 = {P}$$\n"
        f"$$x^2 - {S}x + {P} = 0$$\n\n"
        f"Vi löser med pq-formeln:\n"
        f"$$x = {sv_latex(halva_S, 1)} \\pm \\sqrt{{({sv_latex(halva_S, 1)})^2 - {P}}}$$\n"
        f"$$x = {sv_latex(halva_S, 1)} \\pm \\sqrt{{{sv_latex(diskriminant, 2)}}}$$\n"
        f"$$x = {sv_latex(halva_S, 1)} \\pm {sv_latex(rot, 1)}$$\n\n"
        f"Det ger de två talen $x_1 = {a}$ och $x_2 = {b}$.\n"
        f"Det {mal_ord} av talen är alltså **{svar}**."
    )

    return Uppgift(
        fraga=fraga,
        svar=svar,
        losning=losning,
        niva=1,
        typ="summa_produkt_tal",
        input_typ="text",
        svarstyp="int",
    )


def gen_potensformel_kontext() -> Uppgift:
    variant = random.choice(["beaufort", "bromsstracka", "pendel"])

    if variant == "beaufort":
        B_svar = random.randint(4, 12)
        v_avrund = round(0.8365 * (B_svar ** 1.5), 1)
        B_beraknad = (v_avrund / 0.8365) ** (1 / 1.5)
        svar = int(round(B_beraknad))

        fraga = (
            f"Sambandet mellan vindhastigheten $v$ (i m/s) och vindstyrkan $B$ på Beaufortskalan "
            f"beskrivs med formeln:\n\n"
            f"$$v = 0{{,}}8365 \\cdot B^{{1{{,}}5}}$$\n\n"
            f"En stormig dag uppmäts vindhastigheten till **{sv_tal(v_avrund, 1)} m/s**.\n\n"
            f"Vilken vindstyrka $B$ på Beaufortskalan motsvarar detta? Svara avrundat till närmaste heltal."
        )

        losning = (
            f"Sätt in $v = {sv_latex(v_avrund, 1)}$ i formeln:\n"
            f"$${sv_latex(v_avrund, 1)} = 0{{,}}8365 \\cdot B^{{1{{,}}5}}$$\n"
            f"Dividera båda led med $0{{,}}8365$:\n"
            f"$$B^{{1{{,}}5}} = \\frac{{{sv_latex(v_avrund, 1)}}}{{0{{,}}8365}} \\approx {sv_latex(v_avrund / 0.8365, 2)}$$\n"
            f"Upphöj båda led till $\\frac{{1}}{{1{{,}}5}}$:\n"
            f"$$B = \\left(\\frac{{{sv_latex(v_avrund, 1)}}}{{0{{,}}8365}}\\right)^{{\\frac{{1}}{{1{{,}}5}}}} "
            f"\\approx {sv_latex(B_beraknad, 2)} \\approx {svar}$$"
        )

        return Uppgift(
            fraga=fraga,
            svar=svar,
            losning=losning,
            niva=1,
            typ="potensformel_kontext",
            input_typ="text",
            svarstyp="int",
            suffix="",
        )

    elif variant == "bromsstracka":
        v_svar = random.choice([30, 40, 50, 60, 70, 80, 90, 100, 110])
        k = 0.006
        s_val = round(k * (v_svar ** 2), 1)
        kvot = s_val / k

        fraga = (
            f"På torr asfalt kan en bils bromssträcka $s$ (i meter) vid hastigheten $v$ (i km/h) "
            f"uppskattas med formeln:\n\n"
            f"$$s = 0{{,}}006 \\cdot v^2$$\n\n"
            f"Efter en kraftig inbromsning uppmäts bromsspåren till **{sv_tal(s_val, 1)} meter**.\n\n"
            f"Vilken hastighet hade bilen när inbromsningen började? Svara i hela km/h."
        )

        losning = (
            f"Sätt in $s = {sv_latex(s_val, 1)}$ i formeln:\n"
            f"$${sv_latex(s_val, 1)} = 0{{,}}006 \\cdot v^2$$\n"
            f"$$v^2 = \\frac{{{sv_latex(s_val, 1)}}}{{0{{,}}006}} = {sv_latex(kvot, 1)}$$\n"
            f"Eftersom hastigheten är positiv tar vi den positiva roten:\n"
            f"$$v = \\sqrt{{{sv_latex(kvot, 1)}}} = {v_svar}\\text{{ km/h}}$$"
        )

        return Uppgift(
            fraga=fraga,
            svar=v_svar,
            losning=losning,
            niva=1,
            typ="potensformel_kontext",
            input_typ="text",
            svarstyp="int",
            suffix="km/h",
        )

    else:
        L_svar = random.choice([0.25, 0.36, 0.49, 0.64, 0.81, 1.0, 1.44, 1.96, 2.25])
        T_val = round(2.0 * math.sqrt(L_svar), 2)
        halva_T = T_val / 2.0

        fraga = (
            f"Svängningstiden $T$ (i sekunder) för en pendel med längden $L$ (i meter) "
            f"ges ungefär av formeln:\n\n"
            f"$$T = 2{{,}}0 \\cdot L^{{0{{,}}5}}$$\n\n"
            f"Hur lång måste pendeln vara för att svängningstiden ska bli **{sv_tal(T_val, 2)} sekunder**? "
            f"Svara i meter med två decimaler."
        )

        losning = (
            f"Sätt in $T = {sv_latex(T_val, 2)}$ i formeln:\n"
            f"$${sv_latex(T_val, 2)} = 2{{,}}0 \\cdot L^{{0{{,}}5}}$$\n"
            f"$$L^{{0{{,}}5}} = \\frac{{{sv_latex(T_val, 2)}}}{{2{{,}}0}} = {sv_latex(halva_T, 2)}$$\n"
            f"Kvadrera båda led (upphöj till $2$):\n"
            f"$$L = ({sv_latex(halva_T, 2)})^2 = {sv_latex(L_svar, 2)}\\text{{ m}}$$"
        )

        return Uppgift(
            fraga=fraga,
            svar=L_svar,
            losning=losning,
            niva=1,
            typ="potensformel_kontext",
            input_typ="text",
            svarstyp="float",
            tolerans=0.02,
            suffix="m",
        )


def gen_tolka_modell_text() -> Uppgift:
    variant = random.choice(["skivstang", "hantverkare", "exponentiell_tolkning", "ekvationssystem_tolkning"])

    if variant == "skivstang":
        stang = random.choice([15, 20])
        vikt = random.choice([5, 10, 15, 20])
        fraga_typ = random.choice(["k", "m"])

        if fraga_typ == "m":
            ratt = f"Själva skivstången väger {stang} kg utan viktskivor."
            alternativ = [
                ratt,
                f"Varje par viktskivor väger {stang} kg.",
                f"Det får plats högst {stang} viktskivor på stången.",
                f"Totalvikten ökar med {stang} kg för varje ny viktskiva.",
            ]
            fraga = (
                f"Clive tränar med skivstång. Totalvikten $y$ (i kg) beskrivs av formeln "
                f"$y = {stang} + {2 * vikt}x$, där $x$ är antalet par viktskivor som sätts på stången.\n\n"
                f"Vad beskriver talet **{stang}** i detta sammanhang?"
            )
            losning = (
                f"När $x = 0$ (inga viktskivor påsatta) blir $y = {stang}$. "
                f"Konstanttermen $m = {stang}$ anger alltså startvärdet, det vill säga att själva skivstången väger **{stang} kg**."
            )
        else:
            ratt = f"Totalvikten ökar med {2 * vikt} kg för varje par viktskivor som sätts på."
            alternativ = [
                ratt,
                f"Själva skivstången väger {2 * vikt} kg.",
                f"Clive använder totalt {2 * vikt} viktskivor.",
                f"Varje enskild viktskiva väger {2 * vikt} kg.",
            ]
            fraga = (
                f"Clive tränar med skivstång. Totalvikten $y$ (i kg) beskrivs av formeln "
                f"$y = {stang} + {2 * vikt}x$, där $x$ är antalet par viktskivor som sätts på stången.\n\n"
                f"Vad beskriver talet **{2 * vikt}** i detta sammanhang?"
            )
            losning = (
                f"Talet framför $x$ är riktningskoefficienten ($k$-värdet). "
                f"Det anger hur mycket $y$ ökar när $x$ ökar med $1$, alltså att totalvikten ökar med **{2 * vikt} kg** per par viktskivor."
            )

    elif variant == "hantverkare":
        framkorning = random.choice([350, 450, 500, 650])
        timpris = random.choice([420, 480, 550, 620])
        ratt = f"Timkostnaden är {timpris} kr och framkörningsavgiften är {framkorning} kr."
        alternativ = [
            ratt,
            f"Timkostnaden är {framkorning} kr och framkörningsavgiften är {timpris} kr.",
            f"Arbetet tar alltid {timpris} minuter och kostar {framkorning} kr.",
            f"Priset ökar med {framkorning} kr för varje timme utöver den första.",
        ]
        fraga = (
            f"En elektriker tar betalt enligt funktionen $K(t) = {framkorning} + {timpris}t$, "
            f"där $K$ är totalkostnaden i kronor och $t$ är antalet arbetade timmar.\n\n"
            f"Vilket påstående stämmer?"
        )
        losning = (
            f"I den linjära modellen $K(t) = m + kt$ motsvarar $m = {framkorning}$ den fasta startkostnaden (framkörningsavgiften) "
            f"och $k = {timpris}$ kostnaden per timme."
        )

    elif variant == "exponentiell_tolkning":
        start = random.choice([8000, 12000, 15000, 25000])
        p = random.choice([6, 8, 12, 15])
        okar = random.choice([True, False])
        ff = 1 + p / 100 if okar else 1 - p / 100
        if okar:
            ratt = f"Värdet ökar med {p} % per år."
            alternativ = [
                ratt,
                f"Värdet ökar med {p} kr per år.",
                f"Värdet minskar med {p} % per år.",
                f"Värdet ökar med {int(round(ff * 100))} % per år.",
            ]
            losning = (
                f"Förändringsfaktorn är ${sv_latex(ff, 2)} = 1 + {sv_latex(p / 100, 2)}$, "
                f"vilket innebär en årlig procentuell **ökning med {p} %**."
            )
        else:
            ratt = f"Värdet minskar med {p} % per år."
            alternativ = [
                ratt,
                f"Värdet minskar med {100 - p} % per år.",
                f"Värdet ökar med {100 - p} % per år.",
                f"Värdet minskar med {p} kr per år.",
            ]
            losning = (
                f"Förändringsfaktorn är ${sv_latex(ff, 2)} = 1 - {sv_latex(p / 100, 2)}$, "
                f"vilket innebär en årlig procentuell **minskning med {p} %**."
            )
        fraga = (
            f"Värdet $V$ (i kronor) på en samlarklocka efter $t$ år beskrivs av modellen:\n\n"
            f"$$V(t) = {start} \\cdot {sv_latex(ff, 2)}^t$$\n\n"
            f"Hur förändras klockans värde enligt modellen?"
        )

    else:
        vuxen_pris = random.choice([120, 140, 150])
        barn_pris = random.choice([60, 70, 80])
        tot_antal = random.choice([40, 50, 60])
        n_v = tot_antal // 2 + 5
        n_b = tot_antal - n_v
        tot_intakt = n_v * vuxen_pris + n_b * barn_pris

        ratt = "x är antalet vuxenbiljetter och y är antalet barnbiljetter."
        alternativ = [
            ratt,
            "x är priset för en vuxenbiljett och y är priset för en barnbiljett.",
            "x är totala intäkten från vuxna och y är totala intäkten från barn.",
            "x är antalet sålda biljetter och y är totala intäkten i kronor.",
        ]
        fraga = (
            f"På en biograf kostar en vuxenbiljett {vuxen_pris} kr och en barnbiljett {barn_pris} kr. "
            f"Till en föreställning såldes totalt {tot_antal} biljetter för sammanlagt {tot_intakt} kr.\n\n"
            f"Situationen beskrivs med ekvationssystemet:\n"
            f"$$\\begin{{cases}} x + y = {tot_antal} \\\\ {vuxen_pris}x + {barn_pris}y = {tot_intakt} \\end{{cases}}$$\n\n"
            f"Vad står variablerna $x$ och $y$ för?"
        )
        losning = (
            f"Eftersom $x + y = {tot_antal}$ (det totala antalet biljetter) och $x$ multipliceras med "
            f"vuxenpriset ${vuxen_pris}$ kr medan $y$ multipliceras med barnpriset ${barn_pris}$ kr, "
            f"måste $x$ vara **antalet vuxenbiljetter** och $y$ vara **antalet barnbiljetter**."
        )

    random.shuffle(alternativ)
    return Uppgift(
        fraga=fraga,
        svar=ratt,
        losning=losning,
        niva=1,
        typ="tolka_modell_text",
        input_typ="radio",
        svarstyp="string",
        alternativ=alternativ,
    )


def gen_staket_optimering_text() -> Uppgift:
    mot_vagg = random.choice([True, False])
    x_opt = random.randint(6, 25)
    L = 4 * x_opt

    if mot_vagg:
        y_opt = 2 * x_opt
        max_area = x_opt * y_opt
        fraga = (
            f"Bosse ska bygga en rektangulär hundgård intill en lång husvägg. "
            f"Husväggen utgör den ena långsidan, så staket behövs bara längs de övriga **tre sidorna**.\n\n"
            f"Han har totalt **{L} meter** staket. "
            f"Hur stor blir den **maximala arean** som hundgården kan få?"
        )
        losning = (
            f"Låt de två kortsidorna vinkelräta mot väggen vara $x$ meter vardera. "
            f"Då blir långsidan parallell med väggen $y = {L} - 2x$ meter.\n\n"
            f"Areafunktionen blir:\n"
            f"$$A(x) = x({L} - 2x) = {L}x - 2x^2$$\n\n"
            f"Funktionens nollställen är $x_1 = 0$ och $x_2 = {L // 2}$.\n"
            f"Maximal area fås på symmetrilinjen mitt emellan nollställena:\n"
            f"$$x = \\frac{{0 + {L // 2}}}{{2}} = {x_opt}\\text{{ m}}$$\n\n"
            f"Då blir den andra sidan $y = {L} - 2 \\cdot {x_opt} = {y_opt}$ m, och den maximala arean:\n"
            f"$$A_{{\\max}} = {x_opt} \\cdot {y_opt} = {max_area}\\text{{ m}}^2$$"
        )
    else:
        y_opt = x_opt
        max_area = x_opt * y_opt
        fraga = (
            f"En bonde ska hägna in en fristående rektangulär hage på en äng med hjälp av "
            f"**{L} meter** staket (staket runt alla fyra sidor).\n\n"
            f"Hur stor blir den **maximala arean** som hagen kan få?"
        )
        losning = (
            f"Om en sida är $x$ meter och den andra är $y$ meter gäller $2x + 2y = {L}$, "
            f"vilket ger $y = {L // 2} - x$.\n\n"
            f"Areafunktionen blir:\n"
            f"$$A(x) = x({L // 2} - x) = {L // 2}x - x^2$$\n\n"
            f"Nollställena är $x_1 = 0$ och $x_2 = {L // 2}$. Symmetrilinjen ger maxpunkten:\n"
            f"$$x = \\frac{{0 + {L // 2}}}{{2}} = {x_opt}\\text{{ m}}$$\n\n"
            f"Då blir även $y = {L // 2} - {x_opt} = {y_opt}$ m (en kvadrat), och den maximala arean:\n"
            f"$$A_{{\\max}} = {x_opt} \\cdot {y_opt} = {max_area}\\text{{ m}}^2$$"
        )

    return Uppgift(
        fraga=fraga,
        svar=max_area,
        losning=losning,
        niva=1,
        typ="staket_optimering_text",
        input_typ="text",
        svarstyp="int",
        suffix="m²",
    )


# =============================================================================
# NIVÅ 2 – Flerstegsproblem, optimering & modellering (C–A-nivå)
# =============================================================================

def gen_prisoptimering_vinst() -> Uppgift:
    teman = [
        ("Philip", "isglassar", "isglass"),
        ("Nora", "muffins", "muffin"),
        ("Elias", "smoothies", "smoothie"),
        ("Klara", "churros", "portion churros"),
    ]
    namn, plur, sing = random.choice(teman)

    c = random.choice([6, 8, 10, 12, 15])
    p0 = c + random.choice([4, 6, 8, 10])
    m = random.choice([2, 4, 5, 10])
    x_opt = random.choice([3, 4, 5, 6, 8, 10])

    N = m * (2 * x_opt + (p0 - c))
    p_opt = p0 + x_opt
    antal_opt = N - m * x_opt
    max_vinst = (p_opt - c) * antal_opt

    fraga_om_pris = random.choice([True, False])

    if fraga_om_pris:
        fraga = (
            f"{namn} säljer {plur} på stranden. Inköpskostnaden är **{c} kr** per {sing}.\n\n"
            f"Vid försäljningspriset **{p0} kr/st** säljer {namn} **{N} {plur}** på en dag. "
            f"För varje krona som priset höjs minskar försäljningen med **{m} {plur}** per dag.\n\n"
            f"Vilket **försäljningspris per {sing}** ger den största möjliga vinsten?"
        )
        svar = p_opt
        slutrad = f"Det optimala försäljningspriset blir alltså ${p0} + {x_opt} = {p_opt}$ kr/st."
    else:
        fraga = (
            f"{namn} säljer {plur} på stranden. Inköpskostnaden är **{c} kr** per {sing}.\n\n"
            f"Vid försäljningspriset **{p0} kr/st** säljer {namn} **{N} {plur}** på en dag. "
            f"För varje krona som priset höjs minskar försäljningen med **{m} {plur}** per dag.\n\n"
            f"Hur stor blir den **maximala dagsvinsten**?"
        )
        svar = max_vinst
        slutrad = (
            f"Vid prishöjningen $x = {x_opt}$ kr blir priset ${p_opt}$ kr/st, vinsten per {sing} blir ${p_opt - c}$ kr "
            f"och antalet sålda blir ${N} - {m} \\cdot {x_opt} = {antal_opt}$ st.\n\n"
            f"Maximal dagsvinst: $V({x_opt}) = {p_opt - c} \\cdot {antal_opt} = {max_vinst}$ kr."
        )

    vinst_per_st_start = p0 - c
    noll1 = -vinst_per_st_start
    noll2 = N // m

    losning = (
        f"Låt $x$ vara prishöjningen i kronor.\n\n"
        f"* Nytt pris: ${p0} + x$ kr/st\n"
        f"* Vinst per {sing}: $({p0} + x) - {c} = {vinst_per_st_start} + x$ kr\n"
        f"* Antal sålda {plur}: ${N} - {m}x$ st\n\n"
        f"Den totala vinsten som funktion av $x$ blir:\n"
        f"$$V(x) = ({vinst_per_st_start} + x)({N} - {m}x)$$\n\n"
        f"Funktionen har nollställena $x_1 = {noll1}$ och $x_2 = \\frac{{{N}}}{{{m}}} = {noll2}$.\n"
        f"Största vinst fås på symmetrilinjen:\n"
        f"$$x = \\frac{{{noll1} + {noll2}}}{{2}} = {x_opt}$$\n\n"
        f"{slutrad}"
    )

    return Uppgift(
        fraga=fraga,
        svar=svar,
        losning=losning,
        niva=2,
        typ="prisoptimering_vinst",
        input_typ="text",
        svarstyp="int",
        suffix="kr",
    )


def gen_menyer_ny_kombination() -> Uppgift:
    variant = random.choice(["biomeny", "armband"])

    if variant == "biomeny":
        p_lask = random.choice([40, 50, 60, 70, 80])
        p_pop = random.choice([20, 30, 40, 50])

        konfig = random.choice([
            ((0.5, 1.5), (1.0, 2.0), (2, 0.5, 2, 1.5), 2),
            ((0.4, 1.5), (0.8, 2.0), (2, 0.6, 2, 1.5), 2),
            ((0.5, 1.0), (1.0, 3.0), (2, 0.4, 2, 1.5), 2),
        ])
        (l1, pop1), (l2, pop2), (n_l3, l3_st, n_p3, p3_st), mult = konfig

        P1 = int(round(l1 * p_lask + pop1 * p_pop))
        P2 = int(round(l2 * p_lask + pop2 * p_pop))
        l3_tot = round(n_l3 * l3_st, 2)
        p3_tot = round(n_p3 * p3_st, 2)
        P3 = int(round(l3_tot * p_lask + p3_tot * p_pop))

        fraga = (
            f"På en biograf sätts menypriserna efter ett fast literpris för läsk och ett fast literpris för popcorn.\n\n"
            f"| Meny | Innehåll | Pris |\n"
            f"| :--- | :--- | :--- |\n"
            f"| **Liten meny** | {sv_tal(l1, 1)} l läsk + {sv_tal(pop1, 1)} l popcorn | {P1} kr |\n"
            f"| **Stor meny** | {sv_tal(l2, 1)} l läsk + {sv_tal(pop2, 1)} l popcorn | {P2} kr |\n"
            f"| **Dejtmeny** | {n_l3} st {sv_tal(l3_st, 1)} l läsk + {n_p3} st {sv_tal(p3_st, 1)} l popcorn | **?** |\n\n"
            f"Beräkna priset för en **Dejtmeny**."
        )

        y_diff = round(mult * pop1 - pop2, 2)
        p_diff = mult * P1 - P2
        if y_diff < 0:
            y_diff, p_diff = -y_diff, -p_diff

        losning = (
            f"Låt $x$ vara literpriset för läsk och $y$ vara literpriset för popcorn.\n\n"
            f"De två kända menyerna ger ekvationssystemet:\n"
            f"$$\\begin{{cases}} {sv_latex(l1, 1)}x + {sv_latex(pop1, 1)}y = {P1} \\\\ "
            f"{sv_latex(l2, 1)}x + {sv_latex(pop2, 1)}y = {P2} \\end{{cases}}$$\n\n"
            f"Multiplicera första ekvationen med ${mult}$: "
            f"${sv_latex(mult * l1, 1)}x + {sv_latex(mult * pop1, 1)}y = {mult * P1}$.\n"
            f"Subtrahera ekvationerna från varandra för att eliminera $x$:\n"
            f"$${sv_latex(y_diff, 1)}y = {p_diff} \\implies y = {p_pop}\\text{{ kr/l}}$$\n\n"
            f"Sätt in $y = {p_pop}$ i den första ekvationen:\n"
            f"$${sv_latex(l1, 1)}x + {sv_latex(pop1, 1)} \\cdot {p_pop} = {P1} \\implies x = {p_lask}\\text{{ kr/l}}$$\n\n"
            f"Dejtmenyn innehåller totalt ${n_l3} \\cdot {sv_latex(l3_st, 1)} = {sv_latex(l3_tot, 1)}$ l läsk "
            f"och ${n_p3} \\cdot {sv_latex(p3_st, 1)} = {sv_latex(p3_tot, 1)}$ l popcorn.\n\n"
            f"Priset för Dejtmenyn blir:\n"
            f"$${sv_latex(l3_tot, 1)} \\cdot {p_lask} + {sv_latex(p3_tot, 1)} \\cdot {p_pop} = {P3}\\text{{ kr}}$$"
        )

        return Uppgift(
            fraga=fraga,
            svar=P3,
            losning=losning,
            niva=2,
            typ="menyer_ny_kombination",
            input_typ="text",
            svarstyp="int",
            suffix="kr",
        )

    else:
        meterpris = random.choice([200, 300, 400, 500, 600])
        cm_pris = meterpris // 100
        las_pris = random.choice([35, 45, 55, 65, 75, 85])

        L1 = random.choice([16, 18, 20])
        L2 = L1 + random.choice([4, 6, 8])
        L3 = random.choice([42, 45, 48, 50, 55])

        P1 = L1 * cm_pris + las_pris
        P2 = L2 * cm_pris + las_pris
        P3 = L3 * cm_pris + las_pris

        fraga = (
            f"Sanna tillverkar smycken av silverkedja och lås. Priset för ett smycke beror på "
            f"kedjans längd (fast pris per meter) plus kostnaden för ett lås.\n\n"
            f"* Ett armband med **{L1} cm** kedja och ett lås kostar **{P1} kr**.\n"
            f"* Ett längre armband med **{L2} cm** kedja och ett lås kostar **{P2} kr**.\n\n"
            f"Vad kostar ett halsband med **{L3} cm** kedja och ett lås?"
        )

        diff_L_m = (L2 - L1) / 100
        diff_P = P2 - P1

        losning = (
            f"Låt $x$ vara priset per meter silverkedja och $y$ vara priset för ett lås.\n"
            f"Vi omvandlar längderna till meter: ${L1}\\text{{ cm}} = {sv_latex(L1 / 100, 2)}\\text{{ m}}$ och "
            f"${L2}\\text{{ cm}} = {sv_latex(L2 / 100, 2)}\\text{{ m}}$.\n\n"
            f"$$\\begin{{cases}} {sv_latex(L1 / 100, 2)}x + y = {P1} \\\\ {sv_latex(L2 / 100, 2)}x + y = {P2} \\end{{cases}}$$\n\n"
            f"Subtrahera första ekvationen från den andra:\n"
            f"$${sv_latex(diff_L_m, 2)}x = {diff_P} \\implies x = {meterpris}\\text{{ kr/m}}$$\n\n"
            f"Sätt in i första ekvationen för att hitta låspriset:\n"
            f"$${sv_latex(L1 / 100, 2)} \\cdot {meterpris} + y = {P1} \\implies {L1 * cm_pris} + y = {P1} \\implies y = {las_pris}\\text{{ kr}}$$\n\n"
            f"För halsbandet på ${L3}$ cm ($={sv_latex(L3 / 100, 2)}$ m) blir kostnaden:\n"
            f"$${sv_latex(L3 / 100, 2)} \\cdot {meterpris} + {las_pris} = {L3 * cm_pris} + {las_pris} = {P3}\\text{{ kr}}$$"
        )

        return Uppgift(
            fraga=fraga,
            svar=P3,
            losning=losning,
            niva=2,
            typ="menyer_ny_kombination",
            input_typ="text",
            svarstyp="int",
            suffix="kr",
        )


def gen_upphinnande_delstracka() -> Uppgift:
    par_namn = [("Edith", "Adrian"), ("Maja", "Oskar"), ("Linn", "Viktor"), ("Sara", "Noah")]
    namn_a, namn_b = random.choice(par_namn)

    t_mote = random.choice([1.0, 1.5, 2.0, 2.5, 3.0])
    v1 = random.choice([60, 70, 80, 90])
    v2 = v1 + random.choice([10, 16, 20, 24, 30])
    while (
        abs((v2 - v1) * t_mote - round((v2 - v1) * t_mote)) > 1e-9
        or abs(v2 * t_mote - round(v2 * t_mote)) > 1e-9
    ):
        v2 = v1 + random.choice([10, 20, 30])

    s0 = int(round((v2 - v1) * t_mote))
    d_mote = int(round(v2 * t_mote))
    k = random.choice([3, 4, 5])
    k_text = {3: "en tredjedel", 4: "en fjärdedel", 5: "en femtedel"}[k]
    total_stracka = k * d_mote

    fraga = (
        f"{namn_a} och {namn_b} ska båda köra bil samma sträcka från stad A till stad B.\n\n"
        f"{namn_a} startar tidigare och har hunnit **{s0} km** från stad A när {namn_b} startar från stad A. "
        f"{namn_a} håller medelhastigheten **{v1} km/h** och {namn_b} håller medelhastigheten **{v2} km/h**.\n\n"
        f"Precis när {namn_b} kör om {namn_a} har de färdats **{k_text}** av hela sträckan mellan stad A och stad B.\n\n"
        f"Hur lång är hela sträckan mellan stad A och stad B?"
    )

    losning = (
        f"Låt $t$ vara tiden i timmar från det att {namn_b} startar från stad A.\n\n"
        f"* {namn_a}s sträcka från stad A: $s_A(t) = {s0} + {v1}t$\n"
        f"* {namn_b}s sträcka från stad A: $s_B(t) = {v2}t$\n\n"
        f"När {namn_b} kör om {namn_a} har de kommit lika långt:\n"
        f"$${v2}t = {s0} + {v1}t$$\n"
        f"$${v2 - v1}t = {s0}$$\n"
        f"$$t = \\frac{{{s0}}}{{{v2 - v1}}} = {sv_latex(t_mote, 1)}\\text{{ h}}$$\n\n"
        f"Avståndet från stad A vid omkörningen är:\n"
        f"$$s = {v2} \\cdot {sv_latex(t_mote, 1)} = {d_mote}\\text{{ km}}$$\n\n"
        f"Eftersom detta är {k_text} ($\\frac{{1}}{{{k}}}$) av hela sträckan blir hela sträckan:\n"
        f"$${k} \\cdot {d_mote} = {total_stracka}\\text{{ km}}$$"
    )

    return Uppgift(
        fraga=fraga,
        svar=total_stracka,
        losning=losning,
        niva=2,
        typ="upphinnande_delstracka",
        input_typ="text",
        svarstyp="int",
        suffix="km",
    )


def gen_exponentiell_prognos_ar() -> Uppgift:
    teman = [
        ("Antalet vilda tigrar i ett naturreservat", "tigrar", (800, 2200), 10),
        ("Antalet laddstolpar för elbilar i en region", "laddstolpar", (1200, 3500), 50),
        ("Värdet (i tusentals kronor) på en unik auktionsklänning", "tkr", (500, 2000), 10),
    ]
    beskr, enhet, (y_min, y_max), avrund_steg = random.choice(teman)

    hittad = False
    for _ in range(200):
        ar1 = random.choice([2012, 2014, 2015, 2016, 2018])
        dt = random.choice([4, 5, 6, 8])
        ar2 = ar1 + dt

        y1 = random.randrange(y_min, y_max + 1, avrund_steg * 5)
        a_bas = random.choice([1.05, 1.06, 1.07, 1.08, 1.10, 1.12])
        y2 = int(round((y1 * (a_bas ** dt)) / avrund_steg) * avrund_steg)
        if y2 <= y1:
            continue

        a_exakt = (y2 / y1) ** (1 / dt)
        a_3dec = round(a_exakt, 3)
        if a_3dec <= 1.01:
            continue

        extra_ar = random.choice([5, 6, 7, 8, 10, 12])
        t_mal_ungefar = dt + extra_ar + 0.30
        M_raw = y1 * (a_exakt ** t_mal_ungefar)
        M = int(round(M_raw / (avrund_steg * 10)) * (avrund_steg * 10))
        if M <= y2:
            continue

        t_exakt = math.log(M / y1) / math.log(a_exakt)
        t_3dec = math.log(M / y1) / math.log(a_3dec)

        frac_exakt = t_exakt - math.floor(t_exakt)
        frac_3dec = t_3dec - math.floor(t_3dec)
        ar_exakt = ar1 + int(math.floor(t_exakt))
        ar_3dec = ar1 + int(math.floor(t_3dec))

        # Säkerställ att både exakt a och 3-decimalers a landar säkert inom samma år
        if ar_exakt == ar_3dec and 0.12 < frac_exakt < 0.45 and 0.12 < frac_3dec < 0.45:
            hittad = True
            break

    if not hittad:
        ar1, dt, ar2 = 2014, 5, 2019
        y1, y2, M = 1000, 1470, 2600
        a_exakt = (y2 / y1) ** (1 / dt)
        t_exakt = math.log(M / y1) / math.log(a_exakt)
        ar_exakt = ar1 + int(math.floor(t_exakt))

    svar = ar_exakt

    fraga = (
        f"{beskr} ökade från **{y1} {enhet}** år **{ar1}** till **{y2} {enhet}** år **{ar2}**.\n\n"
        f"Anta att den årliga procentuella ökningen fortsätter att vara densamma.\n\n"
        f"**Under vilket år** når antalet/värdet **{M} {enhet}**?"
    )

    losning = (
        f"Låt $t$ vara antalet år efter {ar1} och $a$ vara den årliga förändringsfaktorn. "
        f"Modellen är $y(t) = {y1} \\cdot a^t$.\n\n"
        f"**Steg 1 – Bestäm förändringsfaktorn $a$:**\n"
        f"Från år {ar1} till år {ar2} går det ${dt}$ år:\n"
        f"$${y1} \\cdot a^{{{dt}}} = {y2}$$\n"
        f"$$a^{{{dt}}} = \\frac{{{y2}}}{{{y1}}} \\approx {sv_latex(y2 / y1, 4)}$$\n"
        f"$$a = \\left(\\frac{{{y2}}}{{{y1}}}\\right)^{{\\frac{{1}}{{{dt}}}}} \\approx {sv_latex(a_exakt, 4)}$$\n\n"
        f"**Steg 2 – Bestäm när värdet når {M}:**\n"
        f"$${y1} \\cdot {sv_latex(a_exakt, 4)}^t = {M}$$\n"
        f"$${sv_latex(a_exakt, 4)}^t = \\frac{{{M}}}{{{y1}}} \\approx {sv_latex(M / y1, 4)}$$\n"
        f"$$t = \\frac{{\\lg({sv_latex(M / y1, 4)})}}{{\\lg({sv_latex(a_exakt, 4)})}} \\approx {sv_latex(t_exakt, 2)}\\text{{ år}}$$\n\n"
        f"Eftersom ${ar1} + {sv_latex(t_exakt, 2)} \\approx {sv_latex(ar1 + t_exakt, 1)}$ nås målet under år **{svar}**."
    )

    return Uppgift(
        fraga=fraga,
        svar=svar,
        losning=losning,
        niva=2,
        typ="exponentiell_prognos_ar",
        input_typ="text",
        svarstyp="int",
        tolerans=1,
        info_box_text="Använd minst tre decimaler på förändringsfaktorn under beräkningen.",
    )


def gen_baklanges_statistik() -> Uppgift:
    teman = [
        ("fyra anställdas timlöner", "timlönen", "kr/h", 130, 175, 1),
        ("fyra elevers poäng på ett prov", "poängen", "poäng", 18, 45, 1),
        ("fyra studenters månadshyror", "månadshyran", "kr", 4400, 6200, 100),
    ]
    beskr, mal_subst, suffix, bas_min, bas_max, steg = random.choice(teman)

    x1 = random.randrange(bas_min, bas_max + 1, steg)
    m = x1 + random.randint(6, 20) * steg
    kandidater_x4 = [
        m + k * steg for k in range(6, 32)
        if (x1 + 2 * m + (m + k * steg)) % (4 * steg) == 0
    ]
    x4 = random.choice(kandidater_x4)

    medel = (x1 + 2 * m + x4) // 4
    varbredd = x4 - x1

    fraga_hogsta = random.choice([True, False])
    extrem_ord = "högsta" if fraga_hogsta else "lägsta"
    svar = x4 if fraga_hogsta else x1

    fraga = (
        f"För {beskr} gäller följande statistiska mått:\n\n"
        f"* **Medelvärde:** {medel} {suffix}\n"
        f"* **Median:** {m} {suffix}\n"
        f"* **Variationsbredd:** {varbredd} {suffix}\n\n"
        f"Bestäm den **{extrem_ord}** {mal_subst}."
    )

    summa_alla = 4 * medel
    summa_yttre = summa_alla - 2 * m

    losning = (
        f"Kalla de fyra värdena i storleksordning för $x_1 \\le x_2 \\le x_3 \\le x_4$.\n\n"
        f"1. **Summan av alla fyra värden** ges av medelvärdet:\n"
        f"$$x_1 + x_2 + x_3 + x_4 = 4 \\cdot {medel} = {summa_alla}$$\n\n"
        f"2. **Medianen** för fyra värden är medelvärdet av de två mittersta:\n"
        f"$$\\frac{{x_2 + x_3}}{{2}} = {m} \\implies x_2 + x_3 = {2 * m}$$\n\n"
        f"3. Då måste summan av det lägsta och det högsta värdet vara:\n"
        f"$$x_1 + x_4 = {summa_alla} - {2 * m} = {summa_yttre}$$\n\n"
        f"4. **Variationsbredden** ger skillnaden mellan största och minsta värdet:\n"
        f"$$x_4 - x_1 = {varbredd}$$\n\n"
        f"Ekvationssystemet $\\begin{{cases}} x_1 + x_4 = {summa_yttre} \\\\ x_4 - x_1 = {varbredd} \\end{{cases}}$ "
        f"löses med additionsmetoden:\n"
        f"$$2x_4 = {summa_yttre + varbredd} \\implies x_4 = {x4}$$\n"
        f"$$x_1 = {x4} - {varbredd} = {x1}$$\n\n"
        f"Det {extrem_ord} värdet är alltså **{svar} {suffix}**."
    )

    return Uppgift(
        fraga=fraga,
        svar=svar,
        losning=losning,
        niva=2,
        typ="baklanges_statistik",
        input_typ="text",
        svarstyp="int",
        suffix=suffix,
    )


def gen_parabel_kast_eller_valv() -> Uppgift:
    variant = random.choice(["kast", "valv"])

    if variant == "kast":
        d = random.choice([4, 5, 6, 8, 10])
        a = random.choice([0.05, 0.1, 0.2]) if d <= 6 else random.choice([0.02, 0.05])
        h_diff = round(a * (d ** 2), 2)
        h0 = random.choice([1.2, 1.5, 1.6, 1.8, 2.0])
        h_max = round(h0 + h_diff, 2)

        x_nedslag = d + math.sqrt(h_max / a)
        kandidater_x1 = [
            x for x in range(d + 1, int(math.floor(x_nedslag)) + 1)
            if x != 2 * d and (-a * (x - d) ** 2 + h_max) > 0.35
        ]
        x1 = random.choice(kandidater_x1) if kandidater_x1 else d + 1
        svar = round(-a * ((x1 - d) ** 2) + h_max, 2)

        xs = [i * x_nedslag / 80 for i in range(81)]
        ys = [-a * ((x - d) ** 2) + h_max for x in xs]
        annoteringar = [
            dict(x=0, y=h0, text=f"Start: {sv_tal(h0, 2)} m", showarrow=True, arrowhead=2, ax=40, ay=20),
            dict(x=d, y=h_max, text=f"Maxhöjd {sv_tal(h_max, 2)} m<br>(x = {d} m)", showarrow=True, arrowhead=2, ax=0, ay=-35),
        ]
        fig = _skapa_parabel_figur(xs, ys, "Skiss av kastbanan (ej skalenlig)", annoteringar)

        fraga = (
            f"Arne kastar en pil vars bana följer en andragradsfunktion $y(x)$, där $y$ är pilens höjd "
            f"över marken (i meter) och $x$ är avståndet i sidled (i meter).\n\n"
            f"Pilen lämnar handen vid $x = 0$ på höjden **{sv_tal(h0, 2)} m** och når sin högsta höjd "
            f"**{sv_tal(h_max, 2)} m** efter **{d} m** i sidled.\n\n"
            f"På vilken höjd befinner sig pilen efter **{x1} m** i sidled? Svara i meter med två decimaler."
        )

        losning = (
            f"Vi använder toppunktsformen för en andragradsfunktion med maxpunkt i $({d};\\ {sv_latex(h_max, 2)})$:\n"
            f"$$y(x) = -a(x - {d})^2 + {sv_latex(h_max, 2)}$$\n\n"
            f"Använd startpunkten $(0;\\ {sv_latex(h0, 2)})$ för att bestämma konstanten $a$:\n"
            f"$${sv_latex(h0, 2)} = -a(0 - {d})^2 + {sv_latex(h_max, 2)}$$\n"
            f"$${d**2}a = {sv_latex(h_max, 2)} - {sv_latex(h0, 2)} = {sv_latex(h_diff, 2)}$$\n"
            f"$$a = \\frac{{{sv_latex(h_diff, 2)}}}{{{d**2}}} = {sv_latex(a, 3)}$$\n\n"
            f"Nu beräknar vi höjden vid $x = {x1}$:\n"
            f"$$y({x1}) = -{sv_latex(a, 3)}({x1} - {d})^2 + {sv_latex(h_max, 2)} = {sv_latex(svar, 2)}\\text{{ m}}$$"
        )

    else:
        B = random.choice([8, 10, 12, 16, 20])
        H = random.choice([4, 5, 6, 8, 9])
        halva_B = B // 2
        a = H / (halva_B ** 2)

        x1 = random.choice(list(range(1, halva_B)))
        svar = round(-a * x1 * (x1 - B), 2)

        xs = [i * B / 80 for i in range(81)]
        ys = [-a * x * (x - B) for x in xs]
        annoteringar = [
            dict(x=halva_B, y=H, text=f"Maxhöjd: {H} m", showarrow=True, arrowhead=2, ax=0, ay=-30),
            dict(x=halva_B, y=0, text=f"Bredd: {B} m", showarrow=False, yshift=-14),
        ]
        fig = _skapa_parabel_figur(xs, ys, "Skiss av tunnelvalvet (ej skalenlig)", annoteringar)

        fraga = (
            f"En tunnelöppning har formen av en parabel. Vid marknivå är tunneln **{B} m** bred, "
            f"och i mitten är dess maximala höjd **{H} m**.\n\n"
            f"Hur högt är det till taket på avståndet **{x1} m** från den vänstra tunnelkanten? "
            f"Svara i meter med två decimaler."
        )

        losning = (
            f"Lägg koordinatsystemet med origo i vänster kant. Då har parabeln nollställena $x_1 = 0$ och $x_2 = {B}$, "
            f"samt maxpunkten $({halva_B};\\ {H})$.\n\n"
            f"På faktorform får vi:\n"
            f"$$y(x) = -a \\cdot x(x - {B})$$\n\n"
            f"Sätt in maxpunkten $({halva_B};\\ {H})$:\n"
            f"$${H} = -a \\cdot {halva_B} \\cdot ({halva_B} - {B}) = {halva_B**2}a$$\n"
            f"$$a = \\frac{{{H}}}{{{halva_B**2}}} \\approx {sv_latex(a, 4)}$$\n\n"
            f"Beräkna höjden vid $x = {x1}$:\n"
            f"$$y({x1}) = -\\frac{{{H}}}{{{halva_B**2}}} \\cdot {x1} \\cdot ({x1} - {B}) = {sv_latex(svar, 2)}\\text{{ m}}$$"
        )

    return Uppgift(
        fraga=fraga,
        svar=svar,
        losning=losning,
        niva=2,
        typ="parabel_kast_eller_valv",
        input_typ="text",
        svarstyp="float",
        tolerans=0.05,
        suffix="m",
        figur=fig,
    )


def gen_tidsomvandling_procent() -> Uppgift:
    okar = random.choice([True, False])
    period_typ = random.choice(["manad", "kvartal"])
    n = 12 if period_typ == "manad" else 4
    period_ord = "månad" if period_typ == "manad" else "kvartal"
    period_plural = "månader" if period_typ == "manad" else "kvartal"

    if period_typ == "manad":
        p = random.choice([1.5, 2, 2.5, 3, 4, 5])
    else:
        p = random.choice([3, 4, 5, 6, 8, 10])

    if okar:
        ff_period = 1 + p / 100
        ff_ar = ff_period ** n
        procent_ar = round((ff_ar - 1) * 100, 1)
        riktning = "ökar"
        foremal, subst = random.choice([
            ("Antalet följare på ett konto", "antalet"),
            ("Värdet på en aktiefond", "värdet"),
            ("Antalet prenumeranter på en kanal", "antalet"),
        ])
        slut_uttryck = f"({sv_latex(ff_ar, 4)} - 1) \\cdot 100 \\approx {sv_latex(procent_ar, 1)}\\ \\%"
    else:
        ff_period = 1 - p / 100
        ff_ar = ff_period ** n
        procent_ar = round((1 - ff_ar) * 100, 1)
        riktning = "minskar"
        foremal, subst = random.choice([
            ("Värdet på en speldator", "värdet"),
            ("Värdet på en elscooter", "värdet"),
            ("Värdet på en mobiltelefon", "värdet"),
        ])
        slut_uttryck = f"(1 - {sv_latex(ff_ar, 4)}) \\cdot 100 \\approx {sv_latex(procent_ar, 1)}\\ \\%"

    fraga = (
        f"{foremal} {riktning} med **{sv_tal(p, 1)} %** per **{period_ord}**.\n\n"
        f"Med hur många procent {riktning} {subst} på ett **helt år**? Svara med en decimal."
    )

    losning = (
        f"Ett år består av ${n}$ {period_plural}.\n\n"
        f"Förändringsfaktorn per {period_ord} är ${sv_latex(ff_period, 4)}$.\n"
        f"Den årliga förändringsfaktorn blir:\n"
        f"$$a_{{\\text{{år}}}} = {sv_latex(ff_period, 4)}^{{{n}}} \\approx {sv_latex(ff_ar, 4)}$$\n\n"
        f"Det motsvarar en årlig procentuell förändring på:\n"
        f"$${slut_uttryck}$$"
    )

    return Uppgift(
        fraga=fraga,
        svar=procent_ar,
        losning=losning,
        niva=2,
        typ="tidsomvandling_procent",
        input_typ="text",
        svarstyp="float",
        tolerans=0.2,
        suffix="%",
    )


def gen_offert_omkrets_area() -> Uppgift:
    teman = [
        ("ett rektangulärt trädäck med staket runt om", "staket", "trall"),
        ("en rektangulär gräsmatta med kantsten runt om", "kantsten", "gräsmatta"),
        ("en rektangulär skylt med ram och bakgrundsskiva", "ram", "skiva"),
    ]
    objekt, omkrets_mat, area_mat = random.choice(teman)

    x = random.randint(3, 8)
    y = random.randint(x + 2, x + 7)
    O = 2 * x + 2 * y
    A = x * y

    c1, d1 = random.choice([(150, 400), (200, 350), (250, 500), (180, 300)])
    c2, d2 = random.choice([(200, 300), (250, 250), (300, 400), (120, 450)])
    while c1 * d2 == c2 * d1:
        c2 += 50

    P1 = c1 * O + d1 * A
    P2 = c2 * O + d2 * A

    fraga = (
        f"En kund ska beställa **{objekt}** och begär in två offerter. "
        f"Priset i varje offert beror på omkretsen ({omkrets_mat}) och arean ({area_mat}):\n\n"
        f"* **Företag 1:** {c1} kr/m för {omkrets_mat} + {d1} kr/m² för {area_mat} $\\rightarrow$ totalt **{P1} kr**.\n"
        f"* **Företag 2:** {c2} kr/m för {omkrets_mat} + {d2} kr/m² för {area_mat} $\\rightarrow$ totalt **{P2} kr**.\n\n"
        f"Bestäm rektangelns kortsida och långsida (i meter)."
    )

    halva_O = O // 2
    p_halv = halva_O / 2
    diskr = p_halv**2 - A
    rot = math.sqrt(diskr)

    losning = (
        f"Låt $O$ vara omkretsen (i m) och $A$ vara arean (i m²). De två offerterna ger ekvationssystemet:\n"
        f"$$\\begin{{cases}} {c1}O + {d1}A = {P1} \\\\ {c2}O + {d2}A = {P2} \\end{{cases}}$$\n\n"
        f"Löser vi ekvationssystemet får vi:\n"
        f"$$O = {O}\\text{{ m}} \\quad \\text{{och}} \\quad A = {A}\\text{{ m}}^2$$\n\n"
        f"Låt rektangelns sidor vara $x$ och $y$. Då gäller:\n"
        f"$$2x + 2y = {O} \\implies x + y = {halva_O} \\implies y = {halva_O} - x$$\n"
        f"Sätt in i arean $x \\cdot y = {A}$:\n"
        f"$$x({halva_O} - x) = {A} \\implies x^2 - {halva_O}x + {A} = 0$$\n\n"
        f"Löses med pq-formeln:\n"
        f"$$x = {sv_latex(p_halv, 1)} \\pm \\sqrt{{({sv_latex(p_halv, 1)})^2 - {A}}} = {sv_latex(p_halv, 1)} \\pm {sv_latex(rot, 1)}$$\n\n"
        f"Sidorna är alltså **{x} m** (kortsida) och **{y} m** (långsida)."
    )

    return Uppgift(
        fraga=fraga,
        svar=(x, y),
        losning=losning,
        niva=2,
        typ="offert_omkrets_area",
        input_typ="flera_text",
        svarstyp="punkt",
        labels=["Kortsida (m)", "Långsida (m)"],
        info_box_text="Ange kortsidan först och långsidan sedan.",
    )


# =============================================================================
# DISPATCHER & MODULGRÄNSSNITT
# =============================================================================

GENERATORER_NIVA_1 = {
    "break_even_vinst": gen_break_even_vinst,
    "ekv_system_rabatt": gen_ekv_system_rabatt,
    "linjar_okning_traning": gen_linjar_okning_traning,
    "summa_produkt_tal": gen_summa_produkt_tal,
    "potensformel_kontext": gen_potensformel_kontext,
    "tolka_modell_text": gen_tolka_modell_text,
    "staket_optimering_text": gen_staket_optimering_text,
}

GENERATORER_NIVA_2 = {
    "prisoptimering_vinst": gen_prisoptimering_vinst,
    "menyer_ny_kombination": gen_menyer_ny_kombination,
    "upphinnande_delstracka": gen_upphinnande_delstracka,
    "exponentiell_prognos_ar": gen_exponentiell_prognos_ar,
    "baklanges_statistik": gen_baklanges_statistik,
    "parabel_kast_eller_valv": gen_parabel_kast_eller_valv,
    "tidsomvandling_procent": gen_tidsomvandling_procent,
    "offert_omkrets_area": gen_offert_omkrets_area,
}


def generera_uppgift(niva: int = 1, typ: Optional[str] = None) -> Uppgift:
    """Genererar en slumpmässig eller specifik problemlösningsuppgift för vald nivå."""
    pool = GENERATORER_NIVA_1 if niva == 1 else GENERATORER_NIVA_2
    if typ and typ in pool:
        return pool[typ]()
    vald_typ = random.choice(list(pool.keys()))
    return pool[vald_typ]()


class Problemlosning_2:
    """Klassgränssnitt om din app anropar generatorer via klassmetod."""

    @staticmethod
    def generera(niva: int = 1, typ: Optional[str] = None) -> Uppgift:
        return generera_uppgift(niva=niva, typ=typ)

def skapa_problemlosning_uppgift(niva: int = 1, typ: Optional[str] = None) -> Uppgift:
    """Genererar en slumpmässig eller specifik problemlösningsuppgift för vald nivå."""
    pool = GENERATORER_NIVA_1 if niva == 1 else GENERATORER_NIVA_2
    if typ and typ in pool:
        return pool[typ]()
    vald_typ = random.choice(list(pool.keys()))
    return pool[vald_typ]()
