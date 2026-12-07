"""Tarea 4 - Programación para el análisis de datos (UNAD, 203008069)
Estudiante: Eder Cárdenas - Grupo 13 

Aquí llevé al dashboard el EDA de mi Tarea 3 (sismos significativos 1965-2016, USGS/Kaggle),
pensando en alguien que no sabe de estadística.
Orden de la página: título, filtros a la izquierda, métricas y cuatro pestañas.
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.express as px
import seaborn as sns
import streamlit as st
from scipy import stats

st.set_page_config(page_title="Sismos significativos 1965–2016", page_icon="🌎", layout="wide")

# ---------- Colores y constantes (uso el azul y el turquesa de la UNAD) ----------
AZUL, TURQUESA, NARANJA, CLARO = "#0F4C81", "#00A9B7", "#F29A1F", "#9AD6DC"
CATEGORIAS = ["Moderado (<6,0)", "Fuerte (6,0–6,9)", "Mayor (7,0–7,9)", "Gran (≥8,0)"]
COLOR_CAT = dict(zip(CATEGORIAS, [CLARO, TURQUESA, AZUL, NARANJA]))
TIPOS = {"Earthquake": "Sismo", "Nuclear Explosion": "Explosión nuclear",
         "Explosion": "Explosión", "Rock Burst": "Estallido de roca"}
RUTA_DATOS = "database.csv"
sns.set_theme(style="whitegrid", rc={"axes.edgecolor": "#C9D3DD", "grid.color": "#E6ECF1"})


def miles(x):
    """Pone el punto de miles, como se escribe en Colombia: 23412 -> 23.412"""
    return f"{x:,.0f}".replace(",", ".")


def dec(x, n=2):
    """Pone la coma decimal: 5.883 -> 5,88"""
    return f"{x:,.{n}f}".replace(",", "X").replace(".", ",").replace("X", ".")


@st.cache_data
def cargar_datos() -> pd.DataFrame:
    """Leo el CSV una sola vez (cache) y preparo las columnas que necesito."""
    df = pd.read_csv(RUTA_DATOS, usecols=["Date", "Latitude", "Longitude", "Type",
                                          "Depth", "Magnitude", "Magnitude Type", "ID"])
    df["Fecha"] = pd.to_datetime(df["Date"], format="mixed", errors="coerce", utc=True).dt.tz_localize(None)
    df["Año"] = df["Fecha"].dt.year
    df["Tipo de evento"] = df["Type"].map(TIPOS).fillna(df["Type"])
    df["Categoría de magnitud"] = pd.cut(df["Magnitude"], bins=[0, 6, 7, 8, 10],
                                         labels=CATEGORIAS, right=False)
    return df.dropna(subset=["Año", "Magnitude", "Depth"])


# ---------- Gráficos: todos reciben el DataFrame filtrado (dff) para que cambien con los filtros ----------
def fig_barras(d):
    conteo = d["Categoría de magnitud"].value_counts().reindex(CATEGORIAS).fillna(0)
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(range(4), conteo.values, color=[COLOR_CAT[c] for c in CATEGORIAS])
    ax.set_xticks(range(4), [c.replace(" (", "\n(") for c in CATEGORIAS], fontsize=9)
    ax.bar_label(ax.containers[0], labels=[miles(v) for v in conteo.values], padding=2, fontsize=9)
    ax.set_title("Cantidad de sismos según su fuerza")
    ax.set_xlabel("Categoría de magnitud"); ax.set_ylabel("Número de eventos")
    sns.despine(); fig.tight_layout()
    return fig


def fig_linea(d):
    anual = d.groupby("Año").size().reset_index(name="n")
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(anual["Año"], anual["n"], color=AZUL, marker="o", ms=3, label="Eventos por año")
    if len(anual) >= 3:
        z = np.polyfit(anual["Año"], anual["n"], 1)
        ax.plot(anual["Año"], np.polyval(z, anual["Año"]), "--", color=NARANJA, label="Tendencia general")
    ax.set_title("Eventos registrados por año")
    ax.set_xlabel("Año"); ax.set_ylabel("Número de eventos"); ax.legend(frameon=False, fontsize=9)
    sns.despine(); fig.tight_layout()
    return fig


def fig_boxplot(d):
    fig, axes = plt.subplots(1, 2, figsize=(6, 4))
    sns.boxplot(y=d["Magnitude"], ax=axes[0], color=CLARO, width=.45, fliersize=2)
    axes[0].set_title("Fuerza (magnitud)"); axes[0].set_ylabel("Magnitud"); axes[0].set_xlabel("")
    sns.boxplot(y=d["Depth"], ax=axes[1], color=TURQUESA, width=.45, fliersize=2)
    axes[1].set_title("Profundidad"); axes[1].set_ylabel("Profundidad (km)"); axes[1].set_xlabel("")
    fig.suptitle("¿Qué tan fuertes y qué tan profundos son los sismos?", fontsize=11)
    sns.despine(); fig.tight_layout()
    return fig


def fig_mapa(d, tope=4000):
    """Mapa interactivo. Si hay más de 4.000 puntos, dejo siempre los de magnitud >= 7 y tomo una muestra del resto."""
    if len(d) <= tope:
        m = d
    else:
        grandes = d[d["Magnitude"] >= 7]
        resto = d[d["Magnitude"] < 7]
        m = pd.concat([grandes, resto.sample(max(tope - len(grandes), 0), random_state=42)])
    m = m.assign(Tamaño=(m["Magnitude"] - 5) ** 3 + 1)
    fig = px.scatter_geo(
        m, lat="Latitude", lon="Longitude", color="Depth", size="Tamaño", size_max=16,
        color_continuous_scale=[[0, "#FADBD8"], [0.35, "#E74C3C"], [1, "#78281F"]], # Escala de rojos
        hover_name="Tipo de evento",
        hover_data={"Magnitude": ":.1f", "Depth": ":.0f", "Año": True, "Latitude": False,
                    "Longitude": False, "Tamaño": False},
        labels={"Depth": "Profundidad (km)", "Magnitude": "Magnitud"},
        projection="natural earth", opacity=.7)
    fig.update_geos(showland=True, landcolor="#F1F5F8", showocean=True, oceancolor="#EAF6F8",
                    showcountries=True, countrycolor="#C9D3DD")
    fig.update_layout(margin=dict(l=0, r=0, t=10, b=0), height=470,
                      coloraxis_colorbar=dict(title="Profundidad (km)"))
    return fig, len(m)


# ---------- Carga de datos ----------
try:
    df = cargar_datos()
except FileNotFoundError:
    st.error("No se encontró `database.csv`. Debe estar en la misma carpeta que `app.py`.")
    st.stop()

# ---------- Barra lateral: filtros (uno categórico y uno numérico como mínimo, yo puse cuatro) ----------
with st.sidebar:
    st.header("Filtros")
    tipos = st.multiselect("Tipo de evento", sorted(df["Tipo de evento"].unique()),
                           default=sorted(df["Tipo de evento"].unique()))
    cats = st.multiselect("Categoría de magnitud", CATEGORIAS, default=CATEGORIAS)
    p_min, p_max = int(np.floor(df["Depth"].min())), int(np.ceil(df["Depth"].max()))
    rango_prof = st.slider("Profundidad (km)", p_min, p_max, (p_min, p_max))
    a_min, a_max = int(df["Año"].min()), int(df["Año"].max())
    rango_anio = st.slider("Años", a_min, a_max, (a_min, a_max))
    st.divider()
    st.caption("Datos: USGS, catálogo de sismos significativos (magnitud ≥ 5,5), "
               "publicado en Kaggle. Registros de 1965 a 2016.")

filtro = (df["Tipo de evento"].isin(tipos) & df["Categoría de magnitud"].isin(cats)
          & df["Depth"].between(*rango_prof) & df["Año"].between(*rango_anio))
dff = df[filtro]

# ---------- Título y métricas clave ----------
st.title("Sismos significativos del mundo, 1965–2016")
st.caption(f"Mostrando {miles(len(dff))} de {miles(len(df))} eventos · Años {rango_anio[0]}–{rango_anio[1]} · "
           f"Profundidad {rango_prof[0]}–{rango_prof[1]} km")

if dff.empty:
    st.warning("Con estos filtros no hay eventos. Amplíe la selección en la barra lateral.")
    st.stop()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Eventos", miles(len(dff)), help="Cantidad de eventos que cumplen los filtros activos.")
c2.metric("Magnitud media", dec(dff["Magnitude"].mean()), help="Fuerza promedio de los eventos. Cada punto más equivale a un sismo bastante más fuerte.")
c3.metric("Desviación estándar de la magnitud", dec(dff["Magnitude"].std()) if len(dff) > 1 else "—",
              help="Cuánto se alejan, en promedio, los eventos de la magnitud media. Más alta = más variedad de fuerzas.")
c4.metric("Profundidad media", f"{dec(dff['Depth'].mean(), 1)} km", help="Distancia promedio desde la superficie hasta donde se origina el evento.")

t_exp, t_vis, t_val, t_hal = st.tabs(["Exploración de datos", "Visualizaciones",
                                       "Validación estadística", "Hallazgos"])

# ---------- Exploración ----------
with t_exp:
    st.subheader("Tabla de datos filtrados")
    tabla = dff[["Fecha", "Tipo de evento", "Magnitude", "Depth", "Latitude", "Longitude"]].rename(
        columns={"Magnitude": "Magnitud", "Depth": "Profundidad (km)", "Latitude": "Latitud",
                 "Longitude": "Longitud"})
    st.dataframe(tabla, hide_index=True, height=320)
    st.download_button("Descargar esta tabla (CSV)", tabla.to_csv(index=False).encode("utf-8-sig"),
                       file_name="sismos_filtrados.csv", mime="text/csv")
    st.subheader("Resumen por tipo de evento")
    resumen = dff.groupby("Tipo de evento").agg(
        Eventos=("ID", "count"), **{"Magnitud media": ("Magnitude", "mean"),
                                    "Profundidad mediana (km)": ("Depth", "median")}).round(2)
    st.dataframe(resumen)
    with st.expander("Detalle técnico: cómo se prepararon los datos"):
        st.markdown("- Se usan las columnas fecha, tipo, magnitud, profundidad y coordenadas.\n"
                    "- Las fechas vienen en dos formatos y se unificaron.\n"
                    "- La categoría de magnitud se creó con cortes: menos de 6, 6 a 6,9, 7 a 7,9 y 8 o más.")

# ---------- Visualizaciones ----------
with t_vis:
    st.subheader("¿Dónde ocurren los sismos?")
    fig, n_mapa = fig_mapa(dff)
    st.plotly_chart(fig, width="stretch")
    aviso = f" (se muestran {miles(n_mapa)} eventos: todos los de magnitud 7 o más y una muestra al azar del resto)" if n_mapa < len(dff) else ""
    st.caption(f"Cada punto es un evento{aviso}. Más grande = más fuerte; más oscuro = más profundo. "
               "Los puntos forman bandas que siguen los bordes de las placas, sobre todo alrededor del Pacífico.")
    ca, cb = st.columns(2)
    with ca:
        st.pyplot(fig_linea(dff))
        st.caption("Cómo leer: la línea azul muestra cuántos eventos se registran cada año; la punteada, la tendencia general.")
    with cb:
        st.pyplot(fig_barras(dff))
        st.caption("Cómo leer: cada barra cuenta los eventos de una categoría. Los más fuertes son poco frecuentes.")
    cc, _ = st.columns(2)
    with cc:
        st.pyplot(fig_boxplot(dff))
        st.caption("Cómo leer: la caja contiene la mitad central de los datos y la línea interna es la mediana; "
                   "los puntos sueltos son eventos fuera de lo habitual.")

# ---------- Validación estadística ----------
with t_val:
    st.subheader("¿Los sismos y las explosiones nucleares tienen la misma fuerza?")
    g1 = dff.loc[dff["Tipo de evento"] == "Sismo", "Magnitude"]
    g2 = dff.loc[dff["Tipo de evento"] == "Explosión nuclear", "Magnitude"]
    if len(g1) < 2 or len(g2) < 2:
        st.info("Para comparar se necesitan sismos y explosiones nucleares en los filtros actuales. "
                "Incluya ambos tipos de evento en la barra lateral.")
    else:
        t, p = stats.ttest_ind(g1, g2, equal_var=False)
        dif = g1.mean() - g2.mean()
        sp = np.sqrt(((len(g1) - 1) * g1.var() + (len(g2) - 1) * g2.var()) / (len(g1) + len(g2) - 2))
        d_cohen = dif / sp
        if p < 0.05:
            st.success(f"La fuerza media de los sismos ({dec(g1.mean())}) y la de las explosiones nucleares "
                       f"({dec(g2.mean())}) difieren en {dec(abs(dif))} puntos. Esa diferencia es demasiado grande "
                       "para ser casualidad.")
        else:
            st.info(f"La fuerza media de los sismos ({dec(g1.mean())}) y la de las explosiones nucleares "
                    f"({dec(g2.mean())}) es casi igual. Con estos datos no se puede afirmar que haya diferencia.")
        st.caption("Lo que sí distingue a los dos tipos de evento es la profundidad: "
                   f"los sismos tienen una mediana de {dec(dff.loc[dff['Tipo de evento'] == 'Sismo', 'Depth'].median(), 0)} km "
                   f"y las explosiones nucleares de {dec(dff.loc[dff['Tipo de evento'] == 'Explosión nuclear', 'Depth'].median(), 1)} km.")
        with st.expander("Detalle técnico"):
            st.markdown(
                f"- **H0:** la magnitud media de sismos y explosiones nucleares es igual. **H1:** es distinta.\n"
                f"- Sismos: n = {miles(len(g1))}, media = {dec(g1.mean(), 3)} · "
                f"Explosiones nucleares: n = {miles(len(g2))}, media = {dec(g2.mean(), 3)}\n"
                f"- Prueba t de Welch (`scipy.stats.ttest_ind`, `equal_var=False`): t = {dec(t, 3)}, "
                f"p-value = {dec(p, 4)}\n"
                f"- Tamaño del efecto (d de Cohen) = {dec(d_cohen, 2)}\n"
                f"- Con α = 0,05, {'se rechaza H0' if p < 0.05 else 'no se rechaza H0'}.\n"
                f"- Los grupos son muy desiguales en tamaño; no rechazar H0 no demuestra que las medias sean idénticas.")

# ---------- Hallazgos: mi narrativa para alguien que no sabe de estadística ----------
with t_hal:
    st.caption(f"Los hallazgos se refieren al conjunto completo de datos ({miles(len(df))} eventos), "
               "no a los filtros activos.")
    texto, graficos = st.columns([3, 2])
    with texto:
        st.markdown("""
#### ¿Qué analicé?
Revisé el registro del Servicio Geológico de Estados Unidos con los sismos más importantes del planeta entre 1965 y 2016: 23.412 eventos de magnitud 5,5 o más, de los cuales 175 fueron explosiones nucleares. De cada uno se conoce la fecha, el lugar, la fuerza y la profundidad.

#### ¿Qué encontré?
- Siete de cada diez eventos son de fuerza moderada (menos de 6,0). Los muy grandes, de 8 o más, son solo 40 en más de cinco décadas.
- La mayoría ocurre cerca de la superficie: la mitad está a menos de 33 km. Unos pocos llegan a 700 km de profundidad.
- Un sismo más profundo no tiende a ser ni más fuerte ni más débil: la profundidad y la fuerza prácticamente no se relacionan.
- Cada año se registran más eventos (unos 4 más por año, en promedio), pero la fuerza media se mantiene en torno a 5,9.
- Los sismos y las explosiones nucleares tienen una fuerza media casi igual; con estos datos no se puede afirmar que haya diferencia.
- Los registros hechos con más estaciones para medir la profundidad también tienden a tener más estaciones para medir la fuerza. Esto no significa que una cosa provoque la otra: ambas reflejan qué tan bien fue captado el evento. Solo 636 registros tienen ambos datos, así que no conviene generalizar.

#### ¿Qué significa?
Que el aumento de eventos por año no prueba que haya más actividad sísmica: puede deberse a que hoy hay más y mejores instrumentos para detectarlos. También significa que la profundidad de un sismo no sirve para anticipar qué tan fuerte será.

#### ¿Qué se recomendaría?
- Priorizar la prevención en las zonas donde se concentran los sismos grandes, que el mapa muestra a lo largo de los bordes del océano Pacífico.
- No usar la profundidad como señal para estimar la fuerza de un sismo.
- Comparar los años con cautela, porque la forma de registrar cambió con el tiempo.
- Recordar que el registro solo incluye sismos de magnitud 5,5 o más; no describe los temblores pequeños.
""")
    with graficos:
        st.pyplot(fig_barras(df))
        st.caption("Casi todos los eventos son moderados o fuertes.")
        st.pyplot(fig_linea(df))
        st.caption("Más eventos registrados cada año; la causa probable es una mejor detección.")
