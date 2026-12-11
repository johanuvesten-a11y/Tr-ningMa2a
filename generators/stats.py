import random
import numpy as np
import plotly.graph_objects as go
from models import Uppgift


def skapa_normalfordelning_uppgift(niva: int) -> Uppgift:
    """Normalfördelning enligt Skolverkets formelblad (34,1 % | 13,6 % | 2,3 %)."""
    scenarier = [
        {"namn": "längden på vuxna män", "enhet": "cm", "mu": random.choice([175, 180]), "sigma": random.choice([5, 10])},
        {"namn": "vikten på nyfödda bebisar", "enhet": "g", "mu": random.choice([3500, 3600]), "sigma": random.choice([400, 500])},
        {"namn": "livslängden för en glödlampa", "enhet": "timmar", "mu": random.choice([1000, 1200]), "sigma": random.choice([100, 200])},
        {"namn": "resultatet på ett prov", "enhet": "poäng", "mu": random.choice([50, 60]), "sigma": random.choice([5, 10])}
    ]
    sc = random.choice(scenarier)
    mu, sigma = sc["mu"], sc["sigma"]

    if niva == 1:
        fraga_typ = random.choice(['mellersta_68', 'mellersta_95', 'halva_68', 'svans_2sigma', 'jamfor_kurvor'])
        if fraga_typ == 'jamfor_kurvor':
            aspekt = random.choice(['mu', 'sigma'])
            soker_storst = random.choice([True, False])
            if aspekt == 'mu':
                mu_a, sig_a = 40, 8
                mu_b, sig_b = 60, 8
                if random.choice([True, False]):
                    mu_a, mu_b = mu_b, mu_a
                if soker_storst:
                    ratt = "Kurva A" if mu_a > mu_b else "Kurva B"
                    fraga = "Vilken normalfördelning har störst medelvärde (μ)?"
                else:
                    ratt = "Kurva A" if mu_a < mu_b else "Kurva B"
                    fraga = "Vilken normalfördelning har minst medelvärde (μ)?"
                tips = "Fundera på var längs x-axeln medelvärdet (μ) avläses."
            else:
                mu_a, sig_a = 50, 5
                mu_b, sig_b = 50, 12
                if random.choice([True, False]):
                    sig_a, sig_b = sig_b, sig_a
                if soker_storst:
                    ratt = "Kurva A" if sig_a > sig_b else "Kurva B"
                    fraga = "Vilken normalfördelning har störst standardavvikelse (σ)?"
                else:
                    ratt = "Kurva A" if sig_a < sig_b else "Kurva B"
                    fraga = "Vilken normalfördelning har minst standardavvikelse (σ)?"
                tips = "Standardavvikelsen (σ) är ett spridningsmått."

            x_vals = np.linspace(10, 90, 400)
            y_a = (1 / (sig_a * np.sqrt(2 * np.pi))) * np.exp(-0.5 * ((x_vals - mu_a) / sig_a) ** 2)
            y_b = (1 / (sig_b * np.sqrt(2 * np.pi))) * np.exp(-0.5 * ((x_vals - mu_b) / sig_b) ** 2)
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=x_vals, y=y_a, mode='lines', name='Kurva A', line=dict(color='#0056b3', width=3), hoverinfo='skip'))
            fig.add_trace(go.Scatter(x=x_vals, y=y_b, mode='lines', name='Kurva B', line=dict(color='#8B008B', width=3, dash='dash'), hoverinfo='skip'))
            fig.update_layout(
                xaxis=dict(showgrid=True, gridcolor='#e0e0e0', dtick=10, fixedrange=True),
                yaxis=dict(showticklabels=False, fixedrange=True),
                height=300, margin=dict(l=20, r=20, t=30, b=20), plot_bgcolor='white', hovermode=False,
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )
            return Uppgift(
                info_text="Jämför de två normalfördelningskurvorna i diagrammet:",
                plotly_fig=fig,
                fraga=fraga,
                ratt_svar=ratt,
                alternativ=["Kurva A", "Kurva B"],
                input_typ="radio",
                svarstyp="string",
                undertext=tips
            )
        if fraga_typ == 'mellersta_68':
            v_low, v_high = mu - sigma, mu + sigma
            ratt_svar = 68.2
            fraga = f"Hur stor andel (i %) av {sc['namn']} förväntas ligga mellan {v_low} {sc['enhet']} och {v_high} {sc['enhet']}?"
            sub_text = "Avgör hur många standardavvikelser intervallet sträcker sig och ta hjälp av formelbladet."
            fill_range = (v_low, v_high)
        elif fraga_typ == 'mellersta_95':
            v_low, v_high = mu - 2 * sigma, mu + 2 * sigma
            ratt_svar = 95.4
            fraga = f"Hur stor andel (i %) av {sc['namn']} förväntas ligga mellan {v_low} {sc['enhet']} och {v_high} {sc['enhet']}?"
            sub_text = "Avgör hur många standardavvikelser från medelvärdet intervallet omfattar och se formelbladet."
            fill_range = (v_low, v_high)
        elif fraga_typ == 'halva_68':
            if random.choice(['over', 'under']) == 'over':
                v_low, v_high = mu, mu + sigma
            else:
                v_low, v_high = mu - sigma, mu
            ratt_svar = 34.1
            fraga = f"Hur stor andel (i %) av {sc['namn']} förväntas ligga mellan {v_low} {sc['enhet']} och {v_high} {sc['enhet']}?"
            sub_text = "Läs av motsvarande delområde direkt i normalfördelningskurvan på formelbladet."
            fill_range = (v_low, v_high)
        else:  # svans_2sigma
            if random.choice(['over', 'under']) == 'over':
                v_high = mu + 2 * sigma
                fraga = f"Hur stor andel (i %) av {sc['namn']} förväntas vara större än {v_high} {sc['enhet']}?"
                fill_range = (v_high, mu + 4 * sigma)
            else:
                v_low = mu - 2 * sigma
                fraga = f"Hur stor andel (i %) av {sc['namn']} förväntas vara mindre än {v_low} {sc['enhet']}?"
                fill_range = (mu - 4 * sigma, v_low)
            ratt_svar = 2.3
            sub_text = "Ta hjälp av normalfördelningskurvan på formelbladet."
    else:  # Nivå 2
        fraga_typ = random.choice([
            'kumulativ_1sigma',       # 84,1 %
            'svans_1sigma',           # 15,9 %
            'mellan_1_och_2_sigma',   # 13,6 %
            'halva_95',               # 47,7 %
            'kumulativ_2sigma',       # 97,7 %
            'asymmetrisk_81_8',       # 81,8 %
            'antal_observationer',
            'baklanges_mu_sigma',
            'baklanges_ensidig',
            'gransvarde_andel'
        ])
        if fraga_typ == 'baklanges_mu_sigma':
            typ_int = random.choice([1, 2])
            v_low = mu - typ_int * sigma
            v_high = mu + typ_int * sigma
            pct_str = "68,2 %" if typ_int == 1 else "95,4 %"
            return Uppgift(
                info_box_text=f"I en normalfördelad undersökning av {sc['namn']} ligger {pct_str} av värdena i intervallet från {v_low} {sc['enhet']} till {v_high} {sc['enhet']}.",
                info_box_style="purple",
                fraga=f"Bestäm medelvärdet (μ) och standardavvikelsen (σ) i {sc['enhet']}:",
                ratt_svar=[float(mu), float(sigma)],
                input_typ="flera_text",
                svarstyp="ordered_float",
                flera_labels=[f"Medelvärde μ ({sc['enhet']}) =", f"Standardavvikelse σ ({sc['enhet']}) ="],
                undertext="Utgå från normalfördelningskurvans symmetri och formelbladets procentsatser."
            )
        elif fraga_typ == 'baklanges_ensidig':
            pct_str, riktning, steg = random.choice([
                ("2,3 %", "större än", 2),
                ("15,9 %", "större än", 1),
                ("2,3 %", "mindre än", -2),
                ("15,9 %", "mindre än", -1),
            ])
            grans = mu + steg * sigma
            return Uppgift(
                info_box_text=f"I en normalfördelning av {sc['namn']} är standardavvikelsen σ = {sigma} {sc['enhet']}. Det visar sig att {pct_str} av värdena är {riktning} {grans} {sc['enhet']}.",
                info_box_style="purple",
                fraga=f"Bestäm medelvärdet μ (i {sc['enhet']}):",
                ratt_svar=mu,
                input_typ="text",
                svarstyp="int",
                suffix=sc['enhet'],
                undertext="Avgör med hjälp av formelbladet hur många standardavvikelser från μ gränsvärdet ligger."
            )
        elif fraga_typ == 'gransvarde_andel':
            pct_str, riktning, steg = random.choice([
                ("15,9 %", "större än", 1),
                ("2,3 %", "större än", 2),
                ("15,9 %", "mindre än", -1),
                ("2,3 %", "mindre än", -2),
            ])
            grans = mu + steg * sigma
            return Uppgift(
                info_box_text=f"En storhet ({sc['namn']}) är normalfördelad med medelvärde μ = {mu} {sc['enhet']} och standardavvikelse σ = {sigma} {sc['enhet']}.",
                info_box_style="purple",
                fraga=f"Ungefär {pct_str} av värdena förväntas vara {riktning} en viss gräns. Vilken är denna gräns (i {sc['enhet']})?",
                ratt_svar=grans,
                input_typ="text",
                svarstyp="int",
                suffix=sc['enhet'],
                undertext="Avgör hur många standardavvikelser från μ som procentsatsen motsvarar."
            )
        if fraga_typ == 'kumulativ_1sigma':
            ratt_svar = 84.1
            if random.choice(['mindre', 'storre']) == 'mindre':
                grans = mu + sigma
                fraga = f"Hur stor andel (i %) av {sc['namn']} förväntas vara MINDRE än {grans} {sc['enhet']}?"
                fill_range = (mu - 4 * sigma, grans)
            else:
                grans = mu - sigma
                fraga = f"Hur stor andel (i %) av {sc['namn']} förväntas vara STÖRRE än {grans} {sc['enhet']}?"
                fill_range = (grans, mu + 4 * sigma)
            sub_text = "Utnyttja att 50 % ligger på ena sidan om medelvärdet μ och lägg till delområdet från formelbladet."
        elif fraga_typ == 'svans_1sigma':
            ratt_svar = 15.9
            if random.choice(['storre', 'mindre']) == 'storre':
                grans = mu + sigma
                fraga = f"Hur stor andel (i %) av {sc['namn']} förväntas vara STÖRRE än {grans} {sc['enhet']}?"
                fill_range = (grans, mu + 4 * sigma)
            else:
                grans = mu - sigma
                fraga = f"Hur stor andel (i %) av {sc['namn']} förväntas vara MINDRE än {grans} {sc['enhet']}?"
                fill_range = (mu - 4 * sigma, grans)
            sub_text = "Summera de två yttersta delområdena på formelbladet (eller räkna 50 % minus 34,1 %)."
        elif fraga_typ == 'mellan_1_och_2_sigma':
            ratt_svar = 13.6
            if random.choice(['over', 'under']) == 'over':
                v_low, v_high = mu + sigma, mu + 2 * sigma
            else:
                v_low, v_high = mu - 2 * sigma, mu - sigma
            fraga = f"Hur stor andel (i %) av {sc['namn']} förväntas ligga i intervallet från {v_low} {sc['enhet']} till {v_high} {sc['enhet']}?"
            sub_text = "Bestäm hur många standardavvikelser från medelvärdet gränserna ligger och läs av på formelbladet."
            fill_range = (v_low, v_high)
        elif fraga_typ == 'halva_95':
            ratt_svar = 47.7
            if random.choice(['over', 'under']) == 'over':
                v_low, v_high = mu, mu + 2 * sigma
            else:
                v_low, v_high = mu - 2 * sigma, mu
            fraga = f"Hur stor andel (i %) av {sc['namn']} förväntas ligga mellan {v_low} {sc['enhet']} och {v_high} {sc['enhet']}?"
            sub_text = "Summera de två delområdena mellan medelvärdet μ och gränsen på formelbladet."
            fill_range = (v_low, v_high)
        elif fraga_typ == 'kumulativ_2sigma':
            ratt_svar = 97.7
            if random.choice(['mindre', 'storre']) == 'mindre':
                grans = mu + 2 * sigma
                fraga = f"Hur stor andel (i %) av {sc['namn']} förväntas vara MINDRE än {grans} {sc['enhet']}?"
                fill_range = (mu - 4 * sigma, grans)
            else:
                grans = mu - 2 * sigma
                fraga = f"Hur stor andel (i %) av {sc['namn']} förväntas vara STÖRRE än {grans} {sc['enhet']}?"
                fill_range = (grans, mu + 4 * sigma)
            sub_text = "Utnyttja att kurvan är symmetrisk kring medelvärdet μ och läs av delområdena på formelbladet."
        elif fraga_typ == 'asymmetrisk_81_8':
            ratt_svar = 81.8
            if random.choice(['m1_p2', 'm2_p1']) == 'm1_p2':
                v_low, v_high = mu - sigma, mu + 2 * sigma
            else:
                v_low, v_high = mu - 2 * sigma, mu + sigma
            fraga = f"Hur stor andel (i %) av {sc['namn']} förväntas ligga mellan {v_low} {sc['enhet']} och {v_high} {sc['enhet']}?"
            sub_text = "Dela upp intervallet vid medelvärdet μ och läs av delområdena på formelbladet."
            fill_range = (v_low, v_high)
        else:  # antal_observationer
            n_tot = random.choice([1000, 2000, 3000, 5000])
            antal_fall = random.choice([
                (f"ha ett värde större än {mu + 2 * sigma} {sc['enhet']}", 2.3, (mu + 2 * sigma, mu + 4 * sigma)),
                (f"ha ett värde större än {mu + sigma} {sc['enhet']}", 15.9, (mu + sigma, mu + 4 * sigma)),
                (f"ha ett värde mindre än {mu + sigma} {sc['enhet']}", 84.1, (mu - 4 * sigma, mu + sigma)),
                (f"ligga mellan {mu + sigma} {sc['enhet']} och {mu + 2 * sigma} {sc['enhet']}", 13.6, (mu + sigma, mu + 2 * sigma))
            ])
            villkor_text, pct, fill_range = antal_fall
            ratt_svar = int(round(n_tot * (pct / 100.0)))
            fraga = (
                f"I en undersökning ingår {n_tot} observationer av {sc['namn']}. "
                f"Hur många observationer förväntas {villkor_text}?"
            )
            sub_text = "Bestäm först hur många procent som ligger i det markerade området med hjälp av formelbladet."

    x_vals = np.linspace(mu - 4 * sigma, mu + 4 * sigma, 300)
    y_vals = (1 / (sigma * np.sqrt(2 * np.pi))) * np.exp(-0.5 * ((x_vals - mu) / sigma) ** 2)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=x_vals, y=y_vals, mode='lines', line=dict(color='purple', width=2), hoverinfo='skip'))
    if fill_range:
        x_fill = np.linspace(fill_range[0], fill_range[1], 100)
        y_fill = (1 / (sigma * np.sqrt(2 * np.pi))) * np.exp(-0.5 * ((x_fill - mu) / sigma) ** 2)
        fig.add_trace(go.Scatter(
            x=np.concatenate([[fill_range[0]], x_fill, [fill_range[1]]]),
            y=np.concatenate([[0], y_fill, [0]]),
            fill='toself', fillcolor='rgba(139, 0, 139, 0.3)',
            line=dict(color='rgba(255,255,255,0)'), hoverinfo='skip'
        ))
    fig.update_layout(
        xaxis=dict(
            tickmode='array',
            tickvals=[mu - 2 * sigma, mu - sigma, mu, mu + sigma, mu + 2 * sigma],
            ticktext=[f"{mu - 2 * sigma}", f"{mu - sigma}", f"μ={mu}", f"{mu + sigma}", f"{mu + 2 * sigma}"],
            fixedrange=True,
        ),
        yaxis=dict(showticklabels=False, fixedrange=True),
        height=300, margin=dict(l=20, r=20, t=20, b=20), plot_bgcolor='white', showlegend=False, hovermode=False
    )
    info_box = f"Medelvärde (μ) = {mu} {sc['enhet']}<br>Standardavvikelse (σ) = {sigma} {sc['enhet']}"
    ar_procent = isinstance(ratt_svar, float)
    return Uppgift(
        info_box_text=info_box,
        info_box_style="purple",
        plotly_fig=fig,
        fraga=fraga,
        ratt_svar=ratt_svar,
        input_typ="text",
        svarstyp="float" if ar_procent else "int",
        tolerans=0.15 if ar_procent else 0.02,
        suffix="%" if ar_procent else "st",
        undertext=sub_text
    )


def _skapa_laddiagram_figur(min_v: int, q1: int, median: int, q3: int, max_v: int) -> go.Figure:
    """Skapar ett liggande låddiagram med tydliga delstreck (minor ticks) och utan hover-fusk."""
    fig = go.Figure()
    fig.add_trace(go.Box(
        q1=[q1],
        median=[median],
        q3=[q3],
        lowerfence=[min_v],
        upperfence=[max_v],
        orientation='h',
        hoverinfo='skip',
        fillcolor='lightpink',
        line=dict(color='purple', width=2)
    ))
    x_min = max(0, min_v - 3)
    x_max = max_v + 3
    fig.update_layout(
        xaxis=dict(
            range=[x_min, x_max],
            showgrid=True,
            gridcolor='#d8d8d8',
            zeroline=False,
            dtick=5,
            minor=dict(dtick=1, ticklen=5, showgrid=True, gridcolor='#f0f0f0'),
            fixedrange=True,
        ),
        yaxis=dict(showticklabels=False, fixedrange=True),
        height=230,
        margin=dict(l=20, r=20, t=20, b=35),
        plot_bgcolor='white',
        showlegend=False,
        hovermode=False
    )
    return fig


def skapa_laddiagram_uppgift(niva: int) -> Uppgift:
    """Låddiagram (Boxplots), kvartiler, kvartilavstånd, variationsbredd och spridningsmått."""
    q1 = random.randint(14, 24)
    median = q1 + random.randint(4, 9)
    q3 = median + random.randint(4, 9)
    min_v = q1 - random.randint(4, 9)
    max_v = q3 + random.randint(4, 9)

    if niva == 1:
        fig = _skapa_laddiagram_figur(min_v, q1, median, q3, max_v)
        typ = random.choice(['median', 'kvartilavstand', 'variationsbredd', 'avlas_kvartil'])
        if typ == 'median':
            return Uppgift(
                info_text="Studera låddiagrammet nedan:",
                plotly_fig=fig,
                fraga="Vilket värde har medianen?",
                ratt_svar=median,
                input_typ="text",
                svarstyp="int",
                undertext="Medianen motsvaras av det lodräta strecket inuti lådan."
            )
        elif typ == 'kvartilavstand':
            return Uppgift(
                info_text="Studera låddiagrammet nedan:",
                plotly_fig=fig,
                fraga="Bestäm kvartilavståndet (IQR):",
                ratt_svar=q3 - q1,
                input_typ="text",
                svarstyp="int",
                undertext="Kvartilavståndet är lådans bredd (Q₃ − Q₁)."
            )
        elif typ == 'variationsbredd':
            return Uppgift(
                info_text="Studera låddiagrammet nedan:",
                plotly_fig=fig,
                fraga="Bestäm variationsbredden:",
                ratt_svar=max_v - min_v,
                input_typ="text",
                svarstyp="int",
                undertext="Variationsbredden är skillnaden mellan det största och det minsta värdet."
            )
        else:
            if random.choice(['q1', 'q3']) == 'q1':
                return Uppgift(
                    info_text="Studera låddiagrammet nedan:",
                    plotly_fig=fig,
                    fraga="Vilket värde har den nedre kvartilen (Q₁)?",
                    ratt_svar=q1,
                    input_typ="text",
                    svarstyp="int",
                    undertext="Den nedre kvartilen (Q₁) avläses vid lådans vänstra kant."
                )
            else:
                return Uppgift(
                    info_text="Studera låddiagrammet nedan:",
                    plotly_fig=fig,
                    fraga="Vilket värde har den övre kvartilen (Q₃)?",
                    ratt_svar=q3,
                    input_typ="text",
                    svarstyp="int",
                    undertext="Den övre kvartilen (Q₃) avläses vid lådans högra kant."
                )
    else:  # Nivå 2
        typ = random.choice([
            'jamfor_laddiagram',
            'andel_antal_kvartil',
            'talmangd_kvartiler',
            'talmangd_jamnt',
            'paverkan_matt'
        ])
        if typ == 'jamfor_laddiagram':
            aspekt = random.choice(['median', 'iqr', 'variationsbredd'])
            # Grupp A
            q1_a = random.randint(18, 24)
            med_a = q1_a + random.randint(4, 6)
            q3_a = med_a + random.randint(4, 6)
            min_a = q1_a - random.randint(6, 9)
            max_a = q3_a + random.randint(6, 9)

            # Grupp B konstrueras så att IQR och variationsbredd inte pekar på samma grupp
            if aspekt == 'median':
                shift = random.choice([-6, 6])
                q1_b = q1_a + shift
                med_b = med_a + shift
                q3_b = q3_a + shift
                min_b = min_a + shift
                max_b = max_a + shift
                ratt = "Grupp B" if med_b > med_a else "Grupp A"
                fraga = "Vilken grupp har störst median?"
                tips = "Jämför placeringen av mittstrecket i de två lådorna."
            elif aspekt == 'iqr':
                q1_b = q1_a - 3
                med_b = med_a
                q3_b = q3_a + 3
                min_b = q1_b - 2
                max_b = q3_b + 2
                if random.choice([True, False]):
                    min_a, q1_a, med_a, q3_a, max_a, min_b, q1_b, med_b, q3_b, max_b = (
                        min_b, q1_b, med_b, q3_b, max_b, min_a, q1_a, med_a, q3_a, max_a
                    )
                ratt = "Grupp A" if (q3_a - q1_a) > (q3_b - q1_b) else "Grupp B"
                fraga = "Vilken grupp har störst kvartilavstånd (IQR)?"
                tips = "Kvartilavståndet (Q₃ − Q₁) motsvarar själva lådans längd."
            else:
                q1_b = q1_a + 2
                med_b = med_a
                q3_b = q3_a - 2
                min_b = min_a - 4
                max_b = max_a + 4
                if random.choice([True, False]):
                    min_a, q1_a, med_a, q3_a, max_a, min_b, q1_b, med_b, q3_b, max_b = (
                        min_b, q1_b, med_b, q3_b, max_b, min_a, q1_a, med_a, q3_a, max_a
                    )
                ratt = "Grupp A" if (max_a - min_a) > (max_b - min_b) else "Grupp B"
                fraga = "Vilken grupp har störst variationsbredd?"
                tips = "Variationsbredden är hela avståndet från minsta till största värde."

            fig = go.Figure()
            fig.add_trace(go.Box(
                y=["Grupp B"],
                q1=[q1_b], median=[med_b], q3=[q3_b],
                lowerfence=[min_b], upperfence=[max_b],
                orientation='h', hoverinfo='skip',
                fillcolor='rgba(139, 0, 139, 0.25)', line=dict(color='#8B008B', width=2)
            ))
            fig.add_trace(go.Box(
                y=["Grupp A"],
                q1=[q1_a], median=[med_a], q3=[q3_a],
                lowerfence=[min_a], upperfence=[max_a],
                orientation='h', hoverinfo='skip',
                fillcolor='rgba(0, 86, 179, 0.25)', line=dict(color='#0056b3', width=2)
            ))
            x_min = max(0, min(min_a, min_b) - 3)
            x_max = max(max_a, max_b) + 3
            fig.update_layout(
                xaxis=dict(
                    range=[x_min, x_max],
                    showgrid=True,
                    gridcolor='#d8d8d8',
                    zeroline=False,
                    dtick=5,
                    minor=dict(dtick=1, ticklen=5, showgrid=True, gridcolor='#f0f0f0'),
                    fixedrange=True,
                ),
                yaxis=dict(tickfont=dict(size=14, color='black'), fixedrange=True),
                height=280,
                margin=dict(l=20, r=20, t=20, b=35),
                plot_bgcolor='white',
                showlegend=False,
                hovermode=False
            )
            return Uppgift(
                info_text="Jämför de två låddiagrammen för Grupp A och Grupp B:",
                plotly_fig=fig,
                fraga=fraga,
                ratt_svar=ratt,
                alternativ=["Grupp A", "Grupp B"],
                input_typ="radio",
                svarstyp="string",
                undertext=tips
            )
        elif typ == 'andel_antal_kvartil':
            fig = _skapa_laddiagram_figur(min_v, q1, median, q3, max_v)
            n_tot = random.choice([80, 120, 160, 200])
            fall = random.choice([
                (f"ett värde större än {q3}", 0.25),
                (f"ett värde mindre än {q1}", 0.25),
                (f"ett värde mellan {q1} och {q3}", 0.50),
                (f"ett värde större än {median}", 0.50),
                (f"ett värde mindre än {q3}", 0.75),
                (f"ett värde större än {q1}", 0.75),
            ])
            villkor_txt, andel = fall
            ratt = int(round(n_tot * andel))
            return Uppgift(
                info_text=f"Låddiagrammet sammanfattar en undersökning med totalt {n_tot} mätvärden (inga värden sammanfaller med kvartilgränserna):",
                plotly_fig=fig,
                fraga=f"Ungefär hur många av de {n_tot} mätvärdena har {villkor_txt}?",
                ratt_svar=ratt,
                input_typ="text",
                svarstyp="int",
                suffix="st",
                undertext="Varje delintervall i ett låddiagram motsvarar 25 % av observationerna."
            )
        elif typ == 'talmangd_kvartiler':
            n_tal = random.choice([7, 11])
            start = random.randint(8, 18)
            sorterade = [start]
            for _ in range(n_tal - 1):
                sorterade.append(sorterade[-1] + random.randint(1, 4))
            if n_tal == 7:
                q1_val, med_val, q3_val = sorterade[1], sorterade[3], sorterade[5]
            else:
                q1_val, med_val, q3_val = sorterade[2], sorterade[5], sorterade[8]
            blandade = sorterade[:]
            while blandade == sorterade:
                random.shuffle(blandade)
            tal_str = ", ".join(str(x) for x in blandade)
            if random.choice(['alla_tre', 'iqr']) == 'alla_tre':
                return Uppgift(
                    info_box_text=f"Mätvärden: {tal_str}",
                    info_box_style="pink",
                    fraga="Bestäm nedre kvartil (Q₁), median och övre kvartil (Q₃) för datamängden:",
                    ratt_svar=[float(q1_val), float(med_val), float(q3_val)],
                    input_typ="flera_text",
                    svarstyp="ordered_float",
                    flera_labels=["Nedre kvartil (Q₁) =", "Median =", "Övre kvartil (Q₃) ="],
                    undertext="Börja med att storleksordna talen från minst till störst."
                )
            else:
                return Uppgift(
                    info_box_text=f"Mätvärden: {tal_str}",
                    info_box_style="pink",
                    fraga="Beräkna kvartilavståndet (IQR) för datamängden:",
                    ratt_svar=q3_val - q1_val,
                    input_typ="text",
                    svarstyp="int",
                    undertext="Storleksordna talen, bestäm Q₁ och Q₃ och beräkna Q₃ − Q₁."
                )
        elif typ == 'talmangd_jamnt':
            # 8 sorterade tal med varierande steg där paren (1,2), (3,4) och (5,6) har jämnt avstånd -> heltal
            start = random.randint(8, 18)
            steg_lista = [
                random.randint(1, 4),
                random.choice([2, 4]),
                random.randint(1, 4),
                random.choice([2, 4, 6]),
                random.randint(1, 4),
                random.choice([2, 4]),
                random.randint(1, 4),
            ]
            s = [start]
            for st in steg_lista:
                s.append(s[-1] + st)
            q1_val = (s[1] + s[2]) // 2
            med_val = (s[3] + s[4]) // 2
            q3_val = (s[5] + s[6]) // 2
            blandade = s[:]
            while blandade == s:
                random.shuffle(blandade)
            tal_str = ", ".join(str(x) for x in blandade)
            if random.choice(['median', 'iqr']) == 'median':
                return Uppgift(
                    info_box_text=f"Datamängd (8 värden): {tal_str}",
                    info_box_style="pink",
                    fraga="Bestäm medianen för datamängden:",
                    ratt_svar=med_val,
                    input_typ="text",
                    svarstyp="int",
                    undertext="Storleksordna först värdena. Vid ett jämnt antal värden är medianen medelvärdet av de två mittersta."
                )
            else:
                return Uppgift(
                    info_box_text=f"Datamängd (8 värden): {tal_str}",
                    info_box_style="pink",
                    fraga="Beräkna kvartilavståndet (IQR) för datamängden:",
                    ratt_svar=q3_val - q1_val,
                    input_typ="text",
                    svarstyp="int",
                    undertext="Storleksordna värdena, dela upp i nedre och övre halva (4 tal i varje) och bestäm Q₁ och Q₃."
                )
        else:  # paverkan_matt
            if random.choice(['addition_konstant', 'extremvarde']) == 'addition_konstant':
                delta = random.choice([5, 10, 15])
                ratt = "Endast medianen ändras (variationsbredden är oförändrad)"
                alts = [
                    "Endast medianen ändras (variationsbredden är oförändrad)",
                    "Endast variationsbredden ändras (medianen är oförändrad)",
                    f"Både medianen och variationsbredden ökar med {delta}",
                    "Varken medianen eller variationsbredden ändras"
                ]
                random.shuffle(alts)
                return Uppgift(
                    info_box_text=f"Varje värde i en datamängd ökas med {delta}.",
                    info_box_style="pink",
                    fraga="Hur påverkas medianen och variationsbredden?",
                    ratt_svar=ratt,
                    alternativ=alts,
                    input_typ="radio",
                    svarstyp="string",
                    undertext="Testa gärna med ett litet eget exempel (t.ex. 2, 4, 9) och lägg till talet på varje värde."
                )
            else:
                ratt = "Variationsbredden ändras, men medianen är oförändrad"
                alts = [
                    "Variationsbredden ändras, men medianen är oförändrad",
                    "Medianen ändras, men variationsbredden är oförändrad",
                    "Både medianen och variationsbredden ändras mycket",
                    "Varken medianen eller variationsbredden ändras"
                ]
                random.shuffle(alts)
                return Uppgift(
                    info_box_text="Det största värdet i en datamängd byts ut mot ett betydligt större värde.",
                    info_box_style="pink",
                    fraga="Hur påverkas medianen och variationsbredden?",
                    ratt_svar=ratt,
                    alternativ=alts,
                    input_typ="radio",
                    svarstyp="string",
                    undertext="Fundera på vilka värden i datamängden som används när median respektive variationsbredd beräknas."
                )
