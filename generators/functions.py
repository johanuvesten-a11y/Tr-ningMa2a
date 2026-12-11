import random
import numpy as np
import plotly.graph_objects as go
from models import Uppgift
from utils import formatera_polynom


def _applicera_koordinatsystem(
    fig: go.Figure,
    x_range: list[float],
    y_range: list[float],
    x_dtick: int = 1,
    y_dtick: int = 1,
    x_label_dtick: int | None = None,
    y_label_dtick: int | None = None,
    height: int = 350,
) -> go.Figure:
    """Formaterar ett Plotly-diagram i samma stil som Ma1a med pilar, rutnät och siffror på axlarna."""
    x_min, x_max = x_range
    y_min, y_max = y_range
    # Lägg till en liten marginal så att pilspetsar, 'x', 'y' och ändtal ryms väl innanför rutnätet
    pad_x = x_dtick * 0.8
    pad_y = y_dtick * 0.8
    plot_x_min, plot_x_max = x_min - pad_x, x_max + pad_x
    plot_y_min, plot_y_max = y_min - pad_y, y_max + pad_y
    # Placera axlarna vid 0 om 0 ligger inom intervallet, annars vid närmaste kant
    x_axel = min(max(0, plot_x_min), plot_x_max)
    y_axel = min(max(0, plot_y_min), plot_y_max)
    # Välj lagom steg mellan siffrorna så att axlarna inte blir grötiga (rutnätet har fortfarande steg x_dtick/y_dtick)
    if x_label_dtick is None:
        span_x = x_max - x_min
        if span_x >= 16:
            x_label_dtick = 5 * x_dtick
        elif span_x >= 8:
            x_label_dtick = 2 * x_dtick
        else:
            x_label_dtick = x_dtick
    if y_label_dtick is None:
        span_y = y_max - y_min
        if span_y >= 16:
            y_label_dtick = 5 * y_dtick
        elif span_y >= 8:
            y_label_dtick = 2 * y_dtick
        else:
            y_label_dtick = y_dtick
    # Beräkna vilka tal som ska märkas ut på respektive axel
    x_start = int(np.ceil(x_min / x_label_dtick)) * x_label_dtick
    x_ticks = [
        v for v in range(x_start, int(np.floor(x_max)) + 1, x_label_dtick)
        if v != x_axel
    ]
    y_start = int(np.ceil(y_min / y_label_dtick)) * y_label_dtick
    y_ticks = [
        v for v in range(y_start, int(np.floor(y_max)) + 1, y_label_dtick)
        if v != y_axel
    ]
    # Rita x-axel och y-axel med pilar
    fig.add_annotation(
        x=plot_x_max, y=y_axel,
        ax=plot_x_min, ay=y_axel,
        xref="x", yref="y", axref="x", ayref="y",
        showarrow=True, arrowhead=2, arrowsize=1.0, arrowwidth=2, arrowcolor="black",
    )
    fig.add_annotation(
        x=x_axel, y=plot_y_max,
        ax=x_axel, ay=plot_y_min,
        xref="x", yref="y", axref="x", ayref="y",
        showarrow=True, arrowhead=2, arrowsize=1.0, arrowwidth=2, arrowcolor="black",
    )
    # Etikett 'x' under högra pilspetsen och 'y' till vänster om övre pilspetsen
    fig.add_annotation(
        x=plot_x_max, y=y_axel,
        text="x",
        showarrow=False,
        xanchor="right", yanchor="top",
        xshift=-2, yshift=-6,
        font=dict(size=13, color="black"),
    )
    fig.add_annotation(
        x=x_axel, y=plot_y_max,
        text="y",
        showarrow=False,
        xanchor="right", yanchor="top",
        xshift=-8, yshift=-1,
        font=dict(size=13, color="black"),
    )
    # Nolla i origo (nere till vänster om axelkorset)
    if plot_x_min < 0 < plot_x_max and plot_y_min < 0 < plot_y_max:
        fig.add_annotation(
            x=0, y=0,
            text="0",
            showarrow=False,
            xanchor="right", yanchor="top",
            xshift=-6, yshift=-5,
            font=dict(size=12, color="#111111"),
        )
    # Numrering direkt under x-axeln
    for xv in x_ticks:
        fig.add_annotation(
            x=xv, y=y_axel,
            text=str(xv),
            showarrow=False,
            xanchor="center", yanchor="top",
            yshift=-6,
            font=dict(size=12, color="#111111"),
        )
    # Numrering direkt till vänster om y-axeln
    for yv in y_ticks:
        fig.add_annotation(
            x=x_axel, y=yv,
            text=str(yv),
            showarrow=False,
            xanchor="right", yanchor="middle",
            xshift=-7,
            font=dict(size=12, color="#111111"),
        )
    fig.update_layout(
        xaxis=dict(
            range=[plot_x_min, plot_x_max],
            tick0=0,
            dtick=x_dtick,
            showgrid=True,
            gridcolor="#d3d3d3",
            gridwidth=1,
            zeroline=False,
            showticklabels=False,
            fixedrange=True,
        ),
        yaxis=dict(
            range=[plot_y_min, plot_y_max],
            tick0=0,
            dtick=y_dtick,
            showgrid=True,
            gridcolor="#d3d3d3",
            gridwidth=1,
            zeroline=False,
            showticklabels=False,
            fixedrange=True,
        ),
        height=height,
        margin=dict(l=15, r=15, t=15, b=15),
        plot_bgcolor="white",
        paper_bgcolor="white",
        showlegend=False,
        hovermode=False,
    )
    return fig


def _formatera_linje_ekv(k_num: int, k_den: int, m: int) -> str:
    """Formaterar en rät linjes ekvation snyggt (utan '+-', '+0' eller '1x') och SymPy-kompatibelt."""
    if k_den == 1:
        if k_num == 1:
            k_del = "x"
        elif k_num == -1:
            k_del = "-x"
        else:
            k_del = f"{k_num}x"
    else:
        k_del = f"({k_num}/{k_den})x"
    if m == 0:
        return f"y = {k_del}"
    if m > 0:
        return f"y = {k_del} + {m}"
    return f"y = {k_del} - {abs(m)}"


def _formatera_tal_sv(val: float) -> str:
    """Formaterar heltal utan '.0' och decimaltal med svenskt decimalkomma."""
    if abs(val - round(val)) < 1e-9:
        return str(int(round(val)))
    return f"{val:.2f}".rstrip("0").rstrip(".").replace(".", ",")


def _formatera_olikhet_intervall(var: str, low_val: int, low_sluten: bool, high_val: int, high_sluten: bool) -> str:
    """Formaterar ett dubbelt intervall som t.ex. '2 ≤ x < 10'."""
    op1 = "≤" if low_sluten else "<"
    op2 = "≤" if high_sluten else "<"
    return f"{low_val} {op1} {var} {op2} {high_val}"


def _bygg_olikhets_alternativ(var: str, low_val: int, low_sluten: bool, high_val: int, high_sluten: bool) -> list[str]:
    """Skapar rätt olikhetsintervall och tre distraktorer med olika kombinationer av < och ≤."""
    ratt = _formatera_olikhet_intervall(var, low_val, low_sluten, high_val, high_sluten)
    kandidater = [
        _formatera_olikhet_intervall(var, low_val, True, high_val, True),
        _formatera_olikhet_intervall(var, low_val, False, high_val, False),
        _formatera_olikhet_intervall(var, low_val, True, high_val, False),
        _formatera_olikhet_intervall(var, low_val, False, high_val, True),
    ]
    unika = []
    for k in [ratt] + kandidater:
        if k not in unika:
            unika.append(k)
    return unika[:4]


def skapa_rata_linjen_uppgift(niva: int) -> Uppgift:
    """Räta linjens ekvation y = kx + m."""
    if niva == 1:
        typ = random.choice(['avlas_graf', 'punkt_pa_linje', 'skarning_axel', 'k_och_punkt', 'tva_punkter'])
        if typ == 'avlas_graf':
            k = random.choice([-3, -2, -1, 1, 2, 3])
            m = random.randint(-4, 4)
            x_vals = np.linspace(-5.8, 5.8, 200)
            y_vals = k * x_vals + m
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=x_vals, y=y_vals, mode='lines', line=dict(color='#0000ff', width=2.5), hoverinfo='skip'))
            _applicera_koordinatsystem(fig, x_range=[-5, 5], y_range=[-6, 6], x_dtick=1, y_dtick=1, height=350)
            return Uppgift(
                info_text="Bestäm ekvationen för den räta linjen i diagrammet:",
                plotly_fig=fig,
                fraga="Skriv linjens ekvation på formen y = kx + m:",
                ratt_svar=_formatera_linje_ekv(k, 1, m),
                input_typ="text",
                svarstyp="ekvation_linje",
                undertext="Bestäm linjens lutning (k) och skärning med y-axeln (m) ur grafen."
            )
        elif typ == 'punkt_pa_linje':
            k = random.choice([-4, -3, -2, 2, 3, 4])
            m = random.choice([x for x in range(-7, 8) if x != 0])
            x_val = random.choice([x for x in range(-5, 6) if x != 0])
            y_val = k * x_val + m
            linje_str = f"y = {formatera_polynom([(k, 'x'), (m, '')])}"
            if random.choice(['berakna_y', 'berakna_x']) == 'berakna_y':
                return Uppgift(
                    info_box_text=f"En rät linje har ekvationen {linje_str}. En punkt på linjen har x-koordinaten {x_val}.",
                    info_box_style="blue",
                    fraga="Beräkna punktens y-koordinat:",
                    ratt_svar=y_val,
                    input_typ="text",
                    svarstyp="int",
                    undertext="Sätt in det givna x-värdet i linjens ekvation."
                )
            else:
                return Uppgift(
                    info_box_text=f"En rät linje har ekvationen {linje_str}. En punkt på linjen har y-koordinaten {y_val}.",
                    info_box_style="blue",
                    fraga="Beräkna punktens x-koordinat:",
                    ratt_svar=x_val,
                    input_typ="text",
                    svarstyp="int",
                    undertext="Sätt in det givna y-värdet i linjens ekvation och lös ekvationen."
                )
        elif typ == 'skarning_axel':
            axel = random.choice(['x', 'y'])
            if axel == 'x':
                k = random.choice([-3, -2, -1, 1, 2, 3])
                x0 = random.choice([x for x in range(-5, 6) if x != 0])
                m = -k * x0
                linje_str = f"y = {formatera_polynom([(k, 'x'), (m, '')])}"
                return Uppgift(
                    info_box_text=f"En rät linje har ekvationen {linje_str}.",
                    info_box_style="blue",
                    fraga="Bestäm koordinaterna för linjens skärningspunkt med x-axeln:",
                    ratt_svar=[float(x0), 0.0],
                    input_typ="flera_text",
                    svarstyp="punkt",
                    flera_labels=["x =", "y ="],
                    undertext="Fundera på vilket y-värde alla punkter på x-axeln har."
                )
            else:
                k = random.choice([-4, -3, -2, 2, 3, 4])
                m = random.choice([x for x in range(-7, 8) if x != 0])
                linje_str = f"y = {formatera_polynom([(k, 'x'), (m, '')])}"
                return Uppgift(
                    info_box_text=f"En rät linje har ekvationen {linje_str}.",
                    info_box_style="blue",
                    fraga="Bestäm koordinaterna för linjens skärningspunkt med y-axeln:",
                    ratt_svar=[0.0, float(m)],
                    input_typ="flera_text",
                    svarstyp="punkt",
                    flera_labels=["x =", "y ="],
                    undertext="Fundera på vilket x-värde alla punkter på y-axeln har."
                )
        elif typ == 'k_och_punkt':
            k = random.choice([-4, -3, -2, -1, 1, 2, 3, 4])
            m = random.randint(-6, 6)
            px = random.choice([x for x in range(-4, 5) if x != 0])
            py = k * px + m
            return Uppgift(
                info_box_text=f"En rät linje har riktningskoefficienten k = {k} och går genom punkten ({px}, {py}).",
                info_box_style="blue",
                fraga="Bestäm linjens ekvation på formen y = kx + m:",
                ratt_svar=_formatera_linje_ekv(k, 1, m),
                input_typ="text",
                svarstyp="ekvation_linje",
                undertext="Sätt in k-värdet och punktens koordinater i räta linjens ekvation."
            )
        else:
            k = random.choice([-4, -3, -2, -1, 1, 2, 3, 4])
            m = random.randint(-6, 6)
            x1 = random.randint(-3, 2)
            x2 = x1 + random.randint(1, 4)
            y1, y2 = k * x1 + m, k * x2 + m
            return Uppgift(
                info_box_text=f"En rät linje går genom punkterna ({x1}, {y1}) och ({x2}, {y2}).",
                info_box_style="blue",
                fraga="Bestäm linjens ekvation på formen y = kx + m:",
                ratt_svar=_formatera_linje_ekv(k, 1, m),
                input_typ="text",
                svarstyp="ekvation_linje",
                undertext="Bestäm först riktningskoefficienten k och därefter m-värdet."
            )
    else:
        typ = random.choice([
            'tva_punkter_brak',
            'parallell',
            'skarning_allman_form',
            'k_och_punkt_brak',
            'vinkelrat_linje'
        ])
        if typ == 'tva_punkter_brak':
            k_num = random.choice([-5, -3, -1, 1, 3, 5])
            k_den = 2
            m = random.randint(-5, 5)
            x1 = random.choice([-4, -2, 0, 2])
            x2 = x1 + random.choice([2, 4])
            y1 = (k_num * x1) // k_den + m
            y2 = (k_num * x2) // k_den + m
            return Uppgift(
                info_box_text=f"En rät linje går genom punkterna ({x1}, {y1}) och ({x2}, {y2}).",
                info_box_style="blue",
                fraga="Bestäm linjens ekvation på formen y = kx + m:",
                ratt_svar=_formatera_linje_ekv(k_num, k_den, m),
                input_typ="text",
                svarstyp="ekvation_linje",
                undertext="Bestäm först riktningskoefficienten k och därefter m-värdet."
            )
        elif typ == 'parallell':
            k = random.choice([-3, -2, 2, 3, 4])
            m1 = random.randint(-5, 5)
            m2 = random.choice([x for x in range(-6, 7) if x != m1])
            px = random.choice([-3, -2, -1, 1, 2, 3])
            py = k * px + m2
            linje1_str = f"y = {formatera_polynom([(k, 'x'), (m1, '')])}"
            return Uppgift(
                info_box_text=f"En rät linje L är parallell med linjen {linje1_str} och går genom punkten ({px}, {py}).",
                info_box_style="blue",
                fraga="Bestäm ekvationen för linjen L på formen y = kx + m:",
                ratt_svar=_formatera_linje_ekv(k, 1, m2),
                input_typ="text",
                svarstyp="ekvation_linje",
                undertext="Parallella linjer har samma riktningskoefficient k."
            )
        elif typ == 'skarning_allman_form':
            a = random.choice([2, 3, 4])
            b = random.choice([-4, -3, -2, 2, 3, 4])
            mult = random.choice([-2, -1, 1, 2, 3])
            c = a * abs(b) * mult
            ekv_str = f"{formatera_polynom([(a, 'x'), (b, 'y')])} = {c}"
            axel = random.choice(['x', 'y'])
            if axel == 'x':
                x0 = c // a
                ratt = [float(x0), 0.0]
            else:
                y0 = c // b
                ratt = [0.0, float(y0)]
            return Uppgift(
                info_box_text=f"En rät linje beskrivs av ekvationen {ekv_str}.",
                info_box_style="blue",
                fraga=f"Bestäm koordinaterna för linjens skärningspunkt med {axel}-axeln:",
                ratt_svar=ratt,
                input_typ="flera_text",
                svarstyp="punkt",
                flera_labels=["x =", "y ="],
                undertext="Sätt in 0 för den variabel som är noll på axeln och lös ekvationen."
            )
        elif typ == 'vinkelrat_linje':
            k1 = random.choice([-3, -2, 2, 3])
            k2_num = 1 if k1 < 0 else -1
            k2_den = abs(k1)
            m1 = random.randint(-4, 4)
            m2 = random.randint(-4, 4)
            px = k2_den * random.choice([-2, -1, 1, 2])
            py = (k2_num * px) // k2_den + m2
            linje1_str = f"y = {formatera_polynom([(k1, 'x'), (m1, '')])}"
            return Uppgift(
                info_box_text=f"En rät linje är vinkelrät mot linjen {linje1_str} och går genom punkten ({px}, {py}).",
                info_box_style="blue",
                fraga="Bestäm linjens ekvation på formen y = kx + m:",
                ratt_svar=_formatera_linje_ekv(k2_num, k2_den, m2),
                input_typ="text",
                svarstyp="ekvation_linje",
                undertext="För vinkelräta linjer gäller k₁ · k₂ = −1."
            )
        else:
            k_num = random.choice([-3, -1, 1, 3])
            k_den = 2
            m = random.randint(-5, 5)
            px = random.choice([-4, -2, 2, 4])
            py = (k_num * px) // k_den + m
            k_str = f"{k_num}/{k_den}"
            return Uppgift(
                info_box_text=f"En rät linje har riktningskoefficienten k = {k_str} och går genom punkten ({px}, {py}).",
                info_box_style="blue",
                fraga="Bestäm linjens ekvation på formen y = kx + m:",
                ratt_svar=_formatera_linje_ekv(k_num, k_den, m),
                input_typ="text",
                svarstyp="ekvation_linje",
                undertext="Sätt in k-värdet och punktens koordinater för att bestämma m."
            )


def skapa_andragradsfunktion_uppgift(niva: int) -> Uppgift:
    """Andragradsfunktioner, nollställen, symmetrilinje, extrempunkt, definitions-/värdemängd och grafer."""
    if niva == 1:
        typ = random.choice(['symmetrilinje_nollstallen', 'avlas_c', 'symmetrilinje_graf', 'def_vardemangd_graf'])
        if typ == 'symmetrilinje_nollstallen':
            r1 = random.randint(-4, 2)
            r2 = r1 + random.choice([2, 4, 6])
            a = random.choice([1, -1])
            sym = (r1 + r2) // 2
            b = -a * (r1 + r2)
            c = a * r1 * r2
            funk_str = f"f(x) = {formatera_polynom([(a, 'x^2'), (b, 'x'), (c, '')])}"
            return Uppgift(
                info_box_text=f"Andragradsfunktionen {funk_str} har nollställena x₁ = {r1} och x₂ = {r2}.",
                info_box_style="blue",
                fraga="Ange ekvationen för funktionens symmetrilinje:",
                ratt_svar=f"x={sym}",
                input_typ="text",
                svarstyp="ekvation_x",
                undertext="Utnyttja parabelns symmetri. Skriv svaret som en ekvation (t.ex. x = 2)."
            )
        elif typ == 'avlas_c':
            # Välj rötter så att |c| <= 6 och både y-skärning och extrempunkt syns tydligt
            r1 = random.randint(-3, 1)
            r2 = r1 + random.choice([2, 4])
            a = random.choice([1, -1])
            sym = (r1 + r2) // 2
            b = -a * (r1 + r2)
            c = a * r1 * r2
            y_ext = a * (sym ** 2) + b * sym + c
            x_min = min(-2, r1 - 1, sym - 3)
            x_max = max(2, r2 + 1, sym + 3)
            y_min = min(-3, y_ext - 1, c - 1)
            y_max = max(3, y_ext + 1, c + 1)
            x_vals = np.linspace(x_min - 0.8, x_max + 0.8, 250)
            y_vals = a * x_vals**2 + b * x_vals + c
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=x_vals, y=y_vals, mode='lines', line=dict(color='#0000ff', width=2.5), hoverinfo='skip'))
            _applicera_koordinatsystem(fig, x_range=[x_min, x_max], y_range=[y_min, y_max], x_dtick=1, y_dtick=1, y_label_dtick=1, height=350)
            return Uppgift(
                info_text="Bilden visar grafen till en andragradsfunktion på formen f(x) = ax² + bx + c:",
                plotly_fig=fig,
                fraga="Bestäm värdet på konstanten c:",
                ratt_svar=c,
                input_typ="text",
                svarstyp="int",
                undertext="Fundera på vad f(0) blir."
            )
        elif typ == 'def_vardemangd_graf':
            # Begränsad kurva med tydliga fyllda (sluten: ≤) och ofyllda (öppen: <) ändpunkter
            x_start = random.randint(1, 3)
            x_slut = x_start + random.randint(4, 6)
            p1_sluten = random.choice([True, False])
            p2_sluten = random.choice([True, False])
            # Väljer y-värden så att ändpunkterna direkt ger min- och maxvärde för y
            minskar = random.choice([True, False])
            if minskar:
                y_start = random.randint(6, 9)
                y_slut = random.randint(1, 4)
                y_low, y_high = y_slut, y_start
                y_low_sluten, y_high_sluten = p2_sluten, p1_sluten
            else:
                y_start = random.randint(1, 4)
                y_slut = random.randint(6, 9)
                y_low, y_high = y_start, y_slut
                y_low_sluten, y_high_sluten = p1_sluten, p2_sluten
            # Mjuk kurva mellan (x_start, y_start) och (x_slut, y_slut)
            t = np.linspace(0, 1, 150)
            x_kurva = x_start + t * (x_slut - x_start)
            y_kurva = y_start + (y_slut - y_start) * (t ** 1.4)
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=x_kurva, y=y_kurva, mode='lines',
                line=dict(color='#d9534f', width=2.5), hoverinfo='skip'
            ))
            # Första ändpunkten: fylld = ≤ (ingår), ofylld = < (ingår inte)
            fig.add_trace(go.Scatter(
                x=[x_start], y=[y_start], mode='markers',
                marker=dict(
                    size=10,
                    color='#d9534f' if p1_sluten else 'white',
                    line=dict(color='#d9534f', width=2.5)
                ),
                hoverinfo='skip'
            ))
            # Andra ändpunkten
            fig.add_trace(go.Scatter(
                x=[x_slut], y=[y_slut], mode='markers',
                marker=dict(
                    size=10,
                    color='#d9534f' if p2_sluten else 'white',
                    line=dict(color='#d9534f', width=2.5)
                ),
                hoverinfo='skip'
            ))
            _applicera_koordinatsystem(
                fig,
                x_range=[0, x_slut + 1],
                y_range=[0, max(y_start, y_slut) + 1],
                x_dtick=1,
                y_dtick=1,
                x_label_dtick=1,
                y_label_dtick=1,
                height=360,
            )
            sok_def = random.choice([True, False])
            if sok_def:
                ratt_svar = _formatera_olikhet_intervall("x", x_start, p1_sluten, x_slut, p2_sluten)
                alts = _bygg_olikhets_alternativ("x", x_start, p1_sluten, x_slut, p2_sluten)
                fraga_txt = "Vilken är funktionens definitionsmängd?"
            else:
                ratt_svar = _formatera_olikhet_intervall("y", y_low, y_low_sluten, y_high, y_high_sluten)
                alts = _bygg_olikhets_alternativ("y", y_low, y_low_sluten, y_high, y_high_sluten)
                fraga_txt = "Vilken är funktionens värdemängd?"
            random.shuffle(alts)
            return Uppgift(
                info_text="Studera grafen till funktionen y = f(x) nedan:",
                plotly_fig=fig,
                fraga=fraga_txt,
                ratt_svar=ratt_svar,
                alternativ=alts,
                input_typ="radio",
                svarstyp="string",
                undertext="Definitionsmängden avser tillåtna x-värden, värdemängden avser möjliga y-värden. Fylld punkt innebär att värdet ingår (≤), ofylld att det inte ingår (<)."
            )
        else:  # symmetrilinje_graf
            r1 = random.randint(-4, 2)
            r2 = r1 + random.choice([2, 4])
            a = random.choice([1, -1])
            sym = (r1 + r2) // 2
            b = -a * (r1 + r2)
            c = a * r1 * r2
            y_ext = a * (sym ** 2) + b * sym + c
            x_min = min(-1, sym - 4)
            x_max = max(1, sym + 4)
            y_min = min(-3, y_ext - 2) if a > 0 else -5
            y_max = 5 if a > 0 else max(3, y_ext + 2)
            x_vals = np.linspace(x_min - 0.8, x_max + 0.8, 250)
            y_vals = a * x_vals**2 + b * x_vals + c
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=x_vals, y=y_vals, mode='lines', line=dict(color='#0000ff', width=2.5), hoverinfo='skip'))
            _applicera_koordinatsystem(fig, x_range=[x_min, x_max], y_range=[y_min, y_max], x_dtick=1, y_dtick=1, x_label_dtick=1, height=350)
            return Uppgift(
                info_text="Studera andragradskurvan nedan:",
                plotly_fig=fig,
                fraga="Ange ekvationen för kurvans symmetrilinje:",
                ratt_svar=f"x={sym}",
                input_typ="text",
                svarstyp="ekvation_x",
                undertext="Skriv svaret som en ekvation (t.ex. x = 2)."
            )
    else:
        typ = random.choice([
            'andra_nollstallet',
            'extrempunkt_koordinater',
            'extremvarde_algebraiskt',
            'faktorform_nollstallen',
            'parameter_genom_punkt',
            'skarning_linje_parabel',
            'graf_positiv_negativ'
        ])
        if typ == 'andra_nollstallet':
            sym = random.randint(-3, 4)
            avstand = random.randint(2, 5)
            r1 = sym - avstand
            r2 = sym + avstand
            if random.choice([True, False]):
                r1, r2 = r2, r1
            return Uppgift(
                info_box_text=f"En andragradsfunktion har symmetrilinjen x = {sym}. Ett av funktionens nollställen är x = {r1}.",
                info_box_style="blue",
                fraga="Bestäm funktionens andra nollställe:",
                ratt_svar=r2,
                input_typ="text",
                svarstyp="int",
                undertext="Utnyttja parabelns symmetri kring symmetrilinjen."
            )
        elif typ == 'extrempunkt_koordinater':
            a = random.choice([1, -1])
            sym = random.randint(-4, 4)
            p = -2 * sym
            q = random.randint(-6, 6)
            funk_str = f"f(x) = {formatera_polynom([(a, 'x^2'), (a*p, 'x'), (q, '')])}"
            extrem_y = a * (sym**2) + a * p * sym + q
            punkt_typ = "minimipunktens" if a > 0 else "maximipunktens"
            return Uppgift(
                info_box_text=f"Givet andragradsfunktionen {funk_str}.",
                info_box_style="blue",
                fraga=f"Bestäm {punkt_typ} koordinater (x och y):",
                ratt_svar=[float(sym), float(extrem_y)],
                input_typ="flera_text",
                svarstyp="punkt",
                flera_labels=["x =", "y ="],
                undertext="Börja med att bestämma x-koordinaten via symmetrilinjen och sätt sedan in i f(x)."
            )
        elif typ == 'extremvarde_algebraiskt':
            a = random.choice([1, -1])
            sym = random.randint(-4, 4)
            p = -2 * sym
            q = random.randint(-6, 6)
            funk_str = f"f(x) = {formatera_polynom([(a, 'x^2'), (a*p, 'x'), (q, '')])}"
            extrem_y = a * (sym**2) + a * p * sym + q
            typ_ord = "minimivärde" if a > 0 else "maximivärde"
            return Uppgift(
                info_box_text=f"Givet andragradsfunktionen {funk_str}.",
                info_box_style="blue",
                fraga=f"Beräkna funktionens {typ_ord} (y-värdet i extrempunkten):",
                ratt_svar=extrem_y,
                input_typ="text",
                svarstyp="int",
                undertext="Börja med att bestämma funktionens symmetrilinje."
            )
        elif typ == 'faktorform_nollstallen':
            a = random.choice([1, 2, -1, -2])
            r1 = random.choice([-4, -3, -2, -1, 1, 2, 3])
            r2 = random.choice([x for x in [-4, -3, -2, -1, 1, 2, 3, 4] if x != r1])
            f1 = f"(x - {r1})" if r1 > 0 else f"(x + {abs(r1)})"
            f2 = f"(x - {r2})" if r2 > 0 else f"(x + {abs(r2)})"
            a_str = "" if a == 1 else ("-" if a == -1 else str(a))
            funk_str = f"f(x) = {a_str}{f1}{f2}"
            return Uppgift(
                info_box_text=f"Givet andragradsfunktionen {funk_str}.",
                info_box_style="blue",
                fraga="Bestäm funktionens två nollställen:",
                ratt_svar=sorted([float(r1), float(r2)]),
                input_typ="flera_text",
                svarstyp="array_float",
                flera_labels=["x₁ =", "x₂ ="],
                undertext="Nollställena fås där f(x) = 0, dvs. när minst en faktor är lika med 0."
            )
        elif typ == 'parameter_genom_punkt':
            c_val = random.choice([-6, -4, -2, 1, 3, 5])
            a_val = random.choice([-5, -3, -2, 2, 3, 5])
            px = random.choice([-3, -2, 2, 3])
            py = px**2 + a_val * px + c_val
            funk_str = f"f(x) = {formatera_polynom([(1, 'x^2'), (1, 'ax'), (c_val, '')])}"
            return Uppgift(
                info_box_text=f"Andragradsfunktionen {funk_str} går genom punkten ({px}, {py}).",
                info_box_style="blue",
                fraga="Bestäm värdet på konstanten a:",
                ratt_svar=a_val,
                input_typ="text",
                svarstyp="int",
                undertext=f"Sätt in f({px}) = {py} i funktionsuttrycket och lös ut a."
            )
        elif typ == 'skarning_linje_parabel':
            x1 = random.choice([-3, -2, -1, 1])
            x2 = random.choice([x for x in [-1, 1, 2, 3, 4] if x != x1])
            k_lin = random.choice([-2, -1, 1, 2, 3])
            m_lin = random.choice([-3, -1, 1, 2, 4])
            b_par = k_lin - (x1 + x2)
            c_par = m_lin + x1 * x2
            f_str = f"f(x) = {formatera_polynom([(1, 'x^2'), (b_par, 'x'), (c_par, '')])}"
            g_str = f"g(x) = {formatera_polynom([(k_lin, 'x'), (m_lin, '')])}"
            return Uppgift(
                info_box_text=f"Två funktioner ges av {f_str} och {g_str}.",
                info_box_style="blue",
                fraga="Bestäm x-koordinaterna för de punkter där f(x) = g(x):",
                ratt_svar=sorted([float(x1), float(x2)]),
                input_typ="flera_text",
                svarstyp="array_float",
                flera_labels=["x₁ =", "x₂ ="],
                undertext="Sätt f(x) = g(x), samla allt i ett led och lös andragradsekvationen."
            )
        else:  # graf_positiv_negativ
            r1 = random.randint(-3, 0)
            r2 = r1 + random.choice([2, 3, 4])
            a = random.choice([1, -1])
            b = -a * (r1 + r2)
            c = a * r1 * r2
            sym = (r1 + r2) / 2.0
            y_ext = a * (sym ** 2) + b * sym + c
            x_min = min(-2, r1 - 2)
            x_max = max(2, r2 + 2)
            y_min = min(-4, int(np.floor(y_ext)) - 2) if a > 0 else -5
            y_max = 5 if a > 0 else max(4, int(np.ceil(y_ext)) + 2)
            x_vals = np.linspace(x_min - 0.8, x_max + 0.8, 250)
            y_vals = a * x_vals**2 + b * x_vals + c
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=x_vals, y=y_vals, mode='lines', line=dict(color='#0000ff', width=2.5), hoverinfo='skip'))
            _applicera_koordinatsystem(fig, x_range=[x_min, x_max], y_range=[y_min, y_max], x_dtick=1, y_dtick=1, x_label_dtick=1, height=350)
            fraga_positiv = random.choice([True, False])
            yttre_ar_ratt = (a > 0) == fraga_positiv
            op = ">" if fraga_positiv else "<"
            fraga_text = f"För vilka x-värden gäller att f(x) {op} 0?"
            if yttre_ar_ratt:
                ratt_val = f"x < {r1} eller x > {r2}"
                alts = [
                    f"x < {r1} eller x > {r2}",
                    f"{r1} < x < {r2}",
                    f"x > {r1}",
                    f"x < {r2}"
                ]
            else:
                ratt_val = f"{r1} < x < {r2}"
                alts = [
                    f"{r1} < x < {r2}",
                    f"x < {r1} eller x > {r2}",
                    f"x < {r1}",
                    f"x > {r2}"
                ]
            random.shuffle(alts)
            lage_ord = "ovanför" if fraga_positiv else "nedanför"
            return Uppgift(
                info_text="Grafen visar funktionen y = f(x):",
                plotly_fig=fig,
                fraga=fraga_text,
                ratt_svar=ratt_val,
                alternativ=alts,
                input_typ="radio",
                svarstyp="string",
                undertext=f"Avgör var grafen ligger {lage_ord} x-axeln (y {op} 0) i förhållande till nollställena."
            )


def skapa_exp_potens_uppgift(niva: int) -> Uppgift:
    """Exponentialfunktioner, byte av tidsenhet och potensekvationer."""
    if niva == 1:
        typ = random.choice(['exp_modell', 'tolka_procent'])
        if typ == 'exp_modell':
            start = random.choice([15000, 20000, 25000, 40000, 50000])
            p_var = random.choice([4, 5, 6, 8, 12])
            ar = random.randint(3, 6)
            typ_forandring = random.choice(['okar', 'minskar'])
            if typ_forandring == 'okar':
                ff = 1 + p_var / 100
                text = f"En population på {start} individer ökar med {p_var} % per år."
                ratt_svar = round(start * (ff ** ar))
                return Uppgift(
                    info_box_text=text,
                    info_box_style="blue",
                    fraga=f"Hur många individer finns det efter {ar} år? (Avrunda till heltal)",
                    ratt_svar=float(ratt_svar),
                    input_typ="text",
                    svarstyp="float",
                    tolerans=1.0,
                    suffix="individer",
                    undertext="Använd exponentialmodellen y = C · aˣ och avrunda till närmaste heltal."
                )
            else:
                ff = 1 - p_var / 100
                text = f"Värdet på en maskin som kostar {start} kr minskar med {p_var} % per år."
                ratt_svar = round(start * (ff ** ar))
                return Uppgift(
                    info_box_text=text,
                    info_box_style="blue",
                    fraga=f"Beräkna maskinens värde efter {ar} år (avrunda till närmaste krona):",
                    ratt_svar=float(ratt_svar),
                    input_typ="text",
                    svarstyp="float",
                    tolerans=1.0,
                    suffix="kr",
                    undertext="Använd exponentialmodellen y = C · aˣ och avrunda till närmaste heltal."
                )
        else:
            start = random.choice([1200, 2500, 8000, 15000])
            procent = random.choice([3, 4, 7, 12, 15])
            okar = random.choice([True, False])
            if okar:
                ff = round(1 + procent / 100, 2)
                ratt = f"Ökar med {procent} % per år"
            else:
                ff = round(1 - procent / 100, 2)
                ratt = f"Minskar med {procent} % per år"
            ff_str = f"{ff:.2f}".replace(".", ",")
            alts = [
                f"Ökar med {procent} % per år",
                f"Minskar med {procent} % per år",
                f"Ökar med {int(round(ff * 100))} % per år",
                f"Minskar med {int(round(ff * 100))} % per år"
            ]
            random.shuffle(alts)
            return Uppgift(
                info_box_text=f"Värdet y (i kr) på en aktieportfölj efter x år beskrivs av modellen y = {start} · {ff_str}ˣ.",
                info_box_style="blue",
                fraga="Hur förändras portföljens värde varje år?",
                ratt_svar=ratt,
                alternativ=alts,
                input_typ="radio",
                svarstyp="string",
                undertext="Studera förändringsfaktorn i modellen och jämför den med 1."
            )
    else:
        typ = random.choice([
            'potens_koeff',
            'potens_brak_exp',
            'baklanges_startvarde',
            'forandring_ur_formel',
            'byte_tidsenhet'
        ])
        if typ == 'baklanges_startvarde':
            start = random.choice([2000, 4000, 5000, 8000, 10000])
            p_var = random.choice([5, 10, 20])
            ar = random.randint(2, 4)
            okar = random.choice([True, False])
            ff = (1 + p_var / 100) if okar else (1 - p_var / 100)
            slut = round(start * (ff ** ar), 2)
            slut_str = _formatera_tal_sv(slut)
            verb = "ökat" if okar else "minskat"
            return Uppgift(
                info_box_text=f"Värdet på en fond har {verb} med {p_var} % per år i {ar} år. Idag är fonden värd {slut_str} kr.",
                info_box_style="blue",
                fraga=f"Hur mycket var fonden värd från början (för {ar} år sedan)?",
                ratt_svar=float(start),
                input_typ="text",
                svarstyp="float",
                tolerans=1.0,
                suffix="kr",
                undertext="Ställ upp en ekvation med hjälp av förändringsfaktorn."
            )
        elif typ == 'potens_koeff':
            a = random.choice([2, 3, 4, 5])
            exp = random.choice([3, 4])
            x_sol = random.randint(2, 5)
            hl = a * (x_sol ** exp)
            fraga_txt = "Ange det positiva värdet på x:" if exp % 2 == 0 else "Ange värdet på x:"
            return Uppgift(
                info_text="Lös potensekvationen:",
                latex_text=f"{a}x^{{{exp}}} = {hl}",
                fraga=fraga_txt,
                ratt_svar=x_sol,
                input_typ="text",
                svarstyp="int",
                undertext="Isolera potensen innan du löser ekvationen."
            )
        elif typ == 'forandring_ur_formel':
            start = random.choice([500, 1200, 3500, 8000])
            procent = random.choice([6, 8, 12, 15, 25])
            okar = random.choice([True, False])
            if okar:
                ff = round(1 + procent / 100, 2)
                verb = "ökar"
            else:
                ff = round(1 - procent / 100, 2)
                verb = "minskar"
            ff_str = f"{ff:.2f}".replace(".", ",")
            return Uppgift(
                info_box_text=f"En storhet beskrivs av exponentialfunktionen y = {start} · {ff_str}ˣ, där x är tiden i år.",
                info_box_style="blue",
                fraga=f"Med hur många procent {verb} storheten varje år? (Ange ett positivt tal)",
                ratt_svar=float(procent),
                input_typ="text",
                svarstyp="float",
                tolerans=0.1,
                suffix="%",
                undertext="Jämför förändringsfaktorn i modellen med 1."
            )
        elif typ == 'byte_tidsenhet':
            # Förändring per månad -> förändringsfaktor per år (12 månader)
            procent = random.choice([2, 3, 4, 5, 8, 10])
            minskar = random.choice([True, False])
            ff_manad = (1 - procent / 100) if minskar else (1 + procent / 100)
            ff_ar = round(ff_manad ** 12, 2)
            verb = "minskar" if minskar else "ökar"
            return Uppgift(
                info_box_text=f"En storhet {verb} med {procent} % varje månad.",
                info_box_style="blue",
                fraga="Bestäm förändringsfaktorn per år (avrunda till två decimaler):",
                ratt_svar=ff_ar,
                input_typ="text",
                svarstyp="float",
                tolerans=0.02,
                undertext="Bestäm först förändringsfaktorn per månad och upphöj den till antalet månader på ett år."
            )
        else:
            namnare = random.choice([2, 3])
            bas = random.randint(2, 5)
            hl = bas
            x_sol = bas ** namnare
            return Uppgift(
                info_text="Lös potensekvationen:",
                latex_text=rf"x^{{\frac{{1}}{{{namnare}}}}} = {hl}",
                fraga="Ange värdet på x:",
                ratt_svar=x_sol,
                input_typ="text",
                svarstyp="int",
                undertext="Använd potenslagarna för att få x ensamt."
            )
