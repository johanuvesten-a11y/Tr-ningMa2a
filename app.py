import streamlit as st
import random
from models import Uppgift
from utils import ratta_svar, visa_infobox, formatera_facit_text, formatera_html_matte
from generators.algebra import (
    skapa_potensregler_uppgift,
    skapa_kvadrering_konjugat_uppgift,
    skapa_rationella_uttryck_uppgift,
    skapa_pq_uppgift,
    skapa_ekvationssystem_uppgift
)
from generators.functions import (
    skapa_rata_linjen_uppgift,
    skapa_andragradsfunktion_uppgift,
    skapa_exp_potens_uppgift
)
from generators.geometry import skapa_geometri_uppgift
from generators.stats import skapa_normalfordelning_uppgift, skapa_laddiagram_uppgift
from generators.problemlosning import skapa_problemlosning_uppgift

st.set_page_config(layout="wide", page_title="Matematik 2a Träning")

# CSS Formatering
st.markdown("""
<style>
input[type="text"] {
    font-size: 16px !important;
    font-weight: bold !important;
    text-align: center !important;
}
.katex-display {
    padding-top: 0.65em !important;
    padding-bottom: 0.65em !important;
    overflow-y: visible !important;
}
</style>
""", unsafe_allow_html=True)

KATEGORIER = {
    "Potensregler": skapa_potensregler_uppgift,
    "Kvadrerings- & Konjugatregler": skapa_kvadrering_konjugat_uppgift,
    "Rationella Uttryck": skapa_rationella_uttryck_uppgift,
    "Andragradsekvationer & PQ": skapa_pq_uppgift,
    "Linjära Ekvationssystem": skapa_ekvationssystem_uppgift,
    "Räta linjens ekvation": skapa_rata_linjen_uppgift,
    "Andragradsfunktioner & Vertex": skapa_andragradsfunktion_uppgift,
    "Exponential- & Potensfunktioner": skapa_exp_potens_uppgift,
    "Pythagoras sats & Geometri": skapa_geometri_uppgift,
    "Normalfördelning": skapa_normalfordelning_uppgift,
    "Låddiagram & Kvartiler": skapa_laddiagram_uppgift,
    "Problemlösning": skapa_problemlosning_uppgift
}


def generera_ny_uppgift():
    st.session_state.rattat = False
    st.session_state.svar_status = None
    st.session_state.uppgift_id = st.session_state.get('uppgift_id', 0) + 1
    kat = st.session_state.aktuell_kategori
    niva = st.session_state.get('niva', 1)
    if kat == "Blandat (Slumpas)":
        val_kat = random.choice(list(KATEGORIER.keys()))
        u = KATEGORIER[val_kat](niva)
        u.visnings_kategori = val_kat
    else:
        u = KATEGORIER[kat](niva)
        u.visnings_kategori = kat
    st.session_state.aktiv_uppgift = u


def hantera_svar():
    st.session_state.rattat = True
    u = st.session_state.aktiv_uppgift
    uid = st.session_state.uppgift_id
    if u.input_typ == 'flera_text':
        input_svar = [st.session_state.get(f"input_{uid}_{i}", "") for i in range(len(u.ratt_svar))]
    else:
        input_svar = st.session_state.get(f"input_single_{uid}")
    st.session_state.svar_status = ratta_svar(u, input_svar)


if 'niva' not in st.session_state:
    st.session_state.niva = 1

# Menystyrning
st.sidebar.title("Matematik 2a")
vald_kategori = st.sidebar.radio("Välj område:", list(KATEGORIER.keys()) + ["Blandat (Slumpas)"])
if 'aktuell_kategori' not in st.session_state or st.session_state.aktuell_kategori != vald_kategori:
    st.session_state.aktuell_kategori = vald_kategori
    generera_ny_uppgift()
    st.rerun()

st.sidebar.divider()
ny_niva = st.sidebar.radio("Svårighetsgrad:", [1, 2], horizontal=True, index=st.session_state.niva - 1)
if ny_niva != st.session_state.niva:
    st.session_state.niva = ny_niva
    generera_ny_uppgift()
    st.rerun()

# Huvudgränssnitt
u = st.session_state.aktiv_uppgift
st.title(f"Träning: {st.session_state.aktuell_kategori}")
if st.session_state.aktuell_kategori == "Blandat (Slumpas)" and u.visnings_kategori:
    st.caption(f"Område: {u.visnings_kategori} • Nivå {st.session_state.niva}")

col_v, col_h = st.columns([1.2, 1], gap="large")
with col_v:
    if u.info_text:
        st.markdown(
            f"<div style='font-size: 18px; color: #555;'>{formatera_html_matte(u.info_text)}</div>",
            unsafe_allow_html=True
        )
    if u.latex_text:
        st.latex(u.latex_text)
    if u.info_box_text:
        visa_infobox(u.info_box_text, u.info_box_style or "blue")
    if u.plotly_fig is not None:
        st.plotly_chart(u.plotly_fig, use_container_width=True, config={'displayModeBar': False})

with col_h:
    st.subheader("Uppgift")
    if u.undertext:
        st.markdown(
            f"<p style='font-size: 14px; color: #666;'><i>{formatera_html_matte(u.undertext)}</i></p>",
            unsafe_allow_html=True
        )
    st.markdown(
        f"<div style='font-size: 22px; font-weight: bold; color: #0056b3; margin-bottom: 20px;'>{formatera_html_matte(u.fraga)}</div>",
        unsafe_allow_html=True
    )

    uid = st.session_state.uppgift_id
    rattat = st.session_state.get('rattat', False)
    status = st.session_state.get('svar_status', None)

    if rattat and status == 'ratt':
        st.success("✅ Helt rätt! Snyggt jobbat.")
        if st.button("Nästa uppgift", type="primary", use_container_width=True, key=f"next_{uid}"):
            generera_ny_uppgift()
            st.rerun()
    else:
        with st.form(key=f"form_{uid}"):
            if u.input_typ == 'flera_text':
                if u.flera_labels and len(u.flera_labels) >= len(u.ratt_svar):
                    labels = list(u.flera_labels)
                elif u.svarstyp in ['ekvationssystem', 'punkt']:
                    labels = ["x =", "y ="]
                else:
                    labels = [f"Svar {i+1}:" for i in range(len(u.ratt_svar))]
                for i in range(len(u.ratt_svar)):
                    lbl = labels[i]
                    if u.suffix and f"({u.suffix})" not in lbl:
                        lbl = f"{lbl.rstrip(' =:')} ({u.suffix}):"
                    st.text_input(lbl, key=f"input_{uid}_{i}")
            elif u.input_typ == 'text':
                label_txt = f"Ditt svar ({u.suffix}):" if u.suffix else "Ditt svar:"
                st.text_input(label_txt, key=f"input_single_{uid}")
            elif u.input_typ == 'radio':
                st.radio("Alternativ:", u.alternativ, index=None, key=f"input_single_{uid}")
            elif u.input_typ == 'selectbox':
                st.selectbox("Välj svar:", ["Välj svar..."] + list(u.alternativ), key=f"input_single_{uid}")

            if u.suffix and u.input_typ in ['text', 'flera_text']:
                st.caption(f"Ange siffervärdet i {u.suffix} (du behöver inte skriva ut enheten).")
            st.form_submit_button("Rätta svar", use_container_width=True, on_click=hantera_svar)

        if rattat and status != 'ratt':
            if status == 'fel':
                ratt_txt = formatera_facit_text(u)
                enhet_str = f" {u.suffix}" if u.suffix else ""
                st.error(f"❌ Tyvärr fel. Rätt svar var: {ratt_txt}{enhet_str}")
            elif status == 'format_saknar_x':
                st.warning("⚠️ Symmetrilinjen är en linje och måste skrivas som en ekvation, t.ex. x = 2.")
            elif status == 'format_saknar_y':
                st.warning("⚠️ Räta linjens ekvation måste börja med y =, t.ex. y = 2x - 3.")
            elif status == 'ej_forenklad':
                st.warning("⚠️ Ditt uttryck är matematiskt lika men inte färdigutvecklat eller förkortat. Utveckla parenteser och förkorta så långt som möjligt.")
            elif status == 'ej_faktoriserad':
                st.warning("⚠️ Ditt uttryck stämmer, men det är inte färdigfaktoriserat. Bryt ut största möjliga faktor och faktorisera så långt som möjligt.")
            elif status == 'format':
                st.warning("⚠️ Felaktigt format på svaret. Skriv eventuella bråk som t.ex. 3/2 eller i decimalform (1,5) i stället för blandad form.")
            elif status == 'tom':
                st.warning("⚠️ Fyll i ett svar innan du rättar.")

            if st.button("Hoppa över / Nästa uppgift", use_container_width=True, key=f"skip_{uid}"):
                generera_ny_uppgift()
                st.rerun()


