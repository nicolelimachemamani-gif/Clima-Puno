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
AZUL, AZUL_OSC, ROJO, VERDE, MORADO, GRIS = "#1e5f99", "#0f2744", "#b83b32", "#1f7a6c", "#584987", "#7c8899"
SIN_BARRA = {"displayModeBar": False}

st.set_page_config(
    page_title="Observatorio Climático · Puno",
    page_icon="❄️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------------
# Estilo académico
# ---------------------------------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Source+Serif+4:wght@600;700&display=swap');

html, body, [class*="css"], .stMarkdown, .stText, button, input, select {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}

.block-container {
    padding-top: 1.1rem;
    padding-bottom: 2.5rem;
    max-width: 1280px;
}

header[data-testid="stHeader"] { background: transparent; }
footer { visibility: hidden; }
[data-testid="stToolbar"], [data-testid="stDecoration"] { display: none; }

/* Encabezado institucional */
.hero {
    background: linear-gradient(125deg, #0b1f3a 0%, #14365f 55%, #1e5b94 100%);
    color: #ffffff;
    border-radius: 16px;
    padding: 26px 32px 24px 32px;
    margin-bottom: 18px;
    border: 1px solid rgba(255, 255, 255, 0.12);
    box-shadow: 0 10px 28px rgba(11, 31, 58, 0.14);
}
.hero-eyebrow {
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #a8c7e8;
    margin-bottom: 6px;
}
.hero h1 {
    font-family: 'Source Serif 4', Georgia, serif;
    color: #ffffff;
    font-size: 2.05rem;
    font-weight: 700;
    line-height: 1.18;
    margin: 0 0 6px 0;
    padding: 0;
}
.hero p {
    color: #dce9f7;
    margin: 0;
    font-size: 0.96rem;
    line-height: 1.45;
    max-width: 820px;
}
.chips { margin-top: 14px; display: flex; flex-wrap: wrap; gap: 8px; }
.chip {
    display: inline-flex;
    align-items: center;
    background: rgba(255, 255, 255, 0.12);
    border: 1px solid rgba(255, 255, 255, 0.18);
    color: #f4f8fc;
    border-radius: 999px;
    padding: 4px 12px;
    font-size: 0.76rem;
    font-weight: 500;
    letter-spacing: 0.01em;
}

/* Barra de pestañas académica */
.stTabs [data-baseweb="tab-list"] {
    gap: 6px;
    flex-wrap: wrap;
    background: #eaf0f6;
    padding: 5px;
    border-radius: 12px;
    border: 1px solid #d7e0eb;
    margin-bottom: 14px;
}
.stTabs [data-baseweb="tab"] {
    background: transparent;
    border-radius: 9px;
    padding: 8px 16px;
    font-weight: 500;
    font-size: 0.88rem;
    color: #36475e;
    border: none !important;
    transition: all 0.15s ease;
}
.stTabs [data-baseweb="tab"]:hover {
    background: rgba(255, 255, 255, 0.65);
    color: #0f2744;
}
.stTabs [aria-selected="true"] {
    background: #ffffff !important;
    color: #0f2744 !important;
    font-weight: 600 !important;
    box-shadow: 0 1px 4px rgba(15, 39, 68, 0.1);
}
.stTabs [data-baseweb="tab-highlight"] { display: none; }

/* Tarjetas contenedoras */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: #ffffff;
    border: 1px solid #dde5ef !important;
    border-radius: 14px !important;
    box-shadow: 0 2px 8px rgba(15, 39, 68, 0.04);
    padding: 6px 8px;
}

/* Tarjetas KPI */
.kpi {
    background: #ffffff;
    border: 1px solid #dde5ef;
    border-top: 3px solid #1e5f99;
    border-radius: 13px;
    padding: 15px 18px 14px 18px;
    height: 100%;
    box-shadow: 0 2px 6px rgba(15, 39, 68, 0.04);
    margin-bottom: 6px;
}
.kpi.accent-rojo { border-top-color: #b83b32; }
.kpi.accent-morado { border-top-color: #584987; }
.kpi.accent-verde { border-top-color: #1f7a6c; }
.kpi .lab {
    color: #526277;
    font-size: 0.74rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}
.kpi .val {
    color: #0f2744;
    font-size: 1.7rem;
    font-weight: 700;
    line-height: 1.2;
    margin: 5px 0 4px 0;
    font-variant-numeric: tabular-nums;
}
.kpi .sub {
    font-size: 0.79rem;
    line-height: 1.35;
    font-weight: 500;
}
.sub.up { color: #b83b32; }
.sub.down { color: #1e5f99; }
.sub.neu { color: #5b6b80; }

/* Encabezado de tarjetas y secciones */
.card-title {
    font-family: 'Source Serif 4', Georgia, serif;
    font-weight: 700;
    color: #0f2744;
    font-size: 1.08rem;
    line-height: 1.25;
    margin: 2px 0 3px 0;
}
.card-note {
    color: #5f6f84;
    font-size: 0.81rem;
    margin-bottom: 10px;
    line-height: 1.35;
}
.section-label {
    font-size: 0.74rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #4b617b;
    margin: 10px 0 8px 2px;
}

/* Ficha de provincia */
.prov-strip {
    background: #ffffff;
    border: 1px solid #dde5ef;
    border-left: 4px solid #1e5f99;
    border-radius: 12px;
    padding: 12px 18px;
    margin-bottom: 14px;
    display: flex;
    flex-wrap: wrap;
    gap: 18px;
    align-items: center;
    box-shadow: 0 1px 4px rgba(15, 39, 68, 0.03);
}
.prov-item { font-size: 0.84rem; color: #47586e; }
.prov-item strong { color: #0f2744; font-weight: 600; }

/* Tarjeta de alerta de heladas */
.alerta {
    border-radius: 14px;
    padding: 20px 22px;
    color: #ffffff;
    box-shadow: 0 6px 16px rgba(15, 39, 68, 0.12);
}
.alerta .alerta-head {
    font-size: 0.78rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    opacity: 0.92;
}
.alerta .big {
    font-size: 2.35rem;
    font-weight: 700;
    line-height: 1.12;
    margin: 6px 0 4px 0;
    font-variant-numeric: tabular-nums;
}
.alerta .alerta-sub {
    font-size: 0.86rem;
    opacity: 0.95;
}

/* Formulario e info académica */
div[data-testid="stForm"] {
    border: 1px solid #dde5ef;
    border-radius: 14px;
    background: #fbfcfe;
    padding: 14px 16px;
}
.acad-footer {
    margin-top: 26px;
    padding-top: 14px;
    border-top: 1px solid #dce3ec;
    color: #637387;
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
# Utilidades de visualización
# ---------------------------------------------------------------------------
def estilo(fig: go.Figure, alto: int = 350, leyenda: bool = True) -> go.Figure:
    """Aplica estilo tipográfico y de ejes limpio de corte académico."""
    fig.update_layout(
        template="simple_white",
        height=alto,
        margin=dict(l=12, r=12, t=28 if leyenda else 12, b=10),
        font=dict(family="Inter, sans-serif", size=12, color="#243244"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=leyenda,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title=None, font=dict(size=11.5)),
        hoverlabel=dict(bgcolor="#ffffff", bordercolor="#cbd5e1", font=dict(color="#0f2744", size=12)),
    )
    fig.update_xaxes(showgrid=False, linecolor="#cbd5e1", tickfont=dict(color="#47586e"))
    fig.update_yaxes(gridcolor="#edf1f7", linecolor="#cbd5e1", tickfont=dict(color="#47586e"), zeroline=False)
    return fig


def kpi(col, etiqueta: str, valor: str, sub: str = "", tipo: str = "neu", acento: str = ""):
    """Renderiza una tarjeta KPI con acento superior y subtexto semántico."""
    clase = f"kpi {acento}".strip()
    col.markdown(
        f'<div class="{clase}"><div class="lab">{etiqueta}</div>'
        f'<div class="val">{valor}</div>'
        f'<div class="sub {tipo}">{sub}</div></div>',
        unsafe_allow_html=True,
    )


def titulo(texto: str, nota: str = ""):
    """Renderiza título con tipografía serif académica y nota aclaratoria."""
    nota_html = f'<div class="card-note">{nota}</div>' if nota else ""
    st.markdown(f'<div class="card-title">{texto}</div>{nota_html}', unsafe_allow_html=True)


def formato_p(valor: float) -> str:
    """Formatea p-valores Mann-Kendall en notación científica estándar."""
    return "p < 0.001" if valor < 0.001 else f"p = {valor:.3f}"


def mapa(tabla: pd.DataFrame, color: str, tam: str, escala, rango, etiqueta: str, alto: int = 415) -> go.Figure:
    """Genera el mapa provincial sobre cartografía Carto Positron."""
    fig = px.scatter_map(
        tabla,
        lat="latitud",
        lon="longitud",
        color=color,
        size=tam,
        size_max=25,
        hover_name="provincia",
        hover_data={"capital": True, color: ":.1f", "latitud": False, "longitud": False, tam: False},
        color_continuous_scale=escala,
        range_color=rango,
        zoom=6.1,
        center=dict(lat=-15.2, lon=-69.9),
        map_style="carto-positron",
        labels={color: etiqueta, "capital": "Capital"},
    )
    fig.update_layout(
        height=alto,
        margin=dict(l=0, r=0, t=0, b=0),
        coloraxis_colorbar=dict(title=etiqueta, thickness=12, len=0.72, tickfont=dict(size=11)),
        hoverlabel=dict(bgcolor="#ffffff", bordercolor="#cbd5e1", font=dict(color="#0f2744")),
    )
    return fig


def climograma(m: pd.DataFrame, alto: int = 335) -> go.Figure:
    """Genera un diagrama termopluviométrico (barras de lluvia + curvas Tmax/Tmin)."""
    fig = go.Figure()
    fig.add_bar(
        x=m["mes_nombre"],
        y=m["lluvia"],
        name="Precipitación (mm)",
        marker_color=VERDE,
        opacity=0.28,
        yaxis="y2",
        hovertemplate="%{x}: %{y:.1f} mm<extra></extra>",
    )
    fig.add_scatter(
        x=m["mes_nombre"],
        y=m["tmax"],
        name="Temp. máxima (°C)",
        mode="lines+markers",
        line=dict(color=ROJO, width=2.8),
        marker=dict(size=6),
        hovertemplate="%{x}: %{y:.1f} °C<extra></extra>",
    )
    fig.add_scatter(
        x=m["mes_nombre"],
        y=m["tmin"],
        name="Temp. mínima (°C)",
        mode="lines+markers",
        line=dict(color=AZUL, width=2.8),
        marker=dict(size=6),
        hovertemplate="%{x}: %{y:.1f} °C<extra></extra>",
    )
    fig.add_hline(y=0, line_dash="dot", line_color=GRIS, annotation_text="0 °C", annotation_position="bottom right")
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


def tarjeta_alerta(prob: float, linea1: str, linea2: str):
    """Muestra la tarjeta de nivel de riesgo de helada con código semántico."""
    if prob > 70:
        grad, nivel = "linear-gradient(135deg, #9b2620 0%, #c0473a 100%)", "ALTA"
    elif prob >= 30:
        grad, nivel = "linear-gradient(135deg, #b56b16 0%, #d9902f 100%)", "MEDIA"
    else:
        grad, nivel = "linear-gradient(135deg, #175c51 0%, #238676 100%)", "BAJA"
    st.markdown(
        f'<div class="alerta" style="background:{grad}">'
        f'<div class="alerta-head">{linea1}</div>'
        f'<div class="big">{prob:.0f} %</div>'
        f'<div class="alerta-sub">{linea2} · Nivel de alerta: <strong>{nivel}</strong></div></div>',
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Encabezado institucional
# ---------------------------------------------------------------------------
st.markdown("""
<div class="hero">
  <div class="hero-eyebrow">Universidad Nacional del Altiplano – Puno · Escuela Profesional de Ingeniería de Sistemas</div>
  <h1>❄️ Observatorio Climático de la Región Puno</h1>
  <p>Análisis espacio-temporal de temperatura, precipitación y heladas en las 13 provincias (1990–2025), con evaluación de tendencias, pronósticos térmicos para 2026 y modelado predictivo de heladas.</p>
  <div class="chips">
    <span class="chip">13 provincias</span>
    <span class="chip">Serie histórica 1990–2025</span>
    <span class="chip">NASA POWER · MERRA-2</span>
    <span class="chip">Mann-Kendall &amp; Sen</span>
    <span class="chip">SARIMA / Holt-Winters</span>
    <span class="chip">Machine Learning (2024–2025)</span>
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
    reg_anual = anual.groupby("anio")[["tmin", "tmax", "heladas", "lluvia"]].mean()
    ini, fin = int(reg_anual.index.min()), int(reg_anual.index.max())
    cambio = reg_anual.loc[reg_anual.index >= fin - 4, "tmin"].mean() - reg_anual.loc[reg_anual.index <= ini + 4, "tmin"].mean()

    c1, c2, c3, c4 = st.columns(4)
    kpi(c1, "Temp. mínima regional", f"{prov['tmin'].mean():.1f} °C",
        f"{cambio:+.2f} °C entre {ini}–{ini + 4} y {fin - 4}–{fin}",
        "up" if cambio > 0 else "down")
    kpi(c2, "Temp. máxima regional", f"{prov['tmax'].mean():.1f} °C",
        f"Amplitud térmica media: {prov['amplitud'].mean():.1f} °C",
        "neu", "accent-rojo")
    kpi(c3, "Frecuencia de heladas", f"{prov['heladas_anio'].mean():.0f} días/año",
        f"Máximo en {prov.loc[prov['heladas_anio'].idxmax(), 'provincia']} ({prov['heladas_anio'].max():.0f} días)",
        "neu", "accent-morado")
    kpi(c4, "Precipitación anual", f"{prov['lluvia_anual'].mean():,.0f} mm",
        f"Máximo en {prov.loc[prov['lluvia_anual'].idxmax(), 'provincia']} ({prov['lluvia_anual'].max():,.0f} mm)",
        "neu", "accent-verde")
    st.write("")

    izq, der = st.columns([1.12, 1])
    with izq:
        with st.container(border=True):
            titulo("Distribución espacial de temperatura y heladas",
                   "Color: temperatura mínima media anual · Tamaño: días con helada/año")
            st.plotly_chart(mapa(prov, "tmin", "heladas_anio", "RdBu_r", None, "T. mín (°C)"),
                            width="stretch", config=SIN_BARRA)
    with der:
        with st.container(border=True):
            titulo("Régimen termopluviométrico regional",
                   "Climograma promedio mensual de las 13 provincias (1990–2025)")
            st.plotly_chart(climograma(promedio_mensual(), 415), width="stretch", config=SIN_BARRA)

    st.write("")
    izq, der = st.columns(2)
    with izq:
        with st.container(border=True):
            titulo("Matriz térmica mensual por provincia",
                   "Provincias ordenadas por altitud descendente · Azul: < 0 °C · Rojo: > 0 °C")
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
            pendiente_dec = z[0] * 10
            titulo(f"Evolución interanual regional ({ini}–{fin})",
                   f"Temperatura mínima media y días con helada · Pendiente lineal: {pendiente_dec:+.2f} °C/década")
            fig = go.Figure()
            fig.add_bar(x=reg_anual.index, y=reg_anual["heladas"], name="Heladas (días/año)",
                        marker_color=MORADO, opacity=0.32, yaxis="y2")
            fig.add_scatter(x=reg_anual.index, y=reg_anual["tmin"], name="Temp. mínima (°C)",
                            mode="lines+markers", line=dict(color=AZUL, width=2.8), marker=dict(size=5))
            fig.add_scatter(x=reg_anual.index, y=np.polyval(z, reg_anual.index), name="Tendencia lineal",
                            line=dict(color=AZUL_OSC, dash="dash", width=2))
            fig.update_layout(yaxis=dict(title="Temp. mínima (°C)"),
                              yaxis2=dict(title="Días con helada", overlaying="y", side="right", showgrid=False))
            st.plotly_chart(estilo(fig, 420), width="stretch", config=SIN_BARRA)

    st.write("")
    with st.container(border=True):
        titulo("Tabla comparativa de indicadores climáticos por provincia (1990–2025)",
               "Ordenada de mayor a menor altitud de celda MERRA-2")
        resumen_tbl = prov.set_index("provincia").loc[ORDEN].join(tend[["tmin_decada", "tmin_significativa"]]).reset_index()
        resumen_tbl = resumen_tbl[[
            "provincia", "zona", "altitud", "tmin", "tmax", "amplitud",
            "heladas_anio", "lluvia_anual", "tmin_decada", "tmin_significativa",
        ]]
        st.dataframe(
            resumen_tbl,
            hide_index=True,
            width="stretch",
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
    p = st.selectbox("Selecciona una provincia", ORDEN,
                     index=ORDEN.index("San Román") if "San Román" in ORDEN else 0, key="prov_tab2")
    f, t = P.loc[p], tend.loc[p]

    st.markdown(
        f'<div class="prov-strip">'
        f'<div class="prov-item"><strong>Provincia:</strong> {p}</div>'
        f'<div class="prov-item"><strong>Capital:</strong> {f["capital"]}</div>'
        f'<div class="prov-item"><strong>Zona geográfica:</strong> {f["zona"]}</div>'
        f'<div class="prov-item"><strong>Altitud de celda:</strong> {f["altitud"]:,.0f} m s. n. m.</div>'
        f'<div class="prov-item"><strong>Humedad media:</strong> {f["humedad"]:.1f} %</div>'
        f'<div class="prov-item"><strong>Amplitud térmica:</strong> {f["amplitud"]:.1f} °C</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    def cambio_txt(valor: float, unidad: str, p_val: float, sig: str) -> str:
        etiqueta_sig = "sig." if sig == "Sí" else "no sig."
        return f"{valor:+.2f} {unidad}/década ({formato_p(p_val)}, {etiqueta_sig})"

    c1, c2, c3, c4 = st.columns(4)
    kpi(c1, "Temp. mínima promedio", f"{f['tmin']:.1f} °C",
        cambio_txt(t["tmin_decada"], "°C", t["tmin_p"], t["tmin_significativa"]),
        "up" if t["tmin_decada"] > 0 else "down")
    kpi(c2, "Temp. máxima promedio", f"{f['tmax']:.1f} °C",
        cambio_txt(t["tmax_decada"], "°C", t["tmax_p"], t["tmax_significativa"]),
        "up" if t["tmax_decada"] > 0 else "down", "accent-rojo")
    kpi(c3, "Heladas por año", f"{f['heladas_anio']:.0f} días",
        cambio_txt(t["heladas_decada"], "días", t["heladas_p"], t["heladas_significativa"]),
        "down" if t["heladas_decada"] < 0 else "up", "accent-morado")
    kpi(c4, "Precipitación anual", f"{f['lluvia_anual']:,.0f} mm",
        cambio_txt(t["lluvia_decada"], "mm", t["lluvia_p"], t["lluvia_significativa"]),
        "neu", "accent-verde")
    st.write("")

    a = anual[anual["provincia"] == p].sort_values("anio")
    izq, der = st.columns(2)
    with izq:
        with st.container(border=True):
            titulo("Régimen mensual característico", f"Climograma promedio 1990–2025 en {p}")
            st.plotly_chart(climograma(promedio_mensual(p)), width="stretch", config=SIN_BARRA)
    with der:
        with st.container(border=True):
            titulo("Serie interanual de temperaturas", "Líneas discontinuas: ajuste lineal del periodo 1990–2025")
            fig = go.Figure()
            for v, c, n in [("tmax", ROJO, "Temp. máxima"), ("tmin", AZUL, "Temp. mínima")]:
                z = np.polyfit(a["anio"], a[v], 1)
                fig.add_scatter(x=a["anio"], y=a[v], name=n, mode="lines+markers",
                                line=dict(color=c, width=2.4), marker=dict(size=4.5))
                fig.add_scatter(x=a["anio"], y=np.polyval(z, a["anio"]), showlegend=False,
                                line=dict(color=c, dash="dash", width=1.8))
            fig.update_yaxes(title="Temperatura (°C)")
            st.plotly_chart(estilo(fig, 335), width="stretch", config=SIN_BARRA)

    st.write("")
    with st.container(border=True):
        prom_h = float(a["heladas"].mean())
        titulo(f"Frecuencia anual de días con helada en {p}",
               f"Días con temperatura mínima < 0 °C · Promedio histórico: {prom_h:.1f} días/año")
        fig = px.bar(a, x="anio", y="heladas", labels={"anio": "Año", "heladas": "Días con helada"},
                     color_discrete_sequence=[MORADO])
        fig.update_traces(opacity=0.82)
        fig.add_hline(y=prom_h, line_dash="dash", line_color=AZUL_OSC,
                      annotation_text=f"Media: {prom_h:.1f} d", annotation_position="top right")
        st.plotly_chart(estilo(fig, 285, False), width="stretch", config=SIN_BARRA)

# ---------------------------------------------------------------------------
# 3. Pronóstico y heladas
# ---------------------------------------------------------------------------
with tab3:
    p = st.selectbox("Provincia para pronóstico y modelado", ORDEN, key="prov_tab3")
    fila_m = manana.set_index("provincia").loc[p]
    clf = metricas[metricas["tarea"] == "Predicción de heladas"].set_index("modelo")
    mejor = clf.drop(index="Persistencia (línea base)", errors="ignore")["F1"].idxmax()

    izq, der = st.columns([1.05, 2.15])
    with izq:
        tarjeta_alerta(
            float(fila_m["probabilidad_helada"]),
            f"Pronóstico · {pd.to_datetime(fila_m['fecha']):%d/%m/%Y}",
            f"Probabilidad estimada en {p}",
        )
        st.write("")
        c1, c2 = st.columns(2)
        kpi(c1, "Exactitud", f"{clf.loc[mejor, 'Exactitud'] * 100:.1f} %", mejor)
        kpi(c2, "AUC-ROC", f"{clf.loc[mejor, 'AUC']:.3f}", "Evaluación 2024–2025", "neu", "accent-verde")
        c3, c4 = st.columns(2)
        kpi(c3, "F1-Score", f"{clf.loc[mejor, 'F1']:.3f}", "Balance precisión/recall", "neu", "accent-morado")
        kpi(c4, "Sensibilidad", f"{clf.loc[mejor, 'Sensibilidad'] * 100:.1f} %", "Detección de heladas", "neu", "accent-rojo")
    with der:
        with st.container(border=True):
            titulo("Estacionalidad del riesgo de helada por mes",
                   f"Probabilidad media mensual estimada por el modelo en {p}")
            pm = prob_mes[prob_mes["provincia"] == p].sort_values("mes")
            fig = px.bar(
                pm, x="mes_nombre", y="probabilidad_helada",
                text=pm["probabilidad_helada"].map(lambda x: f"{x:.0f}%"),
                labels={"mes_nombre": "", "probabilidad_helada": "Probabilidad (%)"},
                color="probabilidad_helada", color_continuous_scale="Blues", range_color=(0, 100),
            )
            fig.update_traces(textposition="outside", textfont_size=10.5)
            fig.update_layout(coloraxis_showscale=False)
            fig.update_yaxes(range=[0, 112], title="Probabilidad (%)")
            st.plotly_chart(estilo(fig, 330, False), width="stretch", config=SIN_BARRA)

    st.write("")
    with st.container(border=True):
        titulo(f"Pronóstico de temperatura mensual para 2026 · {p}",
               "Línea sólida: serie observada (2022–2025) · Línea discontinua: pronóstico · Franja sombreada: IC 95 %")
        d = pron[pron["provincia"] == p]
        fig = go.Figure()
        for var, c in [("Temperatura máxima", ROJO), ("Temperatura mínima", AZUL)]:
            real = d[(d["variable"] == var) & (d["tipo"] == "Real") & (d["fecha"] >= "2022-01-01")]
            pr = d[(d["variable"] == var) & (d["tipo"] == "Pronóstico")]
            fig.add_scatter(
                x=pd.concat([pr["fecha"], pr["fecha"][::-1]]),
                y=pd.concat([pr["limite_superior"], pr["limite_inferior"][::-1]]),
                fill="toself", fillcolor=c, opacity=0.13, line=dict(width=0),
                showlegend=False, hoverinfo="skip",
            )
            fig.add_scatter(x=real["fecha"], y=real["valor"], name=var.replace("Temperatura", "Temp."),
                            line=dict(color=c, width=2.5))
            fig.add_scatter(x=pr["fecha"], y=pr["valor"], name=f"Pronóstico {var.split()[-1]}",
                            line=dict(color=c, dash="dash", width=2.5))
        fig.add_vrect(x0=pd.Timestamp("2026-01-01"), x1=d["fecha"].max(),
                      fillcolor="#1e5f99", opacity=0.04, line_width=0)
        fig.add_hline(y=0, line_dash="dot", line_color=GRIS, annotation_text="0 °C", annotation_position="bottom right")
        fig.update_yaxes(title="Temperatura (°C)")
        st.plotly_chart(estilo(fig, 370), width="stretch", config=SIN_BARRA)

    st.write("")
    izq, der = st.columns(2)
    with izq:
        with st.container(border=True):
            titulo("Evaluación comparativa de modelos",
                   f"Clasificación de heladas (2024–2025) y error de pronóstico térmico en {p}")
            clf_tbl = clf[["Exactitud", "Precisión", "Sensibilidad", "F1", "AUC"]].reset_index()
            st.markdown('<div class="section-label">Clasificación de heladas (conjunto de prueba)</div>',
                        unsafe_allow_html=True)
            st.dataframe(
                clf_tbl, hide_index=True, width="stretch",
                column_config={
                    "modelo": st.column_config.TextColumn("Modelo"),
                    "Exactitud": st.column_config.NumberColumn("Exactitud", format="%.3f"),
                    "Precisión": st.column_config.NumberColumn("Precisión", format="%.3f"),
                    "Sensibilidad": st.column_config.NumberColumn("Sensibilidad", format="%.3f"),
                    "F1": st.column_config.NumberColumn("F1", format="%.3f"),
                    "AUC": st.column_config.NumberColumn("AUC", format="%.3f"),
                },
            )
            st.markdown(f'<div class="section-label">Pronóstico de temperatura mensual ({p})</div>',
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
            titulo("Variables más influyentes en el modelo de heladas",
                   "Importancia relativa (Top 10 predictores)")
            top_imp = importancia.sort_values("importancia", ascending=True).tail(10)
            fig = px.bar(
                top_imp, x="importancia", y="variable", orientation="h",
                text=top_imp["importancia"].map(lambda x: f"{x * 100:.1f}%"),
                labels={"importancia": "Importancia relativa", "variable": ""},
                color="importancia", color_continuous_scale="Blues",
            )
            fig.update_traces(textposition="outside", textfont_size=10.5)
            fig.update_layout(coloraxis_showscale=False)
            fig.update_xaxes(range=[0, top_imp["importancia"].max() * 1.22], tickformat=".0%")
            st.plotly_chart(estilo(fig, 385, False), width="stretch", config=SIN_BARRA)

    st.write("")
    with st.container(border=True):
        with st.expander("🧪 Simulador académico: estima la probabilidad de helada con observaciones de los últimos 3 días"):
            modelo, info = cargar_modelo()
            if modelo is None:
                st.error("Falta el modelo en la carpeta modelo/.")
            else:
                dia = st.date_input("Fecha objetivo de predicción", value=date(2026, 7, 15), key="fecha_sim")
                clim = mensual[(mensual["provincia"] == p) & (mensual["mes"] == dia.month)][["tmax", "tmin"]].mean()
                st.caption(f"Valores iniciales cargados con la climatología de {p} en {MESES[dia.month - 1]}. Modifícalos según los registros observados.")
                with st.form("simulador"):
                    entradas, cols = {}, st.columns(3)
                    for k, col in zip((1, 2, 3), cols):
                        col.markdown(f"**Hace {k} día{'s' if k > 1 else ''}** · {dia - timedelta(days=k):%d/%m/%Y}")
                        entradas[f"tmin_hace{k}"] = col.number_input("Temp. mínima (°C)", value=round(float(clim["tmin"]), 1), step=0.5, key=f"a{k}")
                        entradas[f"tmax_hace{k}"] = col.number_input("Temp. máxima (°C)", value=round(float(clim["tmax"]), 1), step=0.5, key=f"b{k}")
                        entradas[f"humedad_hace{k}"] = col.slider("Humedad relativa (%)", 0, 100, int(round(P.loc[p, "humedad"])), key=f"c{k}")
                        entradas[f"viento_hace{k}"] = col.number_input("Viento máx. (km/h)", value=18.0, min_value=0.0, step=1.0, key=f"d{k}")
                        entradas[f"lluvia_hace{k}"] = col.number_input("Precipitación (mm)", value=0.0, min_value=0.0, step=0.5, key=f"e{k}")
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
                    tarjeta_alerta(ps, f"Simulación · {p} · {dia:%d/%m/%Y}", "Probabilidad estimada de helada")
                    st.caption("Estimación generada con fines académicos; no sustituye los avisos meteorológicos oficiales del SENAMHI.")

    st.write("")
    with st.container(border=True):
        titulo("Mapa regional de alerta de helada para el día siguiente",
               "Probabilidad calculada con los últimos datos disponibles de las 13 provincias")
        st.plotly_chart(mapa(manana.assign(tam=14), "probabilidad_helada", "tam", "Blues", (0, 100), "Prob. (%)", 400),
                        width="stretch", config=SIN_BARRA)

# ---------------------------------------------------------------------------
# 4. Power BI
# ---------------------------------------------------------------------------
with tab4:
    with st.container(border=True):
        if POWERBI_URL:
            titulo("Dashboard interactivo en Power BI", "Integración pública desde Power BI Service")
            components.iframe(POWERBI_URL, height=760, scrolling=True)
            st.markdown(f"[Abrir el dashboard de Power BI en pantalla completa ↗]({POWERBI_URL})")
        else:
            titulo("Integración con Power BI Service", "Estado actual: enlace público pendiente de configuración")
            st.info(
                "El informe de Power BI aparecerá incrustado en esta sección cuando se publique en la web "
                "y se configure la constante `POWERBI_URL` en `app.py`."
            )

# ---------------------------------------------------------------------------
# 5. Metodología y equipo
# ---------------------------------------------------------------------------
with tab5:
    _, info_mod = cargar_modelo()
    izq, der = st.columns([1.45, 1])
    with izq:
        with st.container(border=True):
            titulo("Marco metodológico y fuentes de datos",
                   "El clima de la región Puno en datos (1990–2025)")
            st.markdown("""
**1. Fuente de datos.** Registros diarios de temperatura máxima, mínima y media, precipitación acumulada, velocidad del viento y humedad relativa provenientes de **NASA POWER (reanálisis MERRA-2)** para las coordenadas de las capitales de las 13 provincias de Puno, cubriendo el periodo **1990–2025**.

**2. Análisis de tendencias.** Cuantificación de la magnitud del cambio mediante la **pendiente de Sen** (expresada por década) y evaluación de significancia estadística no paramétrica mediante la **prueba de Mann-Kendall**.

**3. Pronóstico de series temporales.** Modelado de la temperatura máxima y mínima mensual con **Holt-Winters** y **SARIMA** frente a una línea base ingenua estacional, generando proyecciones para **2026** con intervalos de confianza del **95 %**.

**4. Predicción de heladas.** Definición operativa de helada como evento con temperatura mínima diaria menor a **0 °C** a 2 metros sobre el suelo. Se entrenaron modelos de **Regresión Logística**, **Random Forest** y **Gradient Boosting** con datos de **1990–2023** y se evaluaron en el periodo **2024–2025**.

**5. Limitaciones.** La resolución espacial de la grilla MERRA-2 es de aproximadamente **55 × 65 km**, por lo que cada provincia está representada por un punto representativo de su capital y puede no capturar microclimas locales de quebrada o ladera.
""")
    with der:
        with st.container(border=True):
            titulo("Ficha académica y equipo de investigación",
                   "Universidad Nacional del Altiplano – Puno")
            st.markdown("""
**Institución:** Universidad Nacional del Altiplano – Puno  
**Escuela Profesional:** Ingeniería de Sistemas  
**Curso:** Visualización de Datos · Proyecto Final

**Integrantes:**
- Limache Mamani, Garen Nicole
- Mendoza Pari, Kenyo
- Vilchez Copa, Fiorela Maryori
""")
            if info_mod:
                mp = info_mod.get("metricas_prueba", {})
                st.markdown(f"""
**Modelo serializado activo:** `{info_mod.get('modelo', 'N/D')}`  
**Variables de entrada:** `{len(info_mod.get('variables_entrada', []))}` predictores  
**Desempeño (prueba 2024–2025):**  
Exactitud `{mp.get('Exactitud', 0):.4f}` · Precisión `{mp.get('Precisión', 0):.4f}` · Sensibilidad `{mp.get('Sensibilidad', 0):.4f}` · F1 `{mp.get('F1', 0):.4f}` · AUC `{mp.get('AUC', 0):.4f}`
""")

st.markdown("""
<div class="acad-footer">
  <span>Observatorio Climático de la Región Puno · Universidad Nacional del Altiplano – Puno</span>
  <span>Fuente base: NASA POWER (MERRA-2) · Uso académico y exploratorio</span>
</div>
""", unsafe_allow_html=True)
