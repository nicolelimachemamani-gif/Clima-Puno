"""
Observatorio Climático de la Región Puno · Dashboard académico y predicción de heladas
Proyecto Final de Visualización de Datos · Universidad Nacional del Altiplano – Puno
Limache Mamani, Garen Nicole · Mendoza Pari, Kenyo · Vilchez Copa, Fiorela Maryori
"""
import json
from datetime import date, timedelta
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

# Enlace de Power BI ("Archivo → Insertar informe → Publicar en la web"). Empieza con https://app.powerbi.com/view?r=
POWERBI_URL = ""

BASE = Path(__file__).parent
MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Set", "Oct", "Nov", "Dic"]
AZUL, AZUL_OSC, CIAN, ROJO, AMBAR, VERDE, MORADO, GRIS = (
    "#1d63b8", "#091e3a", "#0ea5e9", "#d9483b", "#e68a1e", "#138a72", "#6d4aff", "#64748b"
)
ZONA_COLORES = {
    "Altiplano": "#1d63b8",
    "Circunlacustre": "#0ea5e9",
    "Cordillera": "#6d4aff",
    "Ceja de selva": "#138a72",
}
SIN_BARRA = {"displayModeBar": False}

st.set_page_config(
    page_title="Observatorio Climático · Puno",
    page_icon="❄️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------------
# Estilo visual y diseño editorial-científico
# ---------------------------------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Newsreader:opsz,wght@6..72,600;6..72,700&display=swap');

html, body, [class*="css"], .stMarkdown, .stText, button, input, select {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}

/* Fondo sutil con retícula cartográfica */
[data-testid="stAppViewContainer"] {
    background-color: #f2f6fb;
    background-image: radial-gradient(#d3deec 1px, transparent 1px);
    background-size: 22px 22px;
}

.block-container {
    padding-top: 1.1rem;
    padding-bottom: 2.5rem;
    max-width: 1320px;
}

header[data-testid="stHeader"] { background: transparent; }
footer { visibility: hidden; }
[data-testid="stToolbar"], [data-testid="stDecoration"] { display: none; }

/* Hero atmosférico Altiplano + Titicaca */
.hero {
    position: relative;
    overflow: hidden;
    background:
        radial-gradient(circle at 88% 18%, rgba(56, 189, 248, 0.28) 0%, transparent 42%),
        radial-gradient(circle at 12% 90%, rgba(230, 138, 30, 0.16) 0%, transparent 38%),
        linear-gradient(128deg, #07162b 0%, #0e2e57 54%, #154d84 100%);
    color: #ffffff;
    border-radius: 20px;
    padding: 28px 34px 24px 34px;
    margin-bottom: 18px;
    border: 1px solid rgba(186, 230, 253, 0.22);
    box-shadow: 0 18px 40px rgba(7, 22, 43, 0.20);
}
.hero-grid {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 24px;
    flex-wrap: wrap;
}
.hero-main { flex: 1.5; min-width: 280px; }
.hero-badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: rgba(14, 165, 233, 0.16);
    border: 1px solid rgba(125, 211, 252, 0.35);
    color: #bae6fd;
    border-radius: 999px;
    padding: 4px 13px;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    margin-bottom: 10px;
}
.hero h1 {
    font-family: 'Newsreader', Georgia, serif;
    color: #ffffff;
    font-size: 2.35rem;
    font-weight: 700;
    line-height: 1.12;
    margin: 0 0 8px 0;
    padding: 0;
    letter-spacing: -0.015em;
}
.hero p {
    color: #d7e8f9;
    margin: 0;
    font-size: 0.96rem;
    line-height: 1.5;
    max-width: 720px;
}
.chips { margin-top: 15px; display: flex; flex-wrap: wrap; gap: 7px; }
.chip {
    display: inline-flex;
    align-items: center;
    background: rgba(255, 255, 255, 0.10);
    backdrop-filter: blur(6px);
    border: 1px solid rgba(255, 255, 255, 0.18);
    color: #f1f7fd;
    border-radius: 8px;
    padding: 4px 11px;
    font-size: 0.76rem;
    font-weight: 500;
}
.hero-highlights {
    flex: 0.95;
    min-width: 260px;
    display: grid;
    grid-template-columns: 1fr;
    gap: 9px;
}
.hl-box {
    background: rgba(255, 255, 255, 0.09);
    backdrop-filter: blur(8px);
    border: 1px solid rgba(255, 255, 255, 0.16);
    border-left: 3px solid #38bdf8;
    border-radius: 12px;
    padding: 10px 14px;
}
.hl-box.warm { border-left-color: #fbbf24; }
.hl-box.mint { border-left-color: #34d399; }
.hl-k { font-size: 0.70rem; text-transform: uppercase; letter-spacing: 0.07em; color: #b6d4f2; font-weight: 600; }
.hl-v { font-size: 0.94rem; color: #ffffff; font-weight: 600; margin-top: 2px; font-variant-numeric: tabular-nums; }

/* Pestañas tipo píldora moderna */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    flex-wrap: wrap;
    background: rgba(255, 255, 255, 0.85);
    backdrop-filter: blur(8px);
    padding: 6px;
    border-radius: 14px;
    border: 1px solid #d5e0ee;
    box-shadow: 0 4px 14px rgba(15, 39, 68, 0.05);
    margin-bottom: 16px;
}
.stTabs [data-baseweb="tab"] {
    background: transparent;
    border-radius: 10px;
    padding: 9px 18px;
    font-weight: 600;
    font-size: 0.87rem;
    color: #3e526a;
    border: none !important;
    transition: all 0.18s ease;
}
.stTabs [data-baseweb="tab"]:hover {
    background: #eaf1f9;
    color: #091e3a;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #0b2447 0%, #194c84 100%) !important;
    color: #ffffff !important;
    box-shadow: 0 4px 12px rgba(11, 36, 71, 0.22);
}
.stTabs [data-baseweb="tab-highlight"] { display: none; }

/* Contenedores con elevación */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255, 255, 255, 0.96);
    border: 1px solid #d9e3ef !important;
    border-radius: 16px !important;
    box-shadow: 0 4px 16px rgba(15, 39, 68, 0.045);
    padding: 8px 10px;
    transition: box-shadow 0.2s ease, border-color 0.2s ease;
}
div[data-testid="stVerticalBlockBorderWrapper"]:hover {
    box-shadow: 0 8px 24px rgba(15, 39, 68, 0.08);
    border-color: #c2d2e6 !important;
}

/* KPI Cards con icono y hover suave */
.kpi {
    position: relative;
    background: #ffffff;
    border: 1px solid #d9e3ef;
    border-radius: 15px;
    padding: 16px 18px 15px 18px;
    height: 100%;
    box-shadow: 0 3px 10px rgba(15, 39, 68, 0.04);
    margin-bottom: 6px;
    overflow: hidden;
    transition: transform 0.18s ease, box-shadow 0.18s ease;
}
.kpi:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 22px rgba(15, 39, 68, 0.08);
}
.kpi::before {
    content: "";
    position: absolute;
    left: 0; top: 0; bottom: 0;
    width: 4px;
    background: #1d63b8;
}
.kpi.accent-rojo::before { background: #d9483b; }
.kpi.accent-morado::before { background: #6d4aff; }
.kpi.accent-verde::before { background: #138a72; }
.kpi-top { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
.kpi .lab {
    color: #516278;
    font-size: 0.73rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.055em;
}
.kpi-ico {
    font-size: 1.05rem;
    background: #eff5fc;
    border-radius: 8px;
    width: 30px; height: 30px;
    display: inline-flex; align-items: center; justify-content: center;
}
.kpi .val {
    color: #091e3a;
    font-size: 1.8rem;
    font-weight: 700;
    line-height: 1.18;
    margin: 7px 0 5px 0;
    font-variant-numeric: tabular-nums;
}
.kpi .sub {
    display: inline-block;
    font-size: 0.76rem;
    font-weight: 600;
    padding: 2px 8px;
    border-radius: 6px;
    line-height: 1.35;
}
.sub.up { background: #fef1ef; color: #b93327; }
.sub.down { background: #eef6ff; color: #16529a; }
.sub.neu { background: #f1f5f9; color: #47586e; }

/* Encabezado interno de tarjetas */
.card-head {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 10px;
    margin-bottom: 6px;
}
.card-title {
    font-family: 'Newsreader', Georgia, serif;
    font-weight: 700;
    color: #091e3a;
    font-size: 1.14rem;
    line-height: 1.22;
    margin: 0;
}
.card-note {
    color: #5b6d82;
    font-size: 0.80rem;
    margin-top: 2px;
    margin-bottom: 8px;
    line-height: 1.38;
}
.card-tag {
    background: #eef4fb;
    color: #1d579c;
    border: 1px solid #d4e3f5;
    border-radius: 999px;
    padding: 2px 9px;
    font-size: 0.69rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    white-space: nowrap;
}

.section-label {
    font-size: 0.73rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #425a75;
    margin: 8px 0 6px 2px;
}

/* Ficha de provincia */
.prov-banner {
    background: linear-gradient(120deg, #0b2242 0%, #164478 100%);
    color: #ffffff;
    border-radius: 16px;
    padding: 18px 22px;
    margin-bottom: 14px;
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 14px;
    box-shadow: 0 8px 20px rgba(11, 34, 66, 0.14);
}
.prov-name {
    font-family: 'Newsreader', Georgia, serif;
    font-size: 1.55rem;
    font-weight: 700;
    line-height: 1.15;
}
.prov-sub { font-size: 0.84rem; color: #c7def5; margin-top: 3px; }
.prov-pills { display: flex; flex-wrap: wrap; gap: 8px; }
.prov-pill {
    background: rgba(255, 255, 255, 0.12);
    border: 1px solid rgba(255, 255, 255, 0.20);
    border-radius: 10px;
    padding: 7px 12px;
    font-size: 0.78rem;
    color: #e6f1fc;
}
.prov-pill strong { display: block; font-size: 0.96rem; color: #ffffff; font-variant-numeric: tabular-nums; }

/* Rayas climáticas (Warming Stripes) */
.stripes-wrap {
    margin-top: 4px;
    background: #f8fafd;
    border: 1px solid #e1e9f3;
    border-radius: 12px;
    padding: 10px 12px;
}
.stripes-bar {
    display: flex;
    height: 40px;
    border-radius: 8px;
    overflow: hidden;
    border: 1px solid rgba(15, 39, 68, 0.08);
}
.stripe-cell { flex: 1; height: 100%; }
.stripes-legend {
    display: flex;
    justify-content: space-between;
    font-size: 0.72rem;
    color: #5b6d82;
    margin-top: 5px;
    font-variant-numeric: tabular-nums;
}

/* Gauge card de alerta */
.gauge-card {
    background: #ffffff;
    border: 1px solid #d9e3ef;
    border-radius: 16px;
    padding: 16px 18px 14px 18px;
    text-align: center;
    box-shadow: 0 4px 14px rgba(15, 39, 68, 0.05);
}
.gauge-badge {
    display: inline-block;
    border-radius: 999px;
    padding: 4px 12px;
    font-size: 0.74rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin-top: 4px;
}

/* Pipeline metodológico y autores */
.pipe-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(175px, 1fr));
    gap: 10px;
    margin: 10px 0 14px 0;
}
.pipe-step {
    background: linear-gradient(180deg, #f8fbff 0%, #eff5fc 100%);
    border: 1px solid #d6e3f3;
    border-top: 3px solid #1d63b8;
    border-radius: 12px;
    padding: 12px 13px;
}
.pipe-num { font-size: 0.70rem; font-weight: 700; color: #1d63b8; text-transform: uppercase; letter-spacing: 0.07em; }
.pipe-t { font-size: 0.90rem; font-weight: 700; color: #091e3a; margin: 3px 0; }
.pipe-d { font-size: 0.78rem; color: #516278; line-height: 1.38; }

.author-card {
    display: flex;
    align-items: center;
    gap: 12px;
    background: #f8fbff;
    border: 1px solid #dce6f3;
    border-radius: 12px;
    padding: 10px 12px;
    margin-bottom: 8px;
}
.avatar {
    width: 38px; height: 38px;
    border-radius: 50%;
    background: linear-gradient(135deg, #0b2447 0%, #1d63b8 100%);
    color: #ffffff;
    font-weight: 700;
    font-size: 0.82rem;
    display: inline-flex; align-items: center; justify-content: center;
    flex-shrink: 0;
}
.author-name { font-size: 0.88rem; font-weight: 600; color: #091e3a; }
.author-role { font-size: 0.75rem; color: #5b6d82; }

div[data-testid="stForm"] {
    border: 1px solid #d9e3ef;
    border-radius: 14px;
    background: #f9fbfe;
    padding: 14px 16px;
}
.acad-footer {
    margin-top: 26px;
    padding: 14px 4px 0 4px;
    border-top: 1px solid #d4dfec;
    color: #5a6b80;
    font-size: 0.78rem;
    display: flex;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 8px;
}
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Datos y modelo
# ---------------------------------------------------------------------------
@st.cache_data
def leer(nombre: str) -> pd.DataFrame:
    """Carga un archivo CSV de la carpeta datos/."""
    return pd.read_csv(BASE / "datos" / f"{nombre}.csv", encoding="utf-8-sig")


@st.cache_resource
def cargar_modelo():
    """Carga el clasificador entrenado de heladas y sus metadatos."""
    ruta = BASE / "modelo" / "modelo_heladas.pkl"
    info_ruta = BASE / "modelo" / "info_modelo_heladas.json"
    if not (ruta.exists() and info_ruta.exists()):
        return None, None
    with open(info_ruta, encoding="utf-8") as f:
        return joblib.load(ruta), json.load(f)


prov = leer("provincias")
mensual = leer("resumen_mensual")
anual = leer("resumen_anual")
tend = leer("tendencias").set_index("provincia")
pron = leer("pronostico_temperatura")
prob_mes = leer("probabilidad_helada_mes")
manana = leer("prediccion_manana")
metricas = leer("metricas_modelos")
importancia = leer("importancia_variables")
pron["fecha"] = pd.to_datetime(pron["fecha"])

ORDEN = list(prov.sort_values("altitud", ascending=False)["provincia"])
P = prov.set_index("provincia")


# ---------------------------------------------------------------------------
# Utilidades visuales
# ---------------------------------------------------------------------------
def estilo(fig: go.Figure, alto: int = 350, leyenda: bool = True) -> go.Figure:
    """Aplica estilo visual uniforme y legible a figuras Plotly."""
    fig.update_layout(
        template="simple_white",
        height=alto,
        margin=dict(l=12, r=12, t=30 if leyenda else 12, b=10),
        font=dict(family="Inter, sans-serif", size=12, color="#243244"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=leyenda,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title=None, font=dict(size=11.5)),
        hoverlabel=dict(bgcolor="#ffffff", bordercolor="#cbd5e1", font=dict(color="#091e3a", size=12)),
    )
    fig.update_xaxes(showgrid=False, linecolor="#cbd5e1", tickfont=dict(color="#47586e"))
    fig.update_yaxes(gridcolor="#ebf0f7", linecolor="#cbd5e1", tickfont=dict(color="#47586e"), zeroline=False)
    return fig


def kpi(col, etiqueta: str, valor: str, sub: str = "", tipo: str = "neu", acento: str = "", icono: str = "📊"):
    """Renderiza una tarjeta KPI estilizada con icono y acento lateral."""
    clase = f"kpi {acento}".strip()
    col.markdown(
        f'<div class="{clase}">'
        f'<div class="kpi-top"><span class="lab">{etiqueta}</span><span class="kpi-ico">{icono}</span></div>'
        f'<div class="val">{valor}</div>'
        f'<div class="sub {tipo}">{sub}</div></div>',
        unsafe_allow_html=True,
    )


def titulo(texto: str, nota: str = "", etiqueta: str = ""):
    """Renderiza encabezado de tarjeta con título editorial y chip de categoría."""
    tag_html = f'<span class="card-tag">{etiqueta}</span>' if etiqueta else ""
    nota_html = f'<div class="card-note">{nota}</div>' if nota else ""
    st.markdown(
        f'<div class="card-head"><div class="card-title">{texto}</div>{tag_html}</div>{nota_html}',
        unsafe_allow_html=True,
    )


def formato_p(valor: float) -> str:
    """Formatea p-valores Mann-Kendall en notación estándar."""
    return "p < 0.001" if valor < 0.001 else f"p = {valor:.3f}"


def color_anomalia(z: float) -> str:
    """Mapea anomalía estandarizada (-2..+2) a paleta térmica azul-blanco-rojo."""
    t = max(-1.0, min(1.0, z / 1.8))
    if t >= 0:
        r, g, b = 225, int(235 - 165 * t), int(235 - 180 * t)
    else:
        u = -t
        r, g, b = int(232 - 190 * u), int(238 - 135 * u), 232
    return f"rgb({r},{g},{b})"


def franjas_climaticas(serie_anual: pd.DataFrame, etiqueta_titulo: str):
    """Dibuja franjas climáticas (estilo Ed Hawkins) para anomalías térmicas 1990–2025."""
    s = serie_anual.sort_index()
    anom = s - s.mean()
    std = float(anom.std()) or 1.0
    celdas = "".join(
        f'<div class="stripe-cell" title="{int(yr)}: {val:+.2f} °C respecto al promedio" '
        f'style="background:{color_anomalia(val / std)}"></div>'
        for yr, val in anom.items()
    )
    st.markdown(
        f'<div class="stripes-wrap">'
        f'<div style="font-size:0.76rem;font-weight:600;color:#243244;margin-bottom:6px;">{etiqueta_titulo}</div>'
        f'<div class="stripes-bar">{celdas}</div>'
        f'<div class="stripes-legend"><span>{int(s.index.min())} (más frío en azul)</span>'
        f'<span>Anomalía de T. media anual</span><span>{int(s.index.max())} (más cálido en rojo)</span></div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def mapa(tabla: pd.DataFrame, color: str, tam: str, escala, rango, etiqueta: str, alto: int = 415) -> go.Figure:
    """Genera mapa interactivo sobre Carto Positron."""
    fig = px.scatter_map(
        tabla, lat="latitud", lon="longitud", color=color, size=tam, size_max=25,
        hover_name="provincia",
        hover_data={"capital": True, color: ":.1f", "latitud": False, "longitud": False, tam: False},
        color_continuous_scale=escala, range_color=rango, zoom=6.1,
        center=dict(lat=-15.2, lon=-69.9), map_style="carto-positron",
        labels={color: etiqueta, "capital": "Capital"},
    )
    fig.update_layout(
        height=alto, margin=dict(l=0, r=0, t=0, b=0),
        coloraxis_colorbar=dict(title=etiqueta, thickness=12, len=0.72, tickfont=dict(size=11)),
        hoverlabel=dict(bgcolor="#ffffff", bordercolor="#cbd5e1", font=dict(color="#091e3a")),
    )
    return fig


def climograma(m: pd.DataFrame, alto: int = 335) -> go.Figure:
    """Genera diagrama termopluviométrico con relleno térmico y umbral 0 °C."""
    fig = go.Figure()
    fig.add_bar(
        x=m["mes_nombre"], y=m["lluvia"], name="Precipitación (mm)",
        marker_color=VERDE, opacity=0.26, yaxis="y2",
        hovertemplate="%{x}: %{y:.1f} mm<extra></extra>",
    )
    fig.add_scatter(
        x=m["mes_nombre"], y=m["tmax"], name="Temp. máxima (°C)",
        mode="lines+markers", line=dict(color=ROJO, width=2.8), marker=dict(size=6.5),
        hovertemplate="%{x}: %{y:.1f} °C<extra></extra>",
    )
    fig.add_scatter(
        x=m["mes_nombre"], y=m["tmin"], name="Temp. mínima (°C)",
        mode="lines+markers", line=dict(color=AZUL, width=2.8), marker=dict(size=6.5),
        fill="tonexty", fillcolor="rgba(29, 99, 184, 0.08)",
        hovertemplate="%{x}: %{y:.1f} °C<extra></extra>",
    )
    fig.add_hline(y=0, line_dash="dot", line_color=GRIS, annotation_text="Umbral 0 °C", annotation_position="bottom right")
    fig.update_layout(
        yaxis=dict(title="Temperatura (°C)"),
        yaxis2=dict(title="Precipitación (mm)", overlaying="y", side="right", showgrid=False),
    )
    return estilo(fig, alto)


def promedio_mensual(filtro=None) -> pd.DataFrame:
    """Calcula promedios mensuales históricos regionalmente o por provincia."""
    d = mensual if filtro is None else mensual[mensual["provincia"] == filtro]
    m = d.groupby("mes")[["tmax", "tmin", "lluvia"]].mean().reset_index()
    m["mes_nombre"] = m["mes"].map(lambda x: MESES[x - 1])
    return m


def tarjeta_gauge_alerta(prob: float, encabezado: str, subtitulo: str):
    """Dibuja un medidor semicircular SVG de riesgo de helada (0–100 %)."""
    if prob > 70:
        color, bg_badge, nivel = "#c0392b", "#fdecea", "RIESGO ALTO"
    elif prob >= 30:
        color, bg_badge, nivel = "#d97706", "#fef3c7", "RIESGO MEDIO"
    else:
        color, bg_badge, nivel = "#0f766e", "#e6f7f4", "RIESGO BAJO"

    p_clip = max(0.0, min(100.0, prob))
    longitud_arco = 220.0
    lleno = longitud_arco * (p_clip / 100.0)
    st.markdown(
        f"""
        <div class="gauge-card">
          <div style="font-size:0.74rem;font-weight:700;letter-spacing:0.06em;text-transform:uppercase;color:#516278;">
            {encabezado}
          </div>
          <svg viewBox="0 0 180 105" style="width:100%;max-width:210px;margin:4px auto 0 auto;display:block;">
            <path d="M 20 90 A 70 70 0 0 1 160 90" fill="none" stroke="#e5edf6" stroke-width="14" stroke-linecap="round"/>
            <path d="M 20 90 A 70 70 0 0 1 160 90" fill="none" stroke="{color}" stroke-width="14"
                  stroke-linecap="round" stroke-dasharray="{lleno:.1f} {longitud_arco:.1f}"/>
            <text x="90" y="76" text-anchor="middle" font-family="Inter,sans-serif" font-size="28"
                  font-weight="700" fill="#091e3a">{prob:.0f}%</text>
            <text x="90" y="94" text-anchor="middle" font-family="Inter,sans-serif" font-size="10"
                  font-weight="600" fill="#5b6d82">Probabilidad de helada</text>
          </svg>
          <span class="gauge-badge" style="background:{bg_badge};color:{color};">{nivel}</span>
          <div style="font-size:0.78rem;color:#5b6d82;margin-top:6px;">{subtitulo}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Encabezado institucional + hallazgos clave
# ---------------------------------------------------------------------------
reg_anual = anual.groupby("anio")[["tmin", "tmax", "tmed", "heladas", "lluvia"]].mean()
ini, fin = int(reg_anual.index.min()), int(reg_anual.index.max())
cambio_tmin = reg_anual.loc[reg_anual.index >= fin - 4, "tmin"].mean() - reg_anual.loc[reg_anual.index <= ini + 4, "tmin"].mean()
prov_max_hel = prov.loc[prov["heladas_anio"].idxmax()]
clf_all = metricas[metricas["tarea"] == "Predicción de heladas"].set_index("modelo")
mejor_clf = clf_all.drop(index="Persistencia (línea base)", errors="ignore")["F1"].idxmax()

st.markdown(f"""
<div class="hero">
  <div class="hero-grid">
    <div class="hero-main">
      <div class="hero-badge">🎓 UNA Puno · Ingeniería de Sistemas · Visualización de Datos</div>
      <h1>❄️ Observatorio Climático de la Región Puno</h1>
      <p>Plataforma interactiva de análisis espacio-temporal (1990–2025) sobre las 13 provincias del altiplano y vertiente oriental, con diagnóstico de tendencias Mann-Kendall, proyecciones térmicas 2026 y alerta temprana de heladas.</p>
      <div class="chips">
        <span class="chip">13 provincias</span>
        <span class="chip">NASA POWER · MERRA-2</span>
        <span class="chip">36 años de registros</span>
        <span class="chip">SARIMA &amp; Holt-Winters</span>
        <span class="chip">Machine Learning</span>
      </div>
    </div>
    <div class="hero-highlights">
      <div class="hl-box warm">
        <div class="hl-k">Señal térmica regional ({ini}–{fin})</div>
        <div class="hl-v">{cambio_tmin:+.2f} °C en temp. mínima nocturna</div>
      </div>
      <div class="hl-box">
        <div class="hl-k">Provincia más expuesta a heladas</div>
        <div class="hl-v">{prov_max_hel['provincia']} · {prov_max_hel['heladas_anio']:.0f} días/año ({prov_max_hel['altitud']:,.0f} m)</div>
      </div>
      <div class="hl-box mint">
        <div class="hl-k">Rendimiento del modelo ({mejor_clf})</div>
        <div class="hl-v">Exactitud {clf_all.loc[mejor_clf, 'Exactitud'] * 100:.1f} % · AUC-ROC {clf_all.loc[mejor_clf, 'AUC']:.3f}</div>
      </div>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Panorama regional",
    "📍 Análisis provincial",
    "🔮 Pronóstico y heladas",
    "📈 Power BI",
    "ℹ️ Metodología y equipo",
])

# ---------------------------------------------------------------------------
# 1. Panorama regional
# ---------------------------------------------------------------------------
with tab1:
    c1, c2, c3, c4 = st.columns(4)
    kpi(c1, "Temp. mínima media", f"{prov['tmin'].mean():.1f} °C",
        f"{cambio_tmin:+.2f} °C ({ini}–{ini + 4} vs {fin - 4}–{fin})",
        "up" if cambio_tmin > 0 else "down", "", "🌡️")
    kpi(c2, "Temp. máxima media", f"{prov['tmax'].mean():.1f} °C",
        f"Amplitud térmica: {prov['amplitud'].mean():.1f} °C/día",
        "neu", "accent-rojo", "☀️")
    kpi(c3, "Frecuencia de heladas", f"{prov['heladas_anio'].mean():.0f} días/año",
        f"Máximo: {prov_max_hel['provincia']} ({prov_max_hel['heladas_anio']:.0f} d)",
        "neu", "accent-morado", "❄️")
    kpi(c4, "Precipitación anual", f"{prov['lluvia_anual'].mean():,.0f} mm",
        f"Máximo: {prov.loc[prov['lluvia_anual'].idxmax(), 'provincia']} ({prov['lluvia_anual'].max():,.0f} mm)",
        "neu", "accent-verde", "🌧️")
    st.write("")

    with st.container(border=True):
        franjas_climaticas(reg_anual["tmed"], "Franjas climáticas regionales de Puno (1990–2025) · Visualización inspirada en Ed Hawkins")
    st.write("")

    izq, der = st.columns([1.1, 1])
    with izq:
        with st.container(border=True):
            titulo("Mapa térmico y de heladas", "Color: temperatura mínima · Tamaño: días con helada/año", "Cartografía")
            st.plotly_chart(mapa(prov, "tmin", "heladas_anio", "RdBu_r", None, "T. mín (°C)"),
                            width="stretch", config=SIN_BARRA)
    with der:
        with st.container(border=True):
            titulo("Régimen termopluviométrico regional", "Promedio mensual 1990–2025 de las 13 provincias", "Climograma")
            st.plotly_chart(climograma(promedio_mensual(), 415), width="stretch", config=SIN_BARRA)

    st.write("")
    izq, der = st.columns(2)
    with izq:
        with st.container(border=True):
            titulo("Rango térmico por provincia (T. mín vs T. máx)",
                   "Diagrama tipo mancuerna ordenado por altitud · Longitud de la línea = amplitud diaria", "Comparativo")
            df_db = prov.sort_values("altitud", ascending=True)
            fig = go.Figure()
            for _, r in df_db.iterrows():
                fig.add_scatter(
                    x=[r["tmin"], r["tmax"]], y=[r["provincia"], r["provincia"]],
                    mode="lines", line=dict(color="#b8c9dc", width=4), showlegend=False, hoverinfo="skip",
                )
            fig.add_scatter(
                x=df_db["tmin"], y=df_db["provincia"], mode="markers", name="Temp. mínima (°C)",
                marker=dict(color=AZUL, size=10, line=dict(color="#ffffff", width=1.5)),
                hovertemplate="%{y} · T. mín: %{x:.1f} °C<extra></extra>",
            )
            fig.add_scatter(
                x=df_db["tmax"], y=df_db["provincia"], mode="markers", name="Temp. máxima (°C)",
                marker=dict(color=ROJO, size=10, line=dict(color="#ffffff", width=1.5)),
                hovertemplate="%{y} · T. máx: %{x:.1f} °C<extra></extra>",
            )
            fig.add_vline(x=0, line_dash="dot", line_color=GRIS)
            fig.update_xaxes(title="Temperatura media (°C)")
            st.plotly_chart(estilo(fig, 430), width="stretch", config=SIN_BARRA)
    with der:
        with st.container(border=True):
            titulo("Altitud vs. incidencia de heladas por zona",
                   "Tamaño proporcional a la precipitación anual (mm)", "Gradiente andino")
            fig = px.scatter(
                prov, x="altitud", y="heladas_anio", color="zona", size="lluvia_anual", size_max=28,
                hover_name="provincia", color_discrete_map=ZONA_COLORES,
                labels={"altitud": "Altitud de celda (m s. n. m.)", "heladas_anio": "Heladas (días/año)", "zona": "Zona"},
            )
            fig.update_traces(marker=dict(line=dict(color="#ffffff", width=1.5), opacity=0.88))
            st.plotly_chart(estilo(fig, 430), width="stretch", config=SIN_BARRA)

    st.write("")
    izq, der = st.columns(2)
    with izq:
        with st.container(border=True):
            titulo("Matriz térmica mensual por provincia",
                   "Ordenada por altitud descendente · Azul < 0 °C · Rojo > 0 °C", "Estacionalidad")
            mat = mensual.groupby(["provincia", "mes"])["tmin"].mean().unstack().reindex(ORDEN)
            mat.columns = MESES
            fig = px.imshow(mat.round(1), text_auto=True, color_continuous_scale="RdBu_r",
                            color_continuous_midpoint=0, aspect="auto", labels=dict(color="°C"))
            fig.update_traces(textfont_size=9.5)
            st.plotly_chart(estilo(fig, 420, False).update_layout(coloraxis_showscale=False),
                            width="stretch", config=SIN_BARRA)
    with der:
        with st.container(border=True):
            z = np.polyfit(reg_anual.index, reg_anual["tmin"], 1)
            titulo(f"Evolución interanual regional ({ini}–{fin})",
                   f"Tendencia lineal en temp. mínima: {z[0] * 10:+.2f} °C/década", "Serie histórica")
            fig = go.Figure()
            fig.add_bar(x=reg_anual.index, y=reg_anual["heladas"], name="Heladas (días/año)",
                        marker_color=MORADO, opacity=0.28, yaxis="y2")
            fig.add_scatter(x=reg_anual.index, y=reg_anual["tmin"], name="Temp. mínima (°C)",
                            mode="lines+markers", line=dict(color=AZUL, width=2.8), marker=dict(size=5),
                            fill="tozeroy", fillcolor="rgba(29, 99, 184, 0.08)")
            fig.add_scatter(x=reg_anual.index, y=np.polyval(z, reg_anual.index), name="Tendencia lineal",
                            line=dict(color=AZUL_OSC, dash="dash", width=2.2))
            fig.update_layout(yaxis=dict(title="Temp. mínima (°C)"),
                              yaxis2=dict(title="Días con helada", overlaying="y", side="right", showgrid=False))
            st.plotly_chart(estilo(fig, 420), width="stretch", config=SIN_BARRA)

    with st.expander("📋 Ver tabla estadística comparativa de las 13 provincias (1990–2025)"):
        resumen_tbl = prov.set_index("provincia").loc[ORDEN].join(tend[["tmin_decada", "tmin_significativa"]]).reset_index()
        resumen_tbl = resumen_tbl[[
            "provincia", "zona", "altitud", "tmin", "tmax", "amplitud",
            "heladas_anio", "lluvia_anual", "tmin_decada", "tmin_significativa",
        ]]
        st.dataframe(
            resumen_tbl, hide_index=True, width="stretch",
            column_config={
                "provincia": st.column_config.TextColumn("Provincia"),
                "zona": st.column_config.TextColumn("Zona"),
                "altitud": st.column_config.NumberColumn("Altitud (m)", format="%,.0f"),
                "tmin": st.column_config.NumberColumn("T. mín (°C)", format="%.1f"),
                "tmax": st.column_config.NumberColumn("T. máx (°C)", format="%.1f"),
                "amplitud": st.column_config.NumberColumn("Amplitud (°C)", format="%.1f"),
                "heladas_anio": st.column_config.NumberColumn("Heladas/año", format="%.0f d"),
                "lluvia_anual": st.column_config.NumberColumn("Lluvia (mm)", format="%,.0f"),
                "tmin_decada": st.column_config.NumberColumn("Δ T. mín/década", format="%+.2f °C"),
                "tmin_significativa": st.column_config.TextColumn("Tend. sig."),
            },
        )

# ---------------------------------------------------------------------------
# 2. Análisis provincial
# ---------------------------------------------------------------------------
with tab2:
    p = st.selectbox("Selecciona una provincia para explorar su perfil climático", ORDEN,
                     index=ORDEN.index("San Román") if "San Román" in ORDEN else 0, key="prov_tab2")
    f, t = P.loc[p], tend.loc[p]

    st.markdown(f"""
    <div class="prov-banner">
      <div>
        <div class="prov-name">📍 Provincia de {p}</div>
        <div class="prov-sub">Capital: {f['capital']} · Ecorregión: {f['zona']}</div>
      </div>
      <div class="prov-pills">
        <div class="prov-pill">Altitud celda<strong>{f['altitud']:,.0f} m s. n. m.</strong></div>
        <div class="prov-pill">Temp. media<strong>{f['tmed']:.1f} °C</strong></div>
        <div class="prov-pill">Amplitud térmica<strong>{f['amplitud']:.1f} °C</strong></div>
        <div class="prov-pill">Humedad relativa<strong>{f['humedad']:.1f} %</strong></div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    def cambio_txt(valor: float, unidad: str, p_val: float, sig: str) -> str:
        etiqueta_sig = "sig." if sig == "Sí" else "no sig."
        return f"{valor:+.2f} {unidad}/década ({formato_p(p_val)}, {etiqueta_sig})"

    c1, c2, c3, c4 = st.columns(4)
    kpi(c1, "Temp. mínima promedio", f"{f['tmin']:.1f} °C",
        cambio_txt(t["tmin_decada"], "°C", t["tmin_p"], t["tmin_significativa"]),
        "up" if t["tmin_decada"] > 0 else "down", "", "🌡️")
    kpi(c2, "Temp. máxima promedio", f"{f['tmax']:.1f} °C",
        cambio_txt(t["tmax_decada"], "°C", t["tmax_p"], t["tmax_significativa"]),
        "up" if t["tmax_decada"] > 0 else "down", "accent-rojo", "☀️")
    kpi(c3, "Heladas por año", f"{f['heladas_anio']:.0f} días",
        cambio_txt(t["heladas_decada"], "días", t["heladas_p"], t["heladas_significativa"]),
        "down" if t["heladas_decada"] < 0 else "up", "accent-morado", "❄️")
    kpi(c4, "Precipitación anual", f"{f['lluvia_anual']:,.0f} mm",
        cambio_txt(t["lluvia_decada"], "mm", t["lluvia_p"], t["lluvia_significativa"]),
        "neu", "accent-verde", "🌧️")
    st.write("")

    a = anual[anual["provincia"] == p].sort_values("anio")
    with st.container(border=True):
        franjas_climaticas(a.set_index("anio")["tmed"], f"Franjas climáticas de {p} (1990–2025) · Anomalía anual de temperatura media")
    st.write("")

    izq, der = st.columns(2)
    with izq:
        with st.container(border=True):
            titulo("Régimen mensual característico", f"Climograma promedio 1990–2025 en {p}", "Climograma")
            st.plotly_chart(climograma(promedio_mensual(p)), width="stretch", config=SIN_BARRA)
    with der:
        with st.container(border=True):
            titulo("Serie interanual de temperaturas", "Líneas discontinuas: ajuste lineal del periodo 1990–2025", "Tendencia")
            fig = go.Figure()
            for v, c, n, fill_c in [
                ("tmax", ROJO, "Temp. máxima", "rgba(217, 72, 59, 0.08)"),
                ("tmin", AZUL, "Temp. mínima", "rgba(29, 99, 184, 0.08)"),
            ]:
                z = np.polyfit(a["anio"], a[v], 1)
                fig.add_scatter(x=a["anio"], y=a[v], name=n, mode="lines+markers",
                                line=dict(color=c, width=2.4), marker=dict(size=4.5),
                                fill="tozeroy" if v == "tmin" else None, fillcolor=fill_c)
                fig.add_scatter(x=a["anio"], y=np.polyval(z, a["anio"]), showlegend=False,
                                line=dict(color=c, dash="dash", width=1.8))
            fig.update_yaxes(title="Temperatura (°C)")
            st.plotly_chart(estilo(fig, 335), width="stretch", config=SIN_BARRA)

    st.write("")
    with st.container(border=True):
        prom_h = float(a["heladas"].mean())
        titulo(f"Heladas moderadas vs. severas por año en {p}",
               f"Promedio total: {prom_h:.1f} días/año · Heladas fuertes (< -5 °C aprox.): {f['heladas_fuertes_anio']:.1f} días/año",
               "Frecuencia")
        fig = go.Figure()
        normales = (a["heladas"] - a["heladas_fuertes"]).clip(lower=0)
        fig.add_bar(x=a["anio"], y=normales, name="Días con helada (< 0 °C)", marker_color="#7c63d6", opacity=0.82)
        fig.add_bar(x=a["anio"], y=a["heladas_fuertes"], name="Heladas fuertes", marker_color=AZUL_OSC, opacity=0.92)
        fig.add_hline(y=prom_h, line_dash="dash", line_color=ROJO,
                      annotation_text=f"Media: {prom_h:.1f} d", annotation_position="top right")
        fig.update_layout(barmode="stack", yaxis_title="Días por año")
        st.plotly_chart(estilo(fig, 300), width="stretch", config=SIN_BARRA)

# ---------------------------------------------------------------------------
# 3. Pronóstico y heladas
# ---------------------------------------------------------------------------
with tab3:
    p = st.selectbox("Provincia para pronóstico y modelado", ORDEN, key="prov_tab3")
    fila_m = manana.set_index("provincia").loc[p]

    izq, der = st.columns([1.05, 2.15])
    with izq:
        tarjeta_gauge_alerta(
            float(fila_m["probabilidad_helada"]),
            f"Alerta · {pd.to_datetime(fila_m['fecha']):%d/%m/%Y}",
            f"Estimación del modelo para {p}",
        )
        st.write("")
        c1, c2 = st.columns(2)
        kpi(c1, "Exactitud", f"{clf_all.loc[mejor_clf, 'Exactitud'] * 100:.1f} %", mejor_clf, "neu", "", "🎯")
        kpi(c2, "AUC-ROC", f"{clf_all.loc[mejor_clf, 'AUC']:.3f}", "Prueba 2024–2025", "neu", "accent-verde", "📈")
    with der:
        with st.container(border=True):
            titulo("Estacionalidad del riesgo de helada por mes",
                   f"Probabilidad media mensual que asigna el modelo en {p}", "Riesgo mensual")
            pm = prob_mes[prob_mes["provincia"] == p].sort_values("mes")
            fig = px.bar(
                pm, x="mes_nombre", y="probabilidad_helada",
                text=pm["probabilidad_helada"].map(lambda x: f"{x:.0f}%"),
                labels={"mes_nombre": "", "probabilidad_helada": "Probabilidad (%)"},
                color="probabilidad_helada", color_continuous_scale="YlOrRd", range_color=(0, 100),
            )
            fig.update_traces(textposition="outside", textfont_size=10.5)
            fig.update_layout(coloraxis_showscale=False)
            fig.update_yaxes(range=[0, 114], title="Probabilidad (%)")
            st.plotly_chart(estilo(fig, 325, False), width="stretch", config=SIN_BARRA)

    st.write("")
    with st.container(border=True):
        titulo(f"Pronóstico de temperatura mensual 2026 · {p}",
               "Línea sólida: observados (2022–2025) · Discontinua: pronóstico 2026 · Franja: intervalo de confianza del 95 %",
               "Series temporales")
        d = pron[pron["provincia"] == p]
        fig = go.Figure()
        for var, c, fill_c in [
            ("Temperatura máxima", ROJO, "rgba(217, 72, 59, 0.14)"),
            ("Temperatura mínima", AZUL, "rgba(29, 99, 184, 0.14)"),
        ]:
            real = d[(d["variable"] == var) & (d["tipo"] == "Real") & (d["fecha"] >= "2022-01-01")]
            pr = d[(d["variable"] == var) & (d["tipo"] == "Pronóstico")]
            fig.add_scatter(
                x=pd.concat([pr["fecha"], pr["fecha"][::-1]]),
                y=pd.concat([pr["limite_superior"], pr["limite_inferior"][::-1]]),
                fill="toself", fillcolor=fill_c, line=dict(width=0),
                showlegend=False, hoverinfo="skip",
            )
            fig.add_scatter(x=real["fecha"], y=real["valor"], name=var.replace("Temperatura", "Temp."),
                            line=dict(color=c, width=2.6))
            fig.add_scatter(x=pr["fecha"], y=pr["valor"], name=f"Pronóstico {var.split()[-1]}",
                            line=dict(color=c, dash="dash", width=2.6), mode="lines+markers", marker=dict(size=5))
        fig.add_vrect(x0=pd.Timestamp("2026-01-01"), x1=d["fecha"].max(),
                      fillcolor="#1d63b8", opacity=0.05, line_width=0)
        fig.add_hline(y=0, line_dash="dot", line_color=GRIS, annotation_text="Umbral helada (0 °C)",
                      annotation_position="bottom right")
        fig.update_yaxes(title="Temperatura (°C)")
        st.plotly_chart(estilo(fig, 370), width="stretch", config=SIN_BARRA)

    st.write("")
    izq, der = st.columns(2)
    with izq:
        with st.container(border=True):
            titulo("Comparativa de clasificadores de heladas",
                   "Desempeño sobre el conjunto de prueba independiente (2024–2025)", "Benchmark ML")
            clf_fig_df = clf_all[["Exactitud", "Precisión", "Sensibilidad", "F1"]].reset_index().melt(
                id_vars="modelo", var_name="Métrica", value_name="Valor"
            )
            fig = px.bar(
                clf_fig_df, x="Métrica", y="Valor", color="modelo", barmode="group",
                color_discrete_sequence=[GRIS, CIAN, AZUL, VERDE],
                labels={"Valor": "Puntaje (0–1)", "Métrica": ""},
            )
            fig.update_yaxes(range=[0.55, 1.0])
            st.plotly_chart(estilo(fig, 280), width="stretch", config=SIN_BARRA)

            st.markdown(f'<div class="section-label">Error de pronóstico térmico mensual en {p}</div>',
                        unsafe_allow_html=True)
            ts_tbl = metricas[(metricas["tarea"] == "Pronóstico de temperatura") & (metricas["provincia"] == p)][
                ["variable", "modelo", "MAE", "RMSE"]
            ]
            st.dataframe(
                ts_tbl, hide_index=True, width="stretch",
                column_config={
                    "variable": st.column_config.TextColumn("Variable"),
                    "modelo": st.column_config.TextColumn("Modelo"),
                    "MAE": st.column_config.NumberColumn("MAE (°C)", format="%.3f"),
                    "RMSE": st.column_config.NumberColumn("RMSE (°C)", format="%.3f"),
                },
            )
    with der:
        with st.container(border=True):
            titulo("Variables más influyentes en el modelo",
                   "Top 10 predictores que explican la ocurrencia de heladas", "Explicabilidad")
            top_imp = importancia.sort_values("importancia", ascending=True).tail(10)
            fig = px.bar(
                top_imp, x="importancia", y="variable", orientation="h",
                text=top_imp["importancia"].map(lambda x: f"{x * 100:.1f}%"),
                labels={"importancia": "Importancia relativa", "variable": ""},
                color="importancia", color_continuous_scale="Blues",
            )
            fig.update_traces(textposition="outside", textfont_size=10.5)
            fig.update_layout(coloraxis_showscale=False)
            fig.update_xaxes(range=[0, top_imp["importancia"].max() * 1.24], tickformat=".0%")
            st.plotly_chart(estilo(fig, 445, False), width="stretch", config=SIN_BARRA)

    st.write("")
    with st.container(border=True):
        with st.expander("🧪 Simulador interactivo: calcula el riesgo de helada ingresando los últimos 3 días"):
            modelo, info = cargar_modelo()
            if modelo is None:
                st.error("Falta el modelo en la carpeta modelo/.")
            else:
                dia = st.date_input("Fecha objetivo de predicción", value=date(2026, 7, 15), key="fecha_sim")
                clim = mensual[(mensual["provincia"] == p) & (mensual["mes"] == dia.month)][["tmax", "tmin"]].mean()
                st.caption(f"Valores iniciales cargados con promedios de {p} en {MESES[dia.month - 1]}. Ajusta según tus registros.")
                with st.form("simulador"):
                    entradas, cols = {}, st.columns(3)
                    for k, col in zip((1, 2, 3), cols):
                        col.markdown(f"**Hace {k} día{'s' if k > 1 else ''}** · {dia - timedelta(days=k):%d/%m/%Y}")
                        entradas[f"tmin_hace{k}"] = col.number_input("Temp. mínima (°C)", value=round(float(clim["tmin"]), 1), step=0.5, key=f"a{k}")
                        entradas[f"tmax_hace{k}"] = col.number_input("Temp. máxima (°C)", value=round(float(clim["tmax"]), 1), step=0.5, key=f"b{k}")
                        entradas[f"humedad_hace{k}"] = col.slider("Humedad (%)", 0, 100, int(round(P.loc[p, "humedad"])), key=f"c{k}")
                        entradas[f"viento_hace{k}"] = col.number_input("Viento máx. (km/h)", value=18.0, min_value=0.0, step=1.0, key=f"d{k}")
                        entradas[f"lluvia_hace{k}"] = col.number_input("Lluvia (mm)", value=0.0, min_value=0.0, step=0.5, key=f"e{k}")
                    enviado = st.form_submit_button("Calcular probabilidad de helada", type="primary")
                if enviado:
                    x = {
                        "mes_sin": np.sin(2 * np.pi * dia.month / 12),
                        "mes_cos": np.cos(2 * np.pi * dia.month / 12),
                        "doy_sin": np.sin(2 * np.pi * dia.timetuple().tm_yday / 365.25),
                        "doy_cos": np.cos(2 * np.pi * dia.timetuple().tm_yday / 365.25),
                        "altitud": P.loc[p, "altitud"],
                        "latitud": P.loc[p, "latitud"],
                        "longitud": P.loc[p, "longitud"],
                        "amplitud_hace1": entradas["tmax_hace1"] - entradas["tmin_hace1"],
                        **entradas,
                    }
                    for v in ["tmin", "tmax", "humedad", "viento", "lluvia"]:
                        x[f"{v}_prom7"] = np.mean([entradas[f"{v}_hace{k}"] for k in (1, 2, 3)])
                    ps = float(modelo.predict_proba(pd.DataFrame([x])[info["variables_entrada"]])[0, 1]) * 100
                    st.write("")
                    tarjeta_gauge_alerta(ps, f"Simulación · {p} · {dia:%d/%m/%Y}",
                                         "Estimación académica; no reemplaza los avisos oficiales del SENAMHI.")

    st.write("")
    with st.container(border=True):
        titulo("Mapa regional de alerta de helada para el día siguiente",
               "Probabilidad estimada en las 13 capitales provinciales", "Alerta espacial")
        st.plotly_chart(mapa(manana.assign(tam=14), "probabilidad_helada", "tam", "YlOrRd", (0, 100), "Prob. (%)", 400),
                        width="stretch", config=SIN_BARRA)

# ---------------------------------------------------------------------------
# 4. Power BI
# ---------------------------------------------------------------------------
with tab4:
    with st.container(border=True):
        if POWERBI_URL:
            titulo("Dashboard interactivo en Power BI", "Integración pública desde Power BI Service", "BI")
            components.iframe(POWERBI_URL, height=760, scrolling=True)
            st.markdown(f"[Abrir el dashboard de Power BI en pantalla completa ↗]({POWERBI_URL})")
        else:
            titulo("Integración con Power BI Service", "Enlace público pendiente de configuración", "BI")
            st.info(
                "El informe de Power BI aparecerá incrustado en esta sección cuando se publique en la web "
                "y se pegue el enlace en la variable `POWERBI_URL` de `app.py`."
            )

# ---------------------------------------------------------------------------
# 5. Metodología y equipo
# ---------------------------------------------------------------------------
with tab5:
    _, info_mod = cargar_modelo()
    with st.container(border=True):
        titulo("Flujo metodológico de investigación",
               "Arquitectura analítica desde el dato satelital hasta la predicción operativa", "Pipeline")
        st.markdown("""
        <div class="pipe-grid">
          <div class="pipe-step">
            <div class="pipe-num">Etapa 01 · Datos</div>
            <div class="pipe-t">NASA POWER MERRA-2</div>
            <div class="pipe-d">Series diarias 1990–2025 de T. máx, T. mín, T. med, lluvia, viento y humedad en las 13 capitales.</div>
          </div>
          <div class="pipe-step">
            <div class="pipe-num">Etapa 02 · Tendencias</div>
            <div class="pipe-t">Mann-Kendall &amp; Sen</div>
            <div class="pipe-d">Evaluación no paramétrica de significancia estadística y magnitud decadal del cambio climático.</div>
          </div>
          <div class="pipe-step">
            <div class="pipe-num">Etapa 03 · Pronóstico</div>
            <div class="pipe-t">Holt-Winters &amp; SARIMA</div>
            <div class="pipe-d">Modelado estacional de series mensuales para proyectar temperaturas 2026 con IC del 95 %.</div>
          </div>
          <div class="pipe-step">
            <div class="pipe-num">Etapa 04 · ML Heladas</div>
            <div class="pipe-t">Clasificación supervisada</div>
            <div class="pipe-d">Entrenamiento 1990–2023 y prueba 2024–2025 para predecir eventos con T. mín &lt; 0 °C.</div>
          </div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    izq, der = st.columns([1.35, 1])
    with izq:
        with st.container(border=True):
            titulo("Notas técnicas y alcance del estudio", "Consideraciones científicas y limitaciones", "Documentación")
            st.markdown("""
- **Definición operativa de helada:** Se considera evento de helada todo día con temperatura mínima a 2 m del suelo estrictamente menor a **0 °C**.
- **Validación temporal estricta:** Para evitar fuga de datos (*data leakage*), los modelos de aprendizaje automático fueron entrenados exclusivamente con el bloque **1990–2023** y evaluados sobre el periodo **2024–2025**.
- **Resolución espacial (limitación):** La grilla MERRA-2 posee una resolución aproximada de **55 × 65 km**; por ello, algunas provincias cercanas comparten celda climática y no reflejan microclimas puntuales de quebrada o ladera.
""")
    with der:
        with st.container(border=True):
            titulo("Equipo de investigación", "Universidad Nacional del Altiplano – Puno", "Autores")
            st.markdown("""
            <div class="author-card">
              <div class="avatar">GL</div>
              <div><div class="author-name">Limache Mamani, Garen Nicole</div>
              <div class="author-role">Ing. de Sistemas · UNA Puno</div></div>
            </div>
            <div class="author-card">
              <div class="avatar">KM</div>
              <div><div class="author-name">Mendoza Pari, Kenyo</div>
              <div class="author-role">Ing. de Sistemas · UNA Puno</div></div>
            </div>
            <div class="author-card">
              <div class="avatar">FV</div>
              <div><div class="author-name">Vilchez Copa, Fiorela Maryori</div>
              <div class="author-role">Ing. de Sistemas · UNA Puno</div></div>
            </div>
            """, unsafe_allow_html=True)
            if info_mod:
                mp = info_mod.get("metricas_prueba", {})
                st.caption(
                    f"Modelo activo: {info_mod.get('modelo', 'N/D')} · "
                    f"{len(info_mod.get('variables_entrada', []))} variables · "
                    f"Exactitud {mp.get('Exactitud', 0):.3f} · F1 {mp.get('F1', 0):.3f} · AUC {mp.get('AUC', 0):.3f}"
                )

st.markdown("""
<div class="acad-footer">
  <span>❄️ Observatorio Climático de la Región Puno · Universidad Nacional del Altiplano – Puno</span>
  <span>Visualización de Datos · Fuente: NASA POWER (MERRA-2) · 1990–2025</span>
</div>
""", unsafe_allow_html=True)
