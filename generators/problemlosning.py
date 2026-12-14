import math
import random
from typing import List, Optional
import plotly.graph_objects as go

from models import Uppgift


# =============================================================================
# HJÄLPFUNKTIONER
# =============================================================================

def _sv_tal(varde: float, decimaler: int = 2) -> str:
    """Formaterar tal med svenskt decimalkomma utan onödiga slutnollor."""
    if abs(varde - round(varde)) < 1e-9:
        return str(int(round(varde)))
    s = f"{varde:.{decimaler}f}".rstrip("0").rstrip(".")
    return s.replace(".", ",")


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
    """Brytpunkt / minsta antal sålda för strikt vinst (intäkt > kostnad)."""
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

    minsta_antal = (fast // marginal) + 1  # Strikt vinst (intäkt > kostnad)

    info_text = (
        f"{intro}. Den fasta kostnaden för {fast_beskr} är **{fast} kr**. "
        f"Tillverkningskostnaden är **{rorlig} kr** per {sing}, och försäljningspriset är **{pris} kr** per {sing}."
    )
    fraga = f"Hur många {plur} måste minst säljas för att verksamheten ska gå med vinst?"

    return Uppgift(
        fraga=fraga,
        ratt_svar=minsta_antal,
        input_typ="text",
        svarstyp="int",
        info_text=info_text,
        suffix="st",
        undertext="Svara med minsta heltal som ger vinst (intäkt > kostnad).",
    )


def gen_ekv_system_rabatt() -> Uppgift:
    """Ekvationssystem i ord med två paket och procentuell rabatt på ena varan."""
    par = [
        ("en surfplatta", "en högtalare", "surfplatta", "högtalare", "Surfplatta (kr)", "Högtalare (kr)", (1200, 3500), (400, 1200)),
        ("ett par löparskor", "en träningsjacka", "par löparskor", "träningsjacka", "Löparskor (kr)", "Träningsjacka (kr)", (600, 1600), (400, 1000)),
        ("en ryggsäck", "en termos", "ryggsäck", "termos", "Ryggsäck (kr)", "Termos (kr)", (400, 1200), (160, 500)),
        ("en stekpanna", "en kastrull", "stekpanna", "kastrull", "Stekpanna (kr)", "Kastrull (kr)", (300, 900), (200, 700)),
    ]
    obest_a, obest_b, kort_a, kort_b, lbl_a, lbl_b, intervall_a, intervall_b = random.choice(par)
    rabatt_procent = random.choice([20, 25, 40, 50])
    rabatt_faktor = (100 - rabatt_procent) / 100

    steg_b = 20 if rabatt_procent in (20, 25, 40) else 10
    pris_a = random.randrange(intervall_a[0], intervall_a[1] + 1, 50)
    pris_b = random.randrange(intervall_b[0], intervall_b[1] + 1, steg_b)
    while pris_a == pris_b:
        pris_b = random.randrange(intervall_b[0], intervall_b[1] + 1, steg_b)

    p1 = pris_a + pris_b
    p2 = int(round(2 * pris_a + rabatt_faktor * pris_b))

    info_text = (
        f"En butik säljer två olika paketerbjudanden med {obest_a} och {obest_b}:\n\n"
        f"* **Paket 1:** 1 st {kort_a} och 1 st {kort_b} till ordinarie pris kostar totalt **{p1} kr**.\n"
        f"* **Paket 2:** 2 st {kort_a} till ordinarie pris och 1 st {kort_b} med **{rabatt_procent} % rabatt** kostar totalt **{p2} kr**."
    )
    fraga = "Bestäm det ordinarie priset för respektive vara."

    return Uppgift(
        fraga=fraga,
        ratt_svar=[pris_a, pris_b],
        input_typ="flera_text",
        svarstyp="ordered_float",
        info_text=info_text,
        flera_labels=[lbl_a, lbl_b],
        tolerans=0.5,
        undertext="Ange ordinarie pris i hela kronor för båda varorna.",
    )


def gen_linjar_okning_traning() -> Uppgift:
    """Aritmetisk/linjär ökning över n veckor med multiplikativ slutrelation."""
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

    info_text = (
        f"{namn} följer ett träningsschema och ökar sin distans med **{d} m** varje vecka. "
        f"Vecka {n} {preteritum} {namn} **{k_ord} så långt** som under vecka 1."
    )
    fraga = f"Hur långt {preteritum} {namn} under vecka {n}?"

    return Uppgift(
        fraga=fraga,
        ratt_svar=distans_vecka_n,
        input_typ="text",
        svarstyp="int",
        info_text=info_text,
        suffix="m",
        undertext="Tänk på hur många ökningar som sker mellan vecka 1 och slutveckan.",
    )


def gen_summa_produkt_tal() -> Uppgift:
    """Andragradsekvation från given summa och produkt av två tal."""
    a = random.randint(3, 18)
    b = random.randint(a + 2, a + 16)
    S = a + b
    P = a * b

    fraga_storsta = random.choice([True, False])
    mal_ord = "största" if fraga_storsta else "minsta"
    svar = b if fraga_storsta else a

    info_text = f"Summan av två positiva tal är **{S}** och deras produkt är **{P}**."
    fraga = f"Bestäm det {mal_ord} av de två talen."

    return Uppgift(
        fraga=fraga,
        ratt_svar=svar,
        input_typ="text",
        svarstyp="int",
        info_text=info_text,
        undertext="Svara med ett heltal.",
    )


def gen_potensformel_kontext() -> Uppgift:
    """Baklängeslösning av verklighetsanknuten potensformel."""
    variant = random.choice(["beaufort", "bromsstracka", "pendel"])

    if variant == "beaufort":
        B_svar = random.randint(4, 12)
        v_avrund = round(0.8365 * (B_svar ** 1.5), 1)
        B_beraknad = (v_avrund / 0.8365) ** (1 / 1.5)
        svar = int(round(B_beraknad))

        return Uppgift(
            fraga=f"En stormig dag uppmäts vindhastigheten till {_sv_tal(v_avrund, 1)} m/s. Vilken vindstyrka B på Beaufortskalan motsvarar detta?",
            ratt_svar=svar,
            input_typ="text",
            svarstyp="int",
            info_text="Sambandet mellan vindhastigheten $v$ (i m/s) och vindstyrkan $B$ på Beaufortskalan beskrivs med formeln:",
            latex_text=r"v = 0{,}8365 \cdot B^{1{,}5}",
            undertext="Svara avrundat till närmaste heltal.",
        )

    elif variant == "bromsstracka":
        v_svar = random.choice([30, 40, 50, 60, 70, 80, 90, 100, 110])
        k = 0.006
        s_val = round(k * (v_svar ** 2), 1)

        return Uppgift(
            fraga=f"Efter en kraftig inbromsning uppmäts bromsspåren till {_sv_tal(s_val, 1)} meter. Vilken hastighet hade bilen när inbromsningen började?",
            ratt_svar=v_svar,
            input_typ="text",
            svarstyp="int",
            info_text="På torr asfalt kan en bils bromssträcka $s$ (i meter) vid hastigheten $v$ (i km/h) uppskattas med formeln:",
            latex_text=r"s = 0{,}006 \cdot v^2",
            suffix="km/h",
            undertext="Svara i hela km/h (skriv endast talet).",
        )

    else:
        L_svar = random.choice([0.25, 0.36, 0.49, 0.64, 0.81, 1.0, 1.44, 1.96, 2.25])
        T_val = round(2.0 * math.sqrt(L_svar), 2)

        return Uppgift(
            fraga=f"Hur lång måste pendeln vara för att svängningstiden ska bli {_sv_tal(T_val, 2)} sekunder?",
            ratt_svar=L_svar,
            input_typ="text",
            svarstyp="float",
            info_text="Svängningstiden $T$ (i sekunder) för en pendel med längden $L$ (i meter) ges ungefär av formeln:",
            latex_text=r"T = 2{,}0 \cdot L^{0{,}5}",
            suffix="m",
            tolerans=0.02,
            undertext="Svara i meter med två decimaler.",
        )


def gen_tolka_modell_text() -> Uppgift:
    """Flervalsfråga om tolkning av konstanter/variabler i linjär, exponentiell eller systemmodell."""
    variant = random.choice(["skivstang", "hantverkare", "exponentiell_tolkning", "ekvationssystem_tolkning"])

    if variant == "skivstang":
        stang = random.choice([15, 20])
        vikt = random.choice([5, 10, 15, 20])
        fraga_typ = random.choice(["k", "m"])
        latex_str = f"y = {stang} + {2 * vikt}x"
        info_text = (
            "Clive tränar med skivstång. Totalvikten $y$ (i kg) som funktion av antalet par viktskivor $x$ "
            "som sätts på stången beskrivs av formeln:"
        )

        if fraga_typ == "m":
            ratt = f"Själva skivstången väger {stang} kg utan viktskivor."
            alternativ = [
                ratt,
                f"Varje par viktskivor väger {stang} kg.",
                f"Det får plats högst {stang} viktskivor på stången.",
                f"Totalvikten ökar med {stang} kg för varje ny viktskiva.",
            ]
            fraga = f"Vad beskriver talet {stang} i detta sammanhang?"
        else:
            ratt = f"Totalvikten ökar med {2 * vikt} kg för varje par viktskivor som sätts på."
            alternativ = [
                ratt,
                f"Själva skivstången väger {2 * vikt} kg.",
                f"Clive använder totalt {2 * vikt} viktskivor.",
                f"Varje enskild viktskiva väger {2 * vikt} kg.",
            ]
            fraga = f"Vad beskriver talet {2 * vikt} i detta sammanhang?"

    elif variant == "hantverkare":
        framkorning = random.choice([350, 450, 500, 650])
        timpris = random.choice([420, 480, 550, 620])
        latex_str = f"K(t) = {framkorning} + {timpris}t"
        info_text = (
            "En elektriker tar betalt enligt funktionen nedan, där $K$ är totalkostnaden i kronor "
            "och $t$ är antalet arbetade timmar:"
        )
        ratt = f"Timkostnaden är {timpris} kr och framkörningsavgiften är {framkorning} kr."
        alternativ = [
            ratt,
            f"Timkostnaden är {framkorning} kr och framkörningsavgiften är {timpris} kr.",
            f"Arbetet tar alltid {timpris} minuter och kostar {framkorning} kr.",
            f"Priset ökar med {framkorning} kr för varje timme utöver den första.",
        ]
        fraga = "Vilket påstående stämmer?"

    elif variant == "exponentiell_tolkning":
        start = random.choice([8000, 12000, 15000, 25000])
        p = random.choice([6, 8, 12, 15])
        okar = random.choice([True, False])
        ff = 1 + p / 100 if okar else 1 - p / 100
        ff_latex = _sv_tal(ff, 2).replace(",", "{,}")
        latex_str = f"V(t) = {start} \\cdot {ff_latex}^t"
        info_text = "Värdet $V$ (i kronor) på en samlarklocka efter $t$ år beskrivs av modellen:"

        if okar:
            ratt = f"Värdet ökar med {p} % per år."
            alternativ = [
                ratt,
                f"Värdet ökar med {p} kr per år.",
                f"Värdet minskar med {p} % per år.",
                f"Värdet ökar med {int(round(ff * 100))} % per år.",
            ]
        else:
            ratt = f"Värdet minskar med {p} % per år."
            alternativ = [
                ratt,
                f"Värdet minskar med {100 - p} % per år.",
                f"Värdet ökar med {100 - p} % per år.",
                f"Värdet minskar med {p} kr per år.",
            ]
        fraga = "Hur förändras klockans värde enligt modellen?"

    else:
        vuxen_pris = random.choice([120, 140, 150])
        barn_pris = random.choice([60, 70, 80])
        tot_antal = random.choice([40, 50, 60])
        n_v = tot_antal // 2 + 5
        n_b = tot_antal - n_v
        tot_intakt = n_v * vuxen_pris + n_b * barn_pris

        info_text = (
            f"På en biograf kostar en vuxenbiljett {vuxen_pris} kr och en barnbiljett {barn_pris} kr. "
            f"Till en föreställning såldes totalt {tot_antal} biljetter för sammanlagt {tot_intakt} kr. "
            f"Situationen beskrivs med ekvationssystemet:"
        )
        latex_str = (
            f"\\begin{{cases}} x + y = {tot_antal} \\\\ "
            f"{vuxen_pris}x + {barn_pris}y = {tot_intakt} \\end{{cases}}"
        )
        ratt = "x är antalet vuxenbiljetter och y är antalet barnbiljetter."
        alternativ = [
            ratt,
            "x är priset för en vuxenbiljett och y är priset för en barnbiljett.",
            "x är totala intäkten från vuxna och y är totala intäkten från barn.",
            "x är antalet sålda biljetter och y är totala intäkten i kronor.",
        ]
        fraga = "Vad står variablerna x och y för?"

    random.shuffle(alternativ)
    return Uppgift(
        fraga=fraga,
        ratt_svar=ratt,
        input_typ="radio",
        svarstyp="string",
        info_text=info_text,
        latex_text=latex_str,
        alternativ=alternativ,
    )


def gen_staket_optimering_text() -> Uppgift:
    """Klassisk areaoptimering med staket mot husvägg eller fristående rektangel."""
    mot_vagg = random.choice([True, False])
    x_opt = random.randint(6, 25)
    L = 4 * x_opt

    if mot_vagg:
        max_area = x_opt * (2 * x_opt)
        info_text = (
            f"Bosse ska bygga en rektangulär hundgård intill en lång husvägg. "
            f"Husväggen utgör den ena långsidan, så staket behövs bara längs de övriga **tre sidorna**. "
            f"Han har totalt **{L} meter** staket."
        )
        fraga = "Hur stor blir den maximala arean som hundgården kan få?"
    else:
        max_area = x_opt * x_opt
        info_text = (
            f"En bonde ska hägna in en fristående rektangulär hage på en äng med hjälp av "
            f"**{L} meter** staket (staket runt alla fyra sidor)."
        )
        fraga = "Hur stor blir den maximala arean som hagen kan få?"

    return Uppgift(
        fraga=fraga,
        ratt_svar=max_area,
        input_typ="text",
        svarstyp="int",
        info_text=info_text,
        suffix="m²",
        undertext="Svara med ett heltal i m² (skriv endast talet).",
    )


# =============================================================================
# NIVÅ 2 – Flerstegsproblem, optimering & modellering (C–A-nivå)
# =============================================================================

def gen_prisoptimering_vinst() -> Uppgift:
    """Kvadratisk vinstmaximering när försäljningsvolymen minskar linjärt med priset."""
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

    info_text = (
        f"{namn} säljer {plur} på stranden. Inköpskostnaden är **{c} kr** per {sing}. "
        f"Vid försäljningspriset **{p0} kr/st** säljer {namn} **{N} {plur}** på en dag. "
        f"För varje krona som priset höjs minskar försäljningen med **{m} {plur}** per dag."
    )

    if random.choice([True, False]):
        fraga = f"Vilket försäljningspris per {sing} ger den största möjliga vinsten?"
        svar = p_opt
    else:
        fraga = "Hur stor blir den maximala dagsvinsten?"
        svar = max_vinst

    return Uppgift(
        fraga=fraga,
        ratt_svar=svar,
        input_typ="text",
        svarstyp="int",
        info_text=info_text,
        suffix="kr",
        undertext="Svara i hela kronor.",
    )


def gen_menyer_ny_kombination() -> Uppgift:
    """Två givna kombinationer ger ett ekvationssystem; beräkna priset på en tredje kombination."""
    variant = random.choice(["biomeny", "armband"])

    if variant == "biomeny":
        p_lask = random.choice([40, 50, 60, 70, 80])
        p_pop = random.choice([20, 30, 40, 50])

        konfig = random.choice([
            ((0.5, 1.5), (1.0, 2.0), (2, 0.5, 2, 1.5)),
            ((0.4, 1.5), (0.8, 2.0), (2, 0.6, 2, 1.5)),
            ((0.5, 1.0), (1.0, 3.0), (2, 0.4, 2, 1.5)),
        ])
        (l1, pop1), (l2, pop2), (n_l3, l3_st, n_p3, p3_st) = konfig

        P1 = int(round(l1 * p_lask + pop1 * p_pop))
        P2 = int(round(l2 * p_lask + pop2 * p_pop))
        l3_tot = round(n_l3 * l3_st, 2)
        p3_tot = round(n_p3 * p3_st, 2)
        P3 = int(round(l3_tot * p_lask + p3_tot * p_pop))

        info_text = (
            f"På en biograf sätts menypriserna efter ett fast literpris för läsk och ett fast literpris för popcorn.\n\n"
            f"| Meny | Innehåll | Pris |\n"
            f"| :--- | :--- | :--- |\n"
            f"| **Liten meny** | {_sv_tal(l1, 1)} l läsk + {_sv_tal(pop1, 1)} l popcorn | {P1} kr |\n"
            f"| **Stor meny** | {_sv_tal(l2, 1)} l läsk + {_sv_tal(pop2, 1)} l popcorn | {P2} kr |\n"
            f"| **Dejtmeny** | {n_l3} st {_sv_tal(l3_st, 1)} l läsk + {n_p3} st {_sv_tal(p3_st, 1)} l popcorn | **?** |"
        )
        fraga = "Beräkna priset för en Dejtmeny."

        return Uppgift(
            fraga=fraga,
            ratt_svar=P3,
            input_typ="text",
            svarstyp="int",
            info_text=info_text,
            suffix="kr",
            undertext="Svara i hela kronor.",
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

        info_text = (
            f"Sanna tillverkar smycken av silverkedja och lås. Priset för ett smycke beror på "
            f"kedjans längd (fast pris per meter) plus kostnaden för ett lås.\n\n"
            f"* Ett armband med **{L1} cm** kedja och ett lås kostar **{P1} kr**.\n"
            f"* Ett längre armband med **{L2} cm** kedja och ett lås kostar **{P2} kr**."
        )
        fraga = f"Vad kostar ett halsband med {L3} cm kedja och ett lås?"

        return Uppgift(
            fraga=fraga,
            ratt_svar=P3,
            input_typ="text",
            svarstyp="int",
            info_text=info_text,
            suffix="kr",
            undertext="Svara i hela kronor.",
        )


def gen_upphinnande_delstracka() -> Uppgift:
    """Rörelseproblem i två steg: skärningspunkt mellan två linjer + andel av totalsträcka."""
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

    info_text = (
        f"{namn_a} och {namn_b} ska båda köra bil samma sträcka från stad A till stad B. "
        f"{namn_a} startar tidigare och har hunnit **{s0} km** från stad A när {namn_b} startar från stad A. "
        f"{namn_a} håller medelhastigheten **{v1} km/h** och {namn_b} håller medelhastigheten **{v2} km/h**. "
        f"Precis när {namn_b} kör om {namn_a} har de färdats **{k_text}** av hela sträckan mellan stad A och stad B."
    )
    fraga = "Hur lång är hela sträckan mellan stad A och stad B?"

    return Uppgift(
        fraga=fraga,
        ratt_svar=total_stracka,
        input_typ="text",
        svarstyp="int",
        info_text=info_text,
        suffix="km",
        undertext="Svara i hela kilometer (skriv endast talet).",
    )


def gen_exponentiell_prognos_ar() -> Uppgift:
    """Exponentiell modell från två datapunkter: bestäm årlig förändringsfaktor och prognosår."""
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

        # Garanterar samma årtal oavsett om eleven använder exakt a eller 3 decimaler
        if ar_exakt == ar_3dec and 0.12 < frac_exakt < 0.45 and 0.12 < frac_3dec < 0.45:
            hittad = True
            break

    if not hittad:
        ar1, dt, ar2 = 2014, 5, 2019
        y1, y2, M = 1000, 1470, 2600
        a_exakt = (y2 / y1) ** (1 / dt)
        t_exakt = math.log(M / y1) / math.log(a_exakt)
        ar_exakt = ar1 + int(math.floor(t_exakt))

    info_text = (
        f"{beskr} ökade från **{y1} {enhet}** år **{ar1}** till **{y2} {enhet}** år **{ar2}**. "
        f"Anta att den årliga procentuella ökningen fortsätter att vara densamma."
    )
    fraga = f"Under vilket år når antalet/värdet {M} {enhet}?"

    return Uppgift(
        fraga=fraga,
        ratt_svar=ar_exakt,
        input_typ="text",
        svarstyp="int",
        info_text=info_text,
        undertext="Ange årtalet (t.ex. 2028). Använd minst tre decimaler på förändringsfaktorn.",
    )


def gen_baklanges_statistik() -> Uppgift:
    """Bestäm extremvärde för 4 värden utifrån medelvärde, median och variationsbredd."""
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

    info_text = f"För {beskr} gäller följande statistiska mått:"
    info_box_text = (
        f"Medelvärde: {medel} {suffix}  |  "
        f"Median: {m} {suffix}  |  "
        f"Variationsbredd: {varbredd} {suffix}"
    )
    fraga = f"Bestäm den {extrem_ord} {mal_subst}."

    return Uppgift(
        fraga=fraga,
        ratt_svar=svar,
        input_typ="text",
        svarstyp="int",
        info_text=info_text,
        info_box_text=info_box_text,
        info_box_style="blue",
        suffix=suffix,
        undertext="Svara med ett heltal (skriv endast talet).",
    )


def gen_parabel_kast_eller_valv() -> Uppgift:
    """Modellera en andragradsfunktion från start-/maxpunkt eller tunnelvalv och beräkna nytt värde."""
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
            dict(x=0, y=h0, text=f"Start: {_sv_tal(h0, 2)} m", showarrow=True, arrowhead=2, ax=40, ay=20),
            dict(x=d, y=h_max, text=f"Maxhöjd {_sv_tal(h_max, 2)} m<br>(x = {d} m)", showarrow=True, arrowhead=2, ax=0, ay=-35),
        ]
        fig = _skapa_parabel_figur(xs, ys, "Skiss av kastbanan (ej skalenlig)", annoteringar)

        info_text = (
            f"Arne kastar en pil vars bana följer en andragradsfunktion $y(x)$, där $y$ är pilens höjd "
            f"över marken (i meter) och $x$ är avståndet i sidled (i meter). "
            f"Pilen lämnar handen vid $x = 0$ på höjden **{_sv_tal(h0, 2)} m** och når sin högsta höjd "
            f"**{_sv_tal(h_max, 2)} m** efter **{d} m** i sidled."
        )
        fraga = f"På vilken höjd befinner sig pilen efter {x1} m i sidled?"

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

        info_text = (
            f"En tunnelöppning har formen av en parabel. Vid marknivå är tunneln **{B} m** bred, "
            f"och i mitten är dess maximala höjd **{H} m**."
        )
        fraga = f"Hur högt är det till taket på avståndet {x1} m från den vänstra tunnelkanten?"

    return Uppgift(
        fraga=fraga,
        ratt_svar=svar,
        input_typ="text",
        svarstyp="float",
        info_text=info_text,
        plotly_fig=fig,
        suffix="m",
        tolerans=0.05,
        undertext="Svara i meter med två decimaler.",
    )


def gen_tidsomvandling_procent() -> Uppgift:
    """Omvandla procentuell förändring per månad/kvartal till procentuell förändring per år."""
    okar = random.choice([True, False])
    period_typ = random.choice(["manad", "kvartal"])
    n = 12 if period_typ == "manad" else 4
    period_ord = "månad" if period_typ == "manad" else "kvartal"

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

    info_text = f"{foremal} {riktning} med **{_sv_tal(p, 1)} %** per **{period_ord}**."
    fraga = f"Med hur många procent {riktning} {subst} på ett helt år?"

    return Uppgift(
        fraga=fraga,
        ratt_svar=procent_ar,
        input_typ="text",
        svarstyp="procent",
        info_text=info_text,
        suffix="%",
        tolerans=0.2,
        undertext="Svara med en decimal.",
    )


def gen_offert_omkrets_area() -> Uppgift:
    """Kombinationsproblem: linjärt ekvationssystem för (O, A) följt av andragradsekvation för sidorna."""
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

    info_text = (
        f"En kund ska beställa **{objekt}** och begär in två offerter. "
        f"Priset i varje offert beror på omkretsen ({omkrets_mat}) och arean ({area_mat}):\n\n"
        f"* **Företag 1:** {c1} kr/m för {omkrets_mat} + {d1} kr/m² för {area_mat} → totalt **{P1} kr**.\n"
        f"* **Företag 2:** {c2} kr/m för {omkrets_mat} + {d2} kr/m² för {area_mat} → totalt **{P2} kr**."
    )
    fraga = "Bestäm rektangelns kortsida och långsida (i meter)."

    return Uppgift(
        fraga=fraga,
        ratt_svar=[x, y],
        input_typ="flera_text",
        svarstyp="ordered_float",
        info_text=info_text,
        flera_labels=["Kortsida (m)", "Långsida (m)"],
        tolerans=0.05,
        undertext="Ange kortsidan först och långsidan sedan.",
    )


# =============================================================================
# DISPATCHER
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


def skapa_problemlosning_uppgift(niva: int = 1, typ: Optional[str] = None) -> Uppgift:
    """Genererar en slumpmässig eller specifik problemlösningsuppgift för vald nivå."""
    pool = GENERATORER_NIVA_1 if niva == 1 else GENERATORER_NIVA_2
    if typ and typ in pool:
        return pool[typ]()
    vald_typ = random.choice(list(pool.keys()))
    return pool[vald_typ]()
