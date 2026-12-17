"""
Clima Puno · Dashboard y predicción de heladas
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
AZUL, AZUL_OSC, ROJO, VERDE, MORADO, GRIS = "#2f6fa7", "#16324f", "#c0473a", "#2e8b7a", "#5b4b8a", "#8a94a3"

st.set_page_config(page_title="Clima Puno", page_icon="❄️", layout="wide", initial_sidebar_state="collapsed")

# ---------------------------------------------------------------------------
# Estilo
# ---------------------------------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html, body, [class*="css"], .stMarkdown, .stText, button, input, select { font-family: 'Inter', sans-serif; }
.block-container { padding-top: 1.2rem; padding-bottom: 2rem; max-width: 1250px; }
header[data-testid="stHeader"] { background: transparent; }
.hero { background: linear-gradient(120deg, #16324f 0%, #2f6fa7 70%, #5aa1d6 100%); color: #fff;
        border-radius: 18px; padding: 26px 30px; margin-bottom: 18px; }
.hero h1 { color: #fff; font-size: 1.9rem; font-weight: 700; margin: 0 0 4px 0; padding: 0; }
.hero p { color: #dbe8f5; margin: 0; font-size: 0.98rem; }
.chips { margin-top: 12px; }
.chip { display: inline-block; background: rgba(255,255,255,.16); color: #fff; border-radius: 999px;
        padding: 3px 12px; font-size: .8rem; margin: 4px 6px 0 0; }
.kpi { background: #fff; border: 1px solid #e3e8ef; border-radius: 14px; padding: 16px 18px; height: 100%;
       box-shadow: 0 1px 2px rgba(16,24,40,.04); margin-bottom: 8px; }
.kpi .lab { color: #5b6675; font-size: .82rem; font-weight: 500; }
.kpi .val { color: #16324f; font-size: 1.65rem; font-weight: 700; line-height: 1.25; margin-top: 2px; }
.kpi .sub { font-size: .8rem; margin-top: 2px; }
.sub.up { color: #c0473a; } .sub.down { color: #2f6fa7; } .sub.neu { color: #5b6675; }
.card-title { font-weight: 600; color: #16324f; font-size: 1.02rem; margin: 6px 0 2px 0; }
.card-note { color: #6b7685; font-size: .82rem; margin-bottom: 6px; }
.alerta { border-radius: 14px; padding: 18px 20px; color: #fff; }
.alerta .big { font-size: 2.2rem; font-weight: 700; line-height: 1.1; }
.stTabs [data-baseweb="tab-list"] { gap: 6px; flex-wrap: wrap; }
.stTabs [data-baseweb="tab"] { background: #eef2f6; border-radius: 10px 10px 0 0; padding: 8px 16px; font-weight: 500; }
.stTabs [aria-selected="true"] { background: #16324f !important; color: #fff !important; }
div[data-testid="stForm"] { border: 1px solid #e3e8ef; border-radius: 14px; background: #fff; }
footer { visibility: hidden; }
[data-testid="stToolbar"], [data-testid="stDecoration"] { display: none; }
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Datos y modelo
# ---------------------------------------------------------------------------
@st.cache_data
def leer(nombre):
    return pd.read_csv(BASE / "datos" / f"{nombre}.csv", encoding="utf-8-sig")


@st.cache_resource
def cargar_modelo():
    ruta, info_ruta = BASE / "modelo" / "modelo_heladas.pkl", BASE / "modelo" / "info_modelo_heladas.json"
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
pron["fecha"] = pd.to_datetime(pron["fecha"])
ORDEN = list(prov.sort_values("altitud", ascending=False)["provincia"])
P = prov.set_index("provincia")
SIN_BARRA = {"displayModeBar": False}


def estilo(fig, alto=360, leyenda=True):
    fig.update_layout(template="simple_white", height=alto, margin=dict(l=10, r=10, t=10, b=10),
                      font=dict(family="Inter, sans-serif", size=12, color="#2b3440"),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", showlegend=leyenda,
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title=None),
                      hoverlabel=dict(bgcolor="white"))
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#edf0f4")
    return fig


def kpi(col, etiqueta, valor, sub="", tipo="neu"):
    col.markdown(f'<div class="kpi"><div class="lab">{etiqueta}</div><div class="val">{valor}</div>'
                 f'<div class="sub {tipo}">{sub}</div></div>', unsafe_allow_html=True)


def titulo(texto, nota=""):
    st.markdown(f'<div class="card-title">{texto}</div>' + (f'<div class="card-note">{nota}</div>' if nota else ""),
                unsafe_allow_html=True)


def mapa(tabla, color, tam, escala, rango, etiqueta, alto=430):
    fig = px.scatter_map(tabla, lat="latitud", lon="longitud", color=color, size=tam, size_max=26,
                         hover_name="provincia", hover_data={"capital": True, color: ":.1f", "latitud": False,
                                                             "longitud": False, tam: False},
                         color_continuous_scale=escala, range_color=rango, zoom=6.1,
                         center=dict(lat=-15.2, lon=-69.9), map_style="carto-positron", labels={color: etiqueta})
    fig.update_layout(height=alto, margin=dict(l=0, r=0, t=0, b=0),
                      coloraxis_colorbar=dict(title=etiqueta, thickness=12, len=0.7))
    return fig


def climograma(m, alto=330):
    fig = go.Figure()
    fig.add_bar(x=m["mes_nombre"], y=m["lluvia"], name="Lluvia (mm)", marker_color=VERDE, opacity=0.28, yaxis="y2")
    fig.add_scatter(x=m["mes_nombre"], y=m["tmax"], name="Máxima", mode="lines+markers", line=dict(color=ROJO, width=3))
    fig.add_scatter(x=m["mes_nombre"], y=m["tmin"], name="Mínima", mode="lines+markers", line=dict(color=AZUL, width=3))
    fig.add_hline(y=0, line_dash="dot", line_color=GRIS)
    fig.update_layout(yaxis=dict(title="°C"), yaxis2=dict(title="mm", overlaying="y", side="right", showgrid=False))
    return estilo(fig, alto)


def promedio_mensual(filtro=None):
    d = mensual if filtro is None else mensual[mensual["provincia"] == filtro]
    m = d.groupby("mes")[["tmax", "tmin", "lluvia"]].mean().reset_index()
    m["mes_nombre"] = m["mes"].map(lambda x: MESES[x - 1])
    return m


def tarjeta_alerta(prob, linea1, linea2):
    color = "#c0473a" if prob > 70 else "#d9902f" if prob >= 30 else "#2e8b7a"
    nivel = "ALTA" if prob > 70 else "MEDIA" if prob >= 30 else "BAJA"
    st.markdown(f'<div class="alerta" style="background:{color}"><div>{linea1}</div>'
                f'<div class="big">{prob:.0f} %</div><div>{linea2} · alerta {nivel}</div></div>',
                unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Encabezado
# ---------------------------------------------------------------------------
st.markdown("""
<div class="hero">
  <h1>❄️ El clima de la región Puno</h1>
  <p>Tendencias de temperatura, lluvia y heladas en las 13 provincias, con pronósticos para 2026 y predicción de heladas.</p>
  <div class="chips"><span class="chip">13 provincias</span><span class="chip">1990 - 2025</span>
  <span class="chip">NASA POWER</span><span class="chip">Aprendizaje automático</span></div>
</div>
""", unsafe_allow_html=True)

tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 Panorama", "📍 Mi provincia", "🔮 Predicciones", "📈 Power BI", "ℹ️ Proyecto"])

# ---------------------------------------------------------------------------
# 1. Panorama regional
# ---------------------------------------------------------------------------
with tab1:
    reg_anual = anual.groupby("anio")[["tmin", "tmax", "heladas", "lluvia"]].mean()
    ini, fin = reg_anual.index.min(), reg_anual.index.max()
    cambio = (reg_anual.loc[reg_anual.index >= fin - 4, "tmin"].mean() - reg_anual.loc[reg_anual.index <= ini + 4, "tmin"].mean())
    c1, c2, c3, c4 = st.columns(4)
    kpi(c1, "Temperatura mínima promedio", f"{prov['tmin'].mean():.1f} °C",
        f"{cambio:+.2f} °C entre {ini}-{ini + 4} y {fin - 4}-{fin}", "up" if cambio > 0 else "down")
    kpi(c2, "Temperatura máxima promedio", f"{prov['tmax'].mean():.1f} °C", "Promedio de las 13 provincias")
    kpi(c3, "Heladas por año", f"{prov['heladas_anio'].mean():.0f} días",
        f"Más frecuentes en {prov.loc[prov['heladas_anio'].idxmax(), 'provincia']}")
    kpi(c4, "Lluvia anual", f"{prov['lluvia_anual'].mean():,.0f} mm",
        f"Más lluviosa: {prov.loc[prov['lluvia_anual'].idxmax(), 'provincia']}")
    st.write("")

    izq, der = st.columns([1.15, 1])
    with izq:
        titulo("Mapa de la región", "Color: temperatura mínima promedio · Tamaño: días con helada por año")
        st.plotly_chart(mapa(prov, "tmin", "heladas_anio", "RdBu_r", None, "Mín. (°C)"), width="stretch", config=SIN_BARRA)
    with der:
        titulo("El año típico en la región", "Promedio mensual de las 13 provincias")
        st.plotly_chart(climograma(promedio_mensual(), 430), width="stretch", config=SIN_BARRA)

    izq, der = st.columns(2)
    with izq:
        titulo("Temperatura mínima por provincia y mes", "Azul: bajo 0 °C · Rojo: sobre 0 °C")
        mat = mensual.groupby(["provincia", "mes"])["tmin"].mean().unstack().reindex(ORDEN)
        mat.columns = MESES
        fig = px.imshow(mat.round(1), text_auto=True, color_continuous_scale="RdBu_r", color_continuous_midpoint=0,
                        aspect="auto", labels=dict(color="°C"))
        fig.update_traces(textfont_size=9)
        st.plotly_chart(estilo(fig, 420, False).update_layout(coloraxis_showscale=False), width="stretch", config=SIN_BARRA)
    with der:
        titulo(f"Evolución regional {ini}-{fin}", "Temperatura mínima promedio y días con helada por año")
        fig = go.Figure()
        fig.add_bar(x=reg_anual.index, y=reg_anual["heladas"], name="Heladas por año", marker_color=MORADO,
                    opacity=0.35, yaxis="y2")
        fig.add_scatter(x=reg_anual.index, y=reg_anual["tmin"], name="Temp. mínima (°C)", mode="lines+markers",
                        line=dict(color=AZUL, width=3))
        z = np.polyfit(reg_anual.index, reg_anual["tmin"], 1)
        fig.add_scatter(x=reg_anual.index, y=np.polyval(z, reg_anual.index), name="Tendencia",
                        line=dict(color=AZUL_OSC, dash="dash", width=2))
        fig.update_layout(yaxis=dict(title="°C"), yaxis2=dict(title="días", overlaying="y", side="right", showgrid=False))
        st.plotly_chart(estilo(fig, 420), width="stretch", config=SIN_BARRA)

# ---------------------------------------------------------------------------
# 2. Mi provincia
# ---------------------------------------------------------------------------
with tab2:
    p = st.selectbox("Elige tu provincia", ORDEN, index=ORDEN.index("San Román") if "San Román" in ORDEN else 0,
                     key="prov_tab2")
    f, t = P.loc[p], tend.loc[p]
    st.caption(f"Capital: {f['capital']} · Zona: {f['zona']} · Altitud de la celda: {f['altitud']:,.0f} m s. n. m.")

    def cambio_txt(valor, unidad, sig):
        return f"{valor:+.2f} {unidad} por década ({'significativo' if sig == 'Sí' else 'no significativo'})"

    c1, c2, c3, c4 = st.columns(4)
    kpi(c1, "Temp. mínima promedio", f"{f['tmin']:.1f} °C", cambio_txt(t["tmin_decada"], "°C", t["tmin_significativa"]),
        "up" if t["tmin_decada"] > 0 else "down")
    kpi(c2, "Temp. máxima promedio", f"{f['tmax']:.1f} °C", cambio_txt(t["tmax_decada"], "°C", t["tmax_significativa"]),
        "up" if t["tmax_decada"] > 0 else "down")
    kpi(c3, "Heladas por año", f"{f['heladas_anio']:.0f} días",
        cambio_txt(t["heladas_decada"], "días", t["heladas_significativa"]), "down" if t["heladas_decada"] < 0 else "up")
    kpi(c4, "Lluvia anual", f"{f['lluvia_anual']:,.0f} mm", cambio_txt(t["lluvia_decada"], "mm", t["lluvia_significativa"]))
    st.write("")

    a = anual[anual["provincia"] == p].sort_values("anio")
    izq, der = st.columns(2)
    with izq:
        titulo("El año típico", f"Promedio mensual 1990-2025 en {p}")
        st.plotly_chart(climograma(promedio_mensual(p)), width="stretch", config=SIN_BARRA)
    with der:
        titulo("Temperatura de cada año", "Línea discontinua: tendencia del periodo")
        fig = go.Figure()
        for v, c, n in [("tmax", ROJO, "Máxima"), ("tmin", AZUL, "Mínima")]:
            z = np.polyfit(a["anio"], a[v], 1)
            fig.add_scatter(x=a["anio"], y=a[v], name=n, mode="lines+markers", line=dict(color=c, width=2.5))
            fig.add_scatter(x=a["anio"], y=np.polyval(z, a["anio"]), showlegend=False, line=dict(color=c, dash="dash"))
        fig.update_yaxes(title="°C")
        st.plotly_chart(estilo(fig), width="stretch", config=SIN_BARRA)

    titulo("Días con helada en cada año")
    fig = px.bar(a, x="anio", y="heladas", labels={"anio": "", "heladas": "días"}, color_discrete_sequence=[MORADO])
    st.plotly_chart(estilo(fig, 280, False), width="stretch", config=SIN_BARRA)

# ---------------------------------------------------------------------------
# 3. Predicciones
# ---------------------------------------------------------------------------
with tab3:
    p = st.selectbox("Provincia", ORDEN, key="prov_tab3")
    fila_m = manana.set_index("provincia").loc[p]
    clf = metricas[metricas["tarea"] == "Predicción de heladas"].set_index("modelo")
    mejor = clf.drop(index="Persistencia (línea base)", errors="ignore")["F1"].idxmax()

    izq, der = st.columns([1, 2.2])
    with izq:
        tarjeta_alerta(float(fila_m["probabilidad_helada"]),
                       f"Helada para el {pd.to_datetime(fila_m['fecha']):%d/%m/%Y}", "Probabilidad según el modelo")
        st.write("")
        c1, c2 = st.columns(2)
        kpi(c1, "Exactitud", f"{clf.loc[mejor, 'Exactitud'] * 100:.1f} %", mejor)
        kpi(c2, "AUC", f"{clf.loc[mejor, 'AUC']:.3f}", "Prueba 2024-2025")
    with der:
        titulo("Riesgo de helada por mes", f"Probabilidad promedio que asigna el modelo en {p}")
        pm = prob_mes[prob_mes["provincia"] == p].sort_values("mes")
        fig = px.bar(pm, x="mes_nombre", y="probabilidad_helada", labels={"mes_nombre": "", "probabilidad_helada": "%"},
                     color="probabilidad_helada", color_continuous_scale="Blues", range_color=(0, 100))
        fig.update_layout(coloraxis_showscale=False)
        fig.update_yaxes(range=[0, 100])
        st.plotly_chart(estilo(fig, 300, False), width="stretch", config=SIN_BARRA)

    titulo("Pronóstico de la temperatura mensual para 2026",
           "Línea sólida: valores observados · Línea discontinua: pronóstico · Franja: intervalo de confianza del 95 %")
    d = pron[pron["provincia"] == p]
    fig = go.Figure()
    for var, c in [("Temperatura máxima", ROJO), ("Temperatura mínima", AZUL)]:
        real = d[(d["variable"] == var) & (d["tipo"] == "Real") & (d["fecha"] >= "2022-01-01")]
        pr = d[(d["variable"] == var) & (d["tipo"] == "Pronóstico")]
        fig.add_scatter(x=pd.concat([pr["fecha"], pr["fecha"][::-1]]),
                        y=pd.concat([pr["limite_superior"], pr["limite_inferior"][::-1]]),
                        fill="toself", fillcolor=c, opacity=0.13, line=dict(width=0), showlegend=False, hoverinfo="skip")
        fig.add_scatter(x=real["fecha"], y=real["valor"], name=var.replace("Temperatura", "Temp."), line=dict(color=c, width=2.5))
        fig.add_scatter(x=pr["fecha"], y=pr["valor"], name=f"Pronóstico {var.split()[-1]}", line=dict(color=c, dash="dash", width=2.5))
    fig.add_hline(y=0, line_dash="dot", line_color=GRIS)
    fig.update_yaxes(title="°C")
    st.plotly_chart(estilo(fig, 380), width="stretch", config=SIN_BARRA)

    with st.expander("🧪 Simulador: calcula la probabilidad de helada con tus propios datos"):
        modelo, info = cargar_modelo()
        if modelo is None:
            st.error("Falta el modelo en la carpeta modelo/.")
        else:
            dia = st.date_input("Fecha que quieres predecir", value=date(2026, 7, 15), key="fecha_sim")
            clim = mensual[(mensual["provincia"] == p) & (mensual["mes"] == dia.month)][["tmax", "tmin"]].mean()
            st.caption(f"Valores iniciales: promedios de {p} en {MESES[dia.month - 1]}. Cámbialos según lo observado.")
            with st.form("simulador"):
                entradas, cols = {}, st.columns(3)
                for k, col in zip((1, 2, 3), cols):
                    col.markdown(f"**Hace {k} día{'s' if k > 1 else ''}** · {dia - timedelta(days=k):%d/%m}")
                    entradas[f"tmin_hace{k}"] = col.number_input("Mínima (°C)", value=round(float(clim["tmin"]), 1), step=0.5, key=f"a{k}")
                    entradas[f"tmax_hace{k}"] = col.number_input("Máxima (°C)", value=round(float(clim["tmax"]), 1), step=0.5, key=f"b{k}")
                    entradas[f"humedad_hace{k}"] = col.slider("Humedad (%)", 0, 100, int(round(P.loc[p, "humedad"])), key=f"c{k}")
                    entradas[f"viento_hace{k}"] = col.number_input("Viento máx. (km/h)", value=18.0, min_value=0.0, step=1.0, key=f"d{k}")
                    entradas[f"lluvia_hace{k}"] = col.number_input("Lluvia (mm)", value=0.0, min_value=0.0, step=0.5, key=f"e{k}")
                enviado = st.form_submit_button("Calcular probabilidad de helada", type="primary")
            if enviado:
                x = {"mes_sin": np.sin(2 * np.pi * dia.month / 12), "mes_cos": np.cos(2 * np.pi * dia.month / 12),
                     "doy_sin": np.sin(2 * np.pi * dia.timetuple().tm_yday / 365.25),
                     "doy_cos": np.cos(2 * np.pi * dia.timetuple().tm_yday / 365.25),
                     "altitud": P.loc[p, "altitud"], "latitud": P.loc[p, "latitud"], "longitud": P.loc[p, "longitud"],
                     "amplitud_hace1": entradas["tmax_hace1"] - entradas["tmin_hace1"], **entradas}
                for v in ["tmin", "tmax", "humedad", "viento", "lluvia"]:
                    x[f"{v}_prom7"] = np.mean([entradas[f"{v}_hace{k}"] for k in (1, 2, 3)])
                ps = float(modelo.predict_proba(pd.DataFrame([x])[info["variables_entrada"]])[0, 1]) * 100
                tarjeta_alerta(ps, f"{p} · {dia:%d/%m/%Y}", "Probabilidad de helada")
                st.caption("Estimación del modelo con fines académicos; no reemplaza los avisos del SENAMHI.")

    titulo("Alerta de helada para el día siguiente en toda la región", "Probabilidad calculada con los últimos datos disponibles")
    st.plotly_chart(mapa(manana.assign(tam=14), "probabilidad_helada", "tam", "Blues", (0, 100), "Prob. (%)", 400),
                    width="stretch", config=SIN_BARRA)

# ---------------------------------------------------------------------------
# 4. Power BI
# ---------------------------------------------------------------------------
with tab4:
    if POWERBI_URL:
        components.iframe(POWERBI_URL, height=760, scrolling=True)
        st.markdown(f"[Abrir el dashboard de Power BI en pantalla completa ↗]({POWERBI_URL})")
    else:
        st.info("Aquí se mostrará el dashboard de Power BI cuando esté publicado.")

# ---------------------------------------------------------------------------
# 5. Proyecto
# ---------------------------------------------------------------------------
with tab5:
    izq, der = st.columns([1.4, 1])
    with izq:
        st.markdown("""
#### El clima de la región Puno en datos
Tendencias 1990-2025 y predicción de temperatura y heladas en sus 13 provincias.

**Datos.** NASA POWER (reanálisis MERRA-2): temperatura máxima, mínima y media, precipitación, viento y humedad
diarios de las capitales de las 13 provincias, de 1990 a 2025.

**Métodos.** Análisis exploratorio; tendencias con la pendiente de Sen y la prueba de Mann-Kendall; pronóstico de la
temperatura mensual con Holt-Winters y SARIMA; predicción de heladas con regresión logística, Random Forest y
Gradient Boosting. Los modelos se entrenaron con 1990-2023 y se evaluaron con 2024-2025.

**Limitaciones.** La resolución de los datos es de unos 55 × 65 km y cada provincia está representada por un punto.
La helada se definió como temperatura mínima menor a 0 °C a 2 m del suelo.
""")
    with der:
        st.markdown("""
#### Equipo
Limache Mamani, Garen Nicole
Mendoza Pari, Kenyo
Vilchez Copa, Fiorela Maryori

Proyecto Final · Visualización de Datos
Escuela Profesional de Ingeniería de Sistemas
Universidad Nacional del Altiplano – Puno
""")
