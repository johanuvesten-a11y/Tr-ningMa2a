import math
import random
import numpy as np
import plotly.graph_objects as go
from models import Uppgift

TRIPPLER = [(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17), (9, 12, 15), (12, 16, 20)]

# Kedjade tripplar: (a1, b1, c1, b2, c2) där a1² + b1² = c1² och c1² + b2² = c2²
KEDJADE_TRIPPLER = [
    (3, 4, 5, 12, 13),
    (4, 3, 5, 12, 13),
    (6, 8, 10, 24, 26),
    (8, 6, 10, 24, 26),
    (9, 12, 15, 8, 17),
    (12, 9, 15, 8, 17),
    (9, 12, 15, 20, 25),
    (12, 9, 15, 20, 25),
]


def _rita_ratvinklig_triangel(a_vis: float, b_vis: float, lbl_botten: str, lbl_hojd: str, lbl_hyp: str) -> go.Figure:
    """Hjälpfunktion som ritar en rätvinklig triangel med valfria algebraiska eller numeriska etiketter."""
    skala = max(a_vis, b_vis)
    hyp = math.hypot(a_vis, b_vis)
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=[0, b_vis, 0, 0], y=[0, 0, a_vis, 0],
        mode='lines', line=dict(color='#0056b3', width=3),
        fill='toself', fillcolor='rgba(0, 86, 179, 0.08)', hoverinfo='skip'
    ))
    s = min(a_vis, b_vis) * 0.14
    fig.add_trace(go.Scatter(
        x=[0, s, s], y=[s, s, 0],
        mode='lines', line=dict(color='black', width=1.5), hoverinfo='skip'
    ))
    # Utåtriktad normal till hypotenusan (0, a_vis) -> (b_vis, 0)
    nx, ny = a_vis / hyp, b_vis / hyp
    hyp_x = b_vis / 2 + skala * 0.13 * nx
    hyp_y = a_vis / 2 + skala * 0.13 * ny

    fig.add_annotation(x=b_vis / 2, y=-skala * 0.10, text=lbl_botten, showarrow=False, font=dict(size=14, color='black'))
    fig.add_annotation(x=-skala * 0.06, y=a_vis / 2, text=lbl_hojd, xanchor='right', showarrow=False, font=dict(size=14, color='black'))
    fig.add_annotation(x=hyp_x, y=hyp_y, text=lbl_hyp, showarrow=False, font=dict(size=14, color='#d9534f'))
    fig.update_layout(
        xaxis=dict(range=[-skala * 0.38, max(b_vis, hyp_x) + skala * 0.25], visible=False),
        yaxis=dict(range=[-skala * 0.22, max(a_vis, hyp_y) + skala * 0.15], scaleanchor="x", scaleratio=1, visible=False),
        height=300, margin=dict(l=10, r=10, t=10, b=10),
        plot_bgcolor='white', showlegend=False, hovermode=False
    )
    return fig


def skapa_geometri_uppgift(niva: int) -> Uppgift:
    """Pythagoras sats, koordinatgeometri, likformighet, vinklar och cirkelavstånd."""
    if niva == 1:
        typ = random.choice([
            'pythagoras_alg_andragrad',
            'pythagoras_alg_linjar',
            'pythagoras_rektangel_area',
            'avstand',
            'mittpunkt'
        ])
        if typ == 'pythagoras_alg_andragrad':
            # Kateterna är x och (x + d), hypotenusan är c -> andragradsekvation x² + (x + d)² = c²
            a, b, c = random.choice(TRIPPLER)
            d = b - a
            if random.choice([True, False]):
                fig = _rita_ratvinklig_triangel(a, b, f"(x + {d}) cm", "x cm", f"{c} cm")
            else:
                fig = _rita_ratvinklig_triangel(b, a, "x cm", f"(x + {d}) cm", f"{c} cm")
            return Uppgift(
                info_text="Studera den rätvinkliga triangeln där sidlängderna anges i cm:",
                plotly_fig=fig,
                fraga="Ställ upp en ekvation med Pythagoras sats och bestäm x (i cm):",
                ratt_svar=a,
                input_typ="text",
                svarstyp="int",
                suffix="cm",
                undertext="Använd Pythagoras sats och första kvadreringsregeln. Tänk på att x > 0."
            )
        elif typ == 'pythagoras_alg_linjar':
            # Ena kateten är a, andra kateten är x, hypotenusan är (x + d) -> x²-termerna tar ut varandra
            a, b, c = random.choice(TRIPPLER)
            if random.choice([True, False]):
                a, b = b, a
            d = c - b
            if random.choice([True, False]):
                fig = _rita_ratvinklig_triangel(a, b, "x cm", f"{a} cm", f"(x + {d}) cm")
            else:
                fig = _rita_ratvinklig_triangel(b, a, f"{a} cm", "x cm", f"(x + {d}) cm")
            return Uppgift(
                info_text="Studera den rätvinkliga triangeln där sidlängderna anges i cm:",
                plotly_fig=fig,
                fraga="Bestäm längden x (i cm):",
                ratt_svar=b,
                input_typ="text",
                svarstyp="int",
                suffix="cm",
                undertext="Använd Pythagoras sats och utveckla parentesen med första kvadreringsregeln."
            )
        elif typ == 'pythagoras_rektangel_area':
            # Rektangel med bredd x, längd (x + d) och diagonal c -> beräkna arean
            a, b, c = random.choice(TRIPPLER)
            d = b - a
            skala = max(a, b)
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=[0, b, b, 0, 0], y=[0, 0, a, a, 0],
                mode='lines', line=dict(color='#0056b3', width=3),
                fill='toself', fillcolor='rgba(0, 86, 179, 0.08)', hoverinfo='skip'
            ))
            fig.add_trace(go.Scatter(
                x=[0, b], y=[0, a],
                mode='lines', line=dict(color='#d9534f', width=2, dash='dash'), hoverinfo='skip'
            ))
            # Rät vinkel i nedre högra hörnet så att diagonalen inte korsar markeringen
            s = min(a, b) * 0.14
            fig.add_trace(go.Scatter(
                x=[b - s, b - s, b], y=[0, s, s],
                mode='lines', line=dict(color='black', width=1.5), hoverinfo='skip'
            ))
            nx, ny = -a / c, b / c
            diag_x = b / 2 + skala * 0.11 * nx
            diag_y = a / 2 + skala * 0.11 * ny
            fig.add_annotation(x=b / 2, y=-skala * 0.10, text=f"(x + {d}) cm", showarrow=False, font=dict(size=14, color='black'))
            fig.add_annotation(x=-skala * 0.06, y=a / 2, text="x cm", xanchor='right', showarrow=False, font=dict(size=14, color='black'))
            fig.add_annotation(x=diag_x, y=diag_y, text=f"{c} cm", showarrow=False, font=dict(size=14, color='#d9534f'))
            fig.update_layout(
                xaxis=dict(range=[-skala * 0.30, b + skala * 0.15], visible=False),
                yaxis=dict(range=[-skala * 0.22, a + skala * 0.15], scaleanchor="x", scaleratio=1, visible=False),
                height=300, margin=dict(l=10, r=10, t=10, b=10),
                plot_bgcolor='white', showlegend=False, hovermode=False
            )
            return Uppgift(
                info_text=f"En rektangel har bredden x cm, längden (x + {d}) cm och diagonalen {c} cm.",
                plotly_fig=fig,
                fraga="Beräkna rektangelns area (i cm²):",
                ratt_svar=a * b,
                input_typ="text",
                svarstyp="int",
                suffix="cm²",
                undertext="Bestäm först x med hjälp av Pythagoras sats och räkna sedan ut arean."
            )
        elif typ == 'avstand':
            dx, dy, dist = random.choice([(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17)])
            if random.choice([True, False]):
                dx, dy = dy, dx
            x1 = random.randint(-4, 4)
            y1 = random.randint(-4, 4)
            x2 = x1 + dx * random.choice([-1, 1])
            y2 = y1 + dy * random.choice([-1, 1])
            return Uppgift(
                info_box_text=f"Två punkter har koordinaterna A({x1}, {y1}) och B({x2}, {y2}).",
                info_box_style="green",
                fraga="Beräkna avståndet mellan punkterna A och B (i l.e.):",
                ratt_svar=dist,
                input_typ="text",
                svarstyp="int",
                suffix="l.e.",
                undertext="Använd avståndsformeln: d = √((x₂ − x₁)² + (y₂ − y₁)²)."
            )
        else:
            steg = [-5, -4, -3, -2, -1, 1, 2, 3, 4, 5]
            x1 = random.randint(-6, 6)
            y1 = random.randint(-6, 6)
            x2 = x1 + 2 * random.choice(steg)
            y2 = y1 + 2 * random.choice(steg)
            xm = (x1 + x2) // 2
            ym = (y1 + y2) // 2
            return Uppgift(
                info_box_text=f"Sträckan AB har ändpunkterna A({x1}, {y1}) och B({x2}, {y2}).",
                info_box_style="green",
                fraga="Bestäm mittpunktens koordinater (x och y):",
                ratt_svar=[float(xm), float(ym)],
                input_typ="flera_text",
                svarstyp="punkt",
                flera_labels=["x =", "y ="],
                undertext="Använd mittpunktsformeln: xₘ = (x₁ + x₂)/2 och yₘ = (y₁ + y₂)/2."
            )
    else:
        typ = random.choice([
            'pythagoras_likbent_area',
            'pythagoras_korda',
            'pythagoras_sammansatt',
            'pythagoras_romb',
            'omvand_mittpunkt',
            'omvand_avstand',
            'avstand_rotuttryck',
            'likformighet_area',
            'vinkel_likbent_alg',
            'punkt_cirkel'
        ])
        if typ == 'pythagoras_likbent_area':
            # Likbent triangel med given bas och omkrets -> beräkna area
            halv_bas, hojd, ben = random.choice([(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17)])
            bas = 2 * halv_bas
            omkrets = bas + 2 * ben
            skala = max(bas, hojd)
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=[0, bas, halv_bas, 0], y=[0, 0, hojd, 0],
                mode='lines', line=dict(color='#0056b3', width=3),
                fill='toself', fillcolor='rgba(0, 86, 179, 0.08)', hoverinfo='skip'
            ))
            fig.add_trace(go.Scatter(
                x=[halv_bas, halv_bas], y=[0, hojd],
                mode='lines', line=dict(color='#d9534f', width=2, dash='dash'), hoverinfo='skip'
            ))
            s = min(halv_bas, hojd) * 0.16
            fig.add_trace(go.Scatter(
                x=[halv_bas, halv_bas + s, halv_bas + s], y=[s, s, 0],
                mode='lines', line=dict(color='black', width=1.4), hoverinfo='skip'
            ))
            fig.add_annotation(x=bas / 2, y=-skala * 0.09, text=f"Bas = {bas} cm", showarrow=False, font=dict(size=14))
            fig.add_annotation(x=halv_bas + skala * 0.05, y=hojd * 0.45, text="h", showarrow=False, font=dict(size=15, color='#d9534f'))
            fig.update_layout(
                xaxis=dict(range=[-skala * 0.15, bas + skala * 0.15], visible=False),
                yaxis=dict(range=[-skala * 0.20, hojd + skala * 0.12], scaleanchor="x", scaleratio=1, visible=False),
                height=300, margin=dict(l=10, r=10, t=10, b=10),
                plot_bgcolor='white', showlegend=False, hovermode=False
            )
            return Uppgift(
                info_text=f"En likbent triangel har basen {bas} cm och omkretsen {omkrets} cm.",
                plotly_fig=fig,
                fraga="Beräkna triangelns area (i cm²):",
                ratt_svar=halv_bas * hojd,
                input_typ="text",
                svarstyp="int",
                suffix="cm²",
                undertext="Bestäm först de två lika sidorna med hjälp av omkretsen, räkna sedan ut höjden h med Pythagoras sats."
            )
        elif typ == 'pythagoras_korda':
            # Korda i cirkel: radie r och vinkelrätt avstånd d från medelpunkten -> beräkna kordans längd
            d_avst, halv_korda, r = random.choice([(3, 4, 5), (4, 3, 5), (6, 8, 10), (8, 6, 10), (5, 12, 13), (12, 5, 13)])
            theta = np.linspace(0, 2 * np.pi, 200)
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=r * np.cos(theta), y=r * np.sin(theta),
                mode='lines', line=dict(color='#0056b3', width=2.5), hoverinfo='skip'
            ))
            fig.add_trace(go.Scatter(
                x=[-halv_korda, halv_korda], y=[-d_avst, -d_avst],
                mode='lines', line=dict(color='#28a745', width=3), hoverinfo='skip'
            ))
            fig.add_trace(go.Scatter(
                x=[0, 0, halv_korda, 0], y=[0, -d_avst, -d_avst, 0],
                mode='lines', line=dict(color='#d9534f', width=2, dash='dash'), hoverinfo='skip'
            ))
            fig.add_trace(go.Scatter(
                x=[0], y=[0], mode='markers', marker=dict(size=7, color='black'), hoverinfo='skip'
            ))
            s = min(d_avst, halv_korda) * 0.22
            fig.add_trace(go.Scatter(
                x=[0, s, s], y=[-d_avst + s, -d_avst + s, -d_avst],
                mode='lines', line=dict(color='black', width=1.2), hoverinfo='skip'
            ))
            nx, ny = d_avst / r, halv_korda / r
            fig.add_annotation(x=-r * 0.08, y=r * 0.08, text="M", showarrow=False, font=dict(size=14, color='black'))
            fig.add_annotation(x=-r * 0.06, y=-d_avst * 0.5, text=f"{d_avst} cm", xanchor='right', showarrow=False, font=dict(size=13, color='#d9534f'))
            fig.add_annotation(x=halv_korda * 0.5 + r * 0.16 * nx, y=-d_avst * 0.5 + r * 0.16 * ny, text=f"{r} cm", showarrow=False, font=dict(size=13, color='#d9534f'))
            fig.add_annotation(x=0, y=-d_avst - r * 0.14, text="Korda", showarrow=False, font=dict(size=14, color='#28a745'))
            fig.update_layout(
                xaxis=dict(range=[-r * 1.25, r * 1.25], visible=False),
                yaxis=dict(range=[-r * 1.32, r * 1.20], scaleanchor="x", scaleratio=1, visible=False),
                height=310, margin=dict(l=10, r=10, t=10, b=10),
                plot_bgcolor='white', showlegend=False, hovermode=False
            )
            return Uppgift(
                info_text=f"En cirkel med medelpunkt M har radien {r} cm. En korda ligger på det vinkelräta avståndet {d_avst} cm från M.",
                plotly_fig=fig,
                fraga="Beräkna hela kordans längd (i cm):",
                ratt_svar=2 * halv_korda,
                input_typ="text",
                svarstyp="int",
                suffix="cm",
                undertext="Radien, avståndet från medelpunkten och halva kordan bildar en rätvinklig triangel."
            )
        elif typ == 'pythagoras_sammansatt':
            # Två sammansatta rätvinkliga trianglar med gemensam sida c1
            a1, b1, c1, b2, c2 = random.choice(KEDJADE_TRIPPLER)
            p1 = np.array([float(a1), 0.0])
            p2 = np.array([0.0, float(b1)])
            n_hat = np.array([b1 / c1, a1 / c1])
            p3 = p2 + b2 * n_hat
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=[0, p1[0], p2[0], 0], y=[0, p1[1], p2[1], 0],
                mode='lines', line=dict(color='#0056b3', width=3),
                fill='toself', fillcolor='rgba(0, 86, 179, 0.08)', hoverinfo='skip'
            ))
            fig.add_trace(go.Scatter(
                x=[p1[0], p2[0], p3[0], p1[0]], y=[p1[1], p2[1], p3[1], p1[1]],
                mode='lines', line=dict(color='#28a745', width=3),
                fill='toself', fillcolor='rgba(40, 167, 69, 0.08)', hoverinfo='skip'
            ))
            # Räta vinklar i (0,0) och p2
            s1 = min(a1, b1) * 0.16
            fig.add_trace(go.Scatter(
                x=[0, s1, s1], y=[s1, s1, 0],
                mode='lines', line=dict(color='black', width=1.4), hoverinfo='skip'
            ))
            u1 = (p1 - p2) / c1
            s2 = min(c1, b2) * 0.15
            rv1 = p2 + s2 * u1
            rv2 = p2 + s2 * u1 + s2 * n_hat
            rv3 = p2 + s2 * n_hat
            fig.add_trace(go.Scatter(
                x=[rv1[0], rv2[0], rv3[0]], y=[rv1[1], rv2[1], rv3[1]],
                mode='lines', line=dict(color='black', width=1.4), hoverinfo='skip'
            ))
            # Etiketter placerade längs utåtriktade normaler med säker bounding box
            max_x = max(a1, p3[0])
            max_y = max(b1, p3[1])
            skala = max(max_x, max_y)
            pos_a1 = np.array([a1 / 2, -skala * 0.08])
            pos_b1 = np.array([-skala * 0.05, b1 / 2])
            u_out_23 = np.array([-a1 / c1, b1 / c1])
            pos_b2 = (p2 + p3) / 2 + 0.10 * skala * u_out_23
            v_13 = p3 - p1
            u_out_13 = np.array([v_13[1], -v_13[0]]) / c2
            pos_x = (p1 + p3) / 2 + 0.10 * skala * u_out_13

            fig.add_annotation(x=pos_a1[0], y=pos_a1[1], text=f"{a1} cm", showarrow=False, font=dict(size=13))
            fig.add_annotation(x=pos_b1[0], y=pos_b1[1], text=f"{b1} cm", xanchor='right', showarrow=False, font=dict(size=13))
            fig.add_annotation(x=pos_b2[0], y=pos_b2[1], text=f"{b2} cm", showarrow=False, font=dict(size=13))
            fig.add_annotation(x=pos_x[0], y=pos_x[1], text="x cm", showarrow=False, font=dict(size=14, color='#d9534f'))

            alla_x = [0.0, p1[0], p2[0], p3[0], pos_a1[0], pos_b1[0], pos_b2[0], pos_x[0]]
            alla_y = [0.0, p1[1], p2[1], p3[1], pos_a1[1], pos_b1[1], pos_b2[1], pos_x[1]]
            fig.update_layout(
                xaxis=dict(range=[min(alla_x) - skala * 0.25, max(alla_x) + skala * 0.22], visible=False),
                yaxis=dict(range=[min(alla_y) - skala * 0.14, max(alla_y) + skala * 0.16], scaleanchor="x", scaleratio=1, visible=False),
                height=320, margin=dict(l=10, r=10, t=10, b=10),
                plot_bgcolor='white', showlegend=False, hovermode=False
            )
            return Uppgift(
                info_text="Figuren visar två sammansatta rätvinkliga trianglar med sidlängder i cm:",
                plotly_fig=fig,
                fraga="Beräkna sträckan x (i cm):",
                ratt_svar=c2,
                input_typ="text",
                svarstyp="int",
                suffix="cm",
                undertext="Använd Pythagoras sats i två steg via den gemensamma sidan."
            )
        elif typ == 'pythagoras_romb':
            # Romb med givna diagonaler d1 och d2 -> beräkna rombens omkrets
            a, b, c = random.choice([(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17)])
            d1, d2 = 2 * a, 2 * b
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=[-a, 0, a, 0, -a], y=[0, -b, 0, b, 0],
                mode='lines', line=dict(color='#0056b3', width=3),
                fill='toself', fillcolor='rgba(0, 86, 179, 0.08)', hoverinfo='skip'
            ))
            fig.add_trace(go.Scatter(
                x=[-a, a], y=[0, 0],
                mode='lines', line=dict(color='#d9534f', width=1.8, dash='dash'), hoverinfo='skip'
            ))
            fig.add_trace(go.Scatter(
                x=[0, 0], y=[-b, b],
                mode='lines', line=dict(color='#d9534f', width=1.8, dash='dash'), hoverinfo='skip'
            ))
            s = min(a, b) * 0.18
            fig.add_trace(go.Scatter(
                x=[0, s, s], y=[s, s, 0],
                mode='lines', line=dict(color='black', width=1.3), hoverinfo='skip'
            ))
            fig.add_annotation(x=a * 0.48, y=-b * 0.12, text="d₁", showarrow=False, font=dict(size=14, color='#d9534f'))
            fig.add_annotation(x=-a * 0.18, y=b * 0.45, text="d₂", showarrow=False, font=dict(size=14, color='#d9534f'))
            fig.update_layout(
                xaxis=dict(range=[-a * 1.25, a * 1.25], visible=False),
                yaxis=dict(range=[-b * 1.2, b * 1.2], scaleanchor="x", scaleratio=1, visible=False),
                height=300, margin=dict(l=10, r=10, t=10, b=10),
                plot_bgcolor='white', showlegend=False, hovermode=False
            )
            return Uppgift(
                info_text=f"En romb har hela diagonalerna d₁ = {d1} cm och d₂ = {d2} cm.",
                plotly_fig=fig,
                fraga="Beräkna rombens omkrets (i cm):",
                ratt_svar=4 * c,
                input_typ="text",
                svarstyp="int",
                suffix="cm",
                undertext="I en romb är alla fyra sidor lika långa och diagonalerna skär varandra vinkelrätt på mitten."
            )
        elif typ == 'omvand_mittpunkt':
            x1 = random.randint(-5, 5)
            y1 = random.randint(-5, 5)
            xm = random.choice([x for x in range(-4, 7) if x != x1])
            ym = random.choice([y for y in range(-4, 7) if y != y1])
            x2 = 2 * xm - x1
            y2 = 2 * ym - y1
            return Uppgift(
                info_box_text=f"Sträckan AB har ena ändpunkten i A({x1}, {y1}) och mittpunkten i M({xm}, {ym}).",
                info_box_style="green",
                fraga="Bestäm koordinaterna för den andra ändpunkten B (x och y):",
                ratt_svar=[float(x2), float(y2)],
                input_typ="flera_text",
                svarstyp="punkt",
                flera_labels=["x =", "y ="],
                undertext="Ställ upp ekvationer med mittpunktsformeln: (x₁ + x₂)/2 = xₘ."
            )
        elif typ == 'omvand_avstand':
            dx, dy, dist = random.choice([(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17)])
            if random.choice([True, False]):
                dx, dy = dy, dx
            x1 = random.randint(-3, 4)
            x2 = x1 + dx * random.choice([-1, 1])
            y1 = random.randint(1, dy - 1)
            y_ratt = y1 + dy
            return Uppgift(
                info_box_text=f"Avståndet mellan punkterna A({x1}, {y1}) och B({x2}, y) är {dist} l.e.",
                info_box_style="green",
                fraga="Bestäm det positiva värdet på koordinaten y:",
                ratt_svar=y_ratt,
                input_typ="text",
                svarstyp="int",
                undertext="Sätt in punkterna i avståndsformeln och lös ekvationen."
            )
        elif typ == 'avstand_rotuttryck':
            # Avståndet blir sqrt(dx^2 + dy^2), avrundat till två decimaler med tolerans
            dx, dy = random.choice([(2, 4), (3, 5), (4, 6), (2, 6), (3, 7)])
            if random.choice([True, False]):
                dx, dy = dy, dx
            x1 = random.randint(-4, 3)
            y1 = random.randint(-4, 3)
            x2 = x1 + dx * random.choice([-1, 1])
            y2 = y1 + dy * random.choice([-1, 1])
            exakt = float(np.sqrt(dx**2 + dy**2))
            return Uppgift(
                info_box_text=f"Två punkter har koordinaterna A({x1}, {y1}) och B({x2}, {y2}).",
                info_box_style="green",
                fraga="Beräkna avståndet mellan punkterna A och B (avrunda till två decimaler):",
                ratt_svar=round(exakt, 2),
                input_typ="text",
                svarstyp="float",
                tolerans=0.02,
                suffix="l.e.",
                undertext="Använd avståndsformeln: d = √((x₂ − x₁)² + (y₂ − y₁)²)."
            )
        elif typ == 'likformighet_area':
            # Två likformiga figurer: skalfaktor k på längder ger skalfaktor k^2 på arean
            k = random.choice([2, 3, 4])
            area_liten = random.randint(5, 18)
            area_stor = area_liten * (k ** 2)
            if random.choice([True, False]):
                return Uppgift(
                    info_box_text=f"Två likformiga trianglar har sidor som förhåller sig som 1 : {k}. Arean av den mindre triangeln är {area_liten} cm².",
                    info_box_style="green",
                    fraga="Beräkna arean av den större triangeln (i cm²):",
                    ratt_svar=area_stor,
                    input_typ="text",
                    svarstyp="int",
                    suffix="cm²",
                    undertext="Kom ihåg sambandet mellan längdskala och areaskala: areaskalan = (längdskalan)²."
                )
            else:
                return Uppgift(
                    info_box_text=f"Två likformiga figurer har sidor som är {k} gånger längre i den större figuren än i den mindre. Arean av den större figuren är {area_stor} cm².",
                    info_box_style="green",
                    fraga="Beräkna arean av den mindre figuren (i cm²):",
                    ratt_svar=area_liten,
                    input_typ="text",
                    svarstyp="int",
                    suffix="cm²",
                    undertext="Kom ihåg sambandet mellan längdskala och areaskala: areaskalan = (längdskalan)²."
                )
        elif typ == 'vinkel_likbent_alg':
            # Likbent triangel med två varianter
            if random.choice([True, False]):
                # Basvinklarna är (x + d)° och toppvinkeln 2x° => 4x + 2d = 180
                d = random.choice([6, 10, 14, 18, 22])
                x_val = (180 - 2 * d) // 4
                basvinkel = x_val + d
                return Uppgift(
                    info_box_text=f"I en likbent triangel är vardera basvinkeln (x + {d})° och toppvinkeln är 2x°.",
                    info_box_style="green",
                    fraga="Beräkna storleken på en av basvinklarna (i grader):",
                    ratt_svar=basvinkel,
                    input_typ="text",
                    svarstyp="int",
                    suffix="°",
                    undertext=f"Vinkelsumman i en triangel är 180°. Ställ upp en ekvation för x och beräkna sedan (x + {d})°."
                )
            else:
                # Basvinklarna är 2x° och toppvinkeln (x + d)° => 5x + d = 180
                d = random.choice([5, 10, 15, 20, 25, 30])
                x_val = (180 - d) // 5
                toppvinkel = x_val + d
                return Uppgift(
                    info_box_text=f"I en likbent triangel är vardera basvinkeln 2x° och toppvinkeln är (x + {d})°.",
                    info_box_style="green",
                    fraga="Beräkna storleken på toppvinkeln (i grader):",
                    ratt_svar=toppvinkel,
                    input_typ="text",
                    svarstyp="int",
                    suffix="°",
                    undertext=f"Vinkelsumman i en triangel är 180°. Ställ upp en ekvation för x och beräkna sedan (x + {d})°."
                )
        else:  # punkt_cirkel
            # Diagonala punkter nära cirkelranden så att avståndsformeln verkligen behövs
            mx = random.randint(-3, 3)
            my = random.randint(-3, 3)
            r = random.choice([5, 10, 13])
            lage = random.choice(['pa', 'innanfor', 'utanfor'])
            if r == 5:
                kandidater = {
                    'pa': [(3, 4), (4, 3)],
                    'innanfor': [(3, 3), (4, 2), (2, 4)],
                    'utanfor': [(4, 4)],
                }
            elif r == 10:
                kandidater = {
                    'pa': [(6, 8), (8, 6)],
                    'innanfor': [(6, 7), (7, 6), (7, 7), (8, 5), (5, 8)],
                    'utanfor': [(7, 8), (8, 7), (6, 9), (9, 6)],
                }
            else:
                kandidater = {
                    'pa': [(5, 12), (12, 5)],
                    'innanfor': [(9, 9), (8, 10), (10, 8), (6, 11), (11, 6)],
                    'utanfor': [(9, 10), (10, 9), (8, 11), (11, 8), (7, 12), (12, 7)],
                }
            dx, dy = random.choice(kandidater[lage])
            svar = {
                'pa': "På cirkeln",
                'innanfor': "Innanför cirkeln",
                'utanfor': "Utanför cirkeln",
            }[lage]
            px = mx + dx * random.choice([-1, 1])
            py = my + dy * random.choice([-1, 1])
            alts = ["Innanför cirkeln", "På cirkeln", "Utanför cirkeln"]
            random.shuffle(alts)
            return Uppgift(
                info_box_text=f"En cirkel har medelpunkten M({mx}, {my}) och radien {r} l.e. Betrakta punkten P({px}, {py}).",
                info_box_style="green",
                fraga="Hur ligger punkten P i förhållande till cirkeln?",
                ratt_svar=svar,
                alternativ=alts,
                input_typ="radio",
                svarstyp="string",
                undertext="Beräkna avståndet MP med avståndsformeln och jämför med cirkelns radie r."
            )

            skapa_problemlosning_uppgift = skapa_geometri_uppgift
