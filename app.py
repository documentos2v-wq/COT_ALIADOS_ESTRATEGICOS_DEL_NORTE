from datetime import datetime
import io
import os
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
import streamlit as st
from PIL import Image as PILImage

# --- PALETA "CHOCOLATE CON MENTA" ---
COLOR_PRINCIPAL = colors.HexColor("#3B3432")     # Chocolate oscuro
COLOR_SECUNDARIO = colors.HexColor("#C8FAEC")    # Menta suave
COLOR_OSCURO_TEXTO = colors.HexColor("#2B2523")  # Marrón profundo para texto sobre menta
COLOR_FONDO_SUAVE = colors.HexColor("#F5FAF8")   # Fondo claro con toque menta
HEX_PRINCIPAL = "#3B3432"
HEX_SECUNDARIO = "#C8FAEC"
HEX_TEXTO_OSCURO = "#2B2523"

st.set_page_config(page_title="Cotizaciones - Aliados Estratégicos del Norte", layout="wide")

# --- CSS COMPACTO PC + CELULAR ---
st.markdown(
    f"""
    <style>
        .block-container {{
            padding-top: 1.1rem;
            padding-bottom: 2.2rem;
            max-width: 1180px;
        }}
        h1 {{ font-size: 1.45rem !important; margin-bottom: 0.25rem !important; }}
        h3, .stSubheader {{ font-size: 1.08rem !important; margin-top: 0.6rem !important; margin-bottom: 0.35rem !important; }}
        hr {{ margin: 0.55rem 0 !important; }}

        div[data-testid="stTextInput"] input,
        div[data-testid="stNumberInput"] input,
        div[data-testid="stDateInput"] input {{
            min-height: 2.1rem !important;
            height: 2.1rem !important;
            padding-top: 0.2rem !important;
            padding-bottom: 0.2rem !important;
            font-size: 0.86rem !important;
            border-radius: 6px !important;
        }}
        div[data-testid="stTextArea"] textarea {{
            min-height: 64px !important;
            padding: 0.35rem 0.55rem !important;
            font-size: 0.86rem !important;
            border-radius: 6px !important;
        }}
        label[data-testid="stWidgetLabel"] p {{
            font-size: 0.78rem !important;
            margin-bottom: 0.15rem !important;
            font-weight: 600 !important;
        }}
        div[data-testid="stVerticalBlock"] > div {{
            gap: 0.35rem;
        }}
        .stButton > button,
        .stDownloadButton > button {{
            min-height: 2.2rem !important;
            height: 2.2rem !important;
            padding: 0.25rem 0.75rem !important;
            font-size: 0.84rem !important;
            border-radius: 6px !important;
            width: 100%;
        }}
        .stDownloadButton > button[kind="primary"] {{
            background-color: {HEX_PRINCIPAL} !important;
            border-color: {HEX_PRINCIPAL} !important;
            color: #FFFFFF !important;
        }}
        .stDownloadButton > button[kind="primary"]:hover {{
            background-color: #262120 !important;
            border-color: #262120 !important;
        }}
        .sunat-bar {{
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            gap: 0.6rem;
            background: {HEX_SECUNDARIO};
            color: {HEX_TEXTO_OSCURO};
            border: 1px solid #8FE5CE;
            border-radius: 8px;
            padding: 0.45rem 0.75rem;
            margin-bottom: 0.5rem;
            font-size: 0.82rem;
        }}
        .sunat-btn {{
            background-color: {HEX_PRINCIPAL};
            color: #FFFFFF !important;
            padding: 0.32rem 0.75rem;
            border-radius: 6px;
            text-decoration: none;
            font-weight: 700;
            white-space: nowrap;
        }}
        .item-card {{
            background: #FAFDFC;
            border: 1px solid #D9ECE6;
            border-left: 3px solid {HEX_PRINCIPAL};
            border-radius: 7px;
            padding: 0.55rem 0.7rem;
            margin-bottom: 0.45rem;
        }}
        .resumen-pill {{
            background: {HEX_SECUNDARIO};
            color: {HEX_TEXTO_OSCURO};
            border: 1px solid #8FE5CE;
            border-radius: 7px;
            padding: 0.45rem 0.75rem;
            font-size: 0.86rem;
        }}
        @media (max-width: 640px) {{
            .block-container {{ padding-left: 0.7rem; padding-right: 0.7rem; }}
            h1 {{ font-size: 1.2rem !important; }}
        }}
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("📄 Cotizaciones · ALIADOS ESTRATEGICOS DEL NORTE E.I.R.L.")

# --- GESTIÓN DE CORRELATIVO PERSISTENTE ---
ARCHIVO_CONTADOR = "contador.txt"
CORRELATIVO_INICIAL = 650

def formatear_nro_cotizacion(nro: int) -> str:
    return f"0001-{int(nro):05d}"

def obtener_correlativo_actual():
    if os.path.exists(ARCHIVO_CONTADOR):
        try:
            with open(ARCHIVO_CONTADOR, "r") as f:
                val = int(f.read().strip())
        except:
            val = CORRELATIVO_INICIAL
    else:
        val = CORRELATIVO_INICIAL
    return val

def guardar_correlativo(nuevo: int):
    try:
        with open(ARCHIVO_CONTADOR, "w") as f:
            f.write(str(int(nuevo)))
    except:
        pass

def incrementar_y_guardar_correlativo():
    actual = obtener_correlativo_actual()
    nuevo = actual + 1
    guardar_correlativo(nuevo)
    return nuevo

if 'nro_secuencial' not in st.session_state:
    st.session_state.nro_secuencial = obtener_correlativo_actual()

# Empresa / Cliente precargado: ALIADOS ESTRATEGICOS DEL NORTE E.I.R.L.
EMPRESA_NOMBRE = "ALIADOS ESTRATEGICOS DEL NORTE E.I.R.L."
EMPRESA_RUC = "20607260525"
EMPRESA_TEL = "998604883"
EMPRESA_EMAIL = "grupoaliesnor@gmail.com"
EMPRESA_DIR = "LA LIBERTAD / TRUJILLO / EL PORVENIR"

if 'ruc_input' not in st.session_state:
    st.session_state.ruc_input = EMPRESA_RUC
if 'cliente_input' not in st.session_state:
    st.session_state.cliente_input = EMPRESA_NOMBRE
if 'direccion_input' not in st.session_state:
    st.session_state.direccion_input = EMPRESA_DIR

# --- FUNCIÓN PARA CONVERTIR NÚMEROS A LETRAS ---
def numero_a_letras(monto):
    unidades = ("", "UN", "DOS", "TRES", "CUATRO", "CINCO", "SEIS", "SIETE", "OCHO", "NUEVE")
    decenas = ("", "DIEZ", "VEINTE", "TREINTA", "CUARENTA", "CINCUENTA", "SESENTA", "SETENTA", "OCHENTA", "NOVENTA")
    diez_a_veinte = ("DIEZ", "ONCE", "DOCE", "TRECE", "CATORCE", "QUINCE", "DIECISEIS", "DIECISIETE", "DIECIOCHO", "DIECINUEVE")
    centenas = ("", "CIENTO", "DOSCIENTOS", "TRESCIENTOS", "CUATROCIENTOS", "
