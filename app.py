"""Tarea 4 – Dashboard definitivo después de IA T4-B y T4-C.
Adaptación de la versión inicial revisada por Google Gemini.
Dataset: Significant Earthquakes, 1965–2016.
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import streamlit as st

CATEGORIAS = ["Baja", "Intermedia", "Alta"]
COLORES = ["skyblue", "lightgreen", "salmon"]
RUTA = Path(__file__).resolve().parent / "database.csv"
PESTANAS = ["Exploración", "Visualizaciones", "Validación estadística", "Hallazgos"]
AVISO_GENERAL = "Resultados del conjunto completo de terremotos. Los filtros laterales no cambian esta sección."


# 1. Preparación y estadísticas generales (caché de datos, no de figuras).
@st.cache_data
def cargar_datos(ruta, version_archivo):
    # La fecha de modificación y el tamaño invalidan la caché si cambia el CSV.
    df = pd.read_csv(ruta)
    requeridas = {"Type", "Magnitude Type", "Magnitude", "Depth"}
    faltantes = requeridas - set(df.columns)
    if faltantes:
        raise ValueError(f"Columnas faltantes: {', '.join(sorted(faltantes))}")
    df = df.loc[df["Type"] == "Earthquake"].copy()
    # Cortes originales del EDA: percentiles 25 y 75, no rangos geológicos.
    df["Categoria_profundidad"] = pd.cut(
        df["Depth"].where(df["Depth"] >= 0),
        bins=[0, 15, 54.8, np.inf], labels=CATEGORIAS, include_lowest=True,
    )
    df["Tipo_magnitud"] = df["Magnitude Type"].fillna("Sin dato")
    return df


@st.cache_data
def estadisticas_generales(df):
    mag, prof = df["Magnitude"], df["Depth"]
    mb = df.loc[df["Magnitude Type"] == "MB", "Depth"].dropna()
    ms = df.loc[df["Magnitude Type"] == "MS", "Depth"].dropna()
    prueba = stats.ttest_ind(mb, ms, equal_var=False) if len(mb) > 1 and len(ms) > 1 else None
    return {
        "total": len(df), "tipos": ["Todos"] + sorted(df["Tipo_magnitud"].unique().tolist()),
        "prof_min": float(prof.min()), "prof_max": float(prof.max()),
        "mag_media": mag.mean(), "mag_min": mag.min(), "mag_max": mag.max(),
        "prof_media": prof.mean(), "prof_mediana": prof.median(),
        "correlacion": prof.corr(mag),
        "mb_n": len(mb), "ms_n": len(ms), "mb_media": mb.mean(), "ms_media": ms.mean(),
        "mb_std": mb.std(), "ms_std": ms.std(),
        "t": float(prueba.statistic) if prueba is not None else np.nan,
        "p": float(prueba.pvalue) if prueba is not None else np.nan,
    }


def filtrar_datos(df, tipo, rango):
    # Una sola máscara; no se modifica el DataFrame original.
    mascara = df["Depth"].between(*rango)
    if tipo != "Todos":
        mascara &= df["Tipo_magnitud"].eq(tipo)
    return df.loc[mascara]


def resumen_filtrado(df):
    mag = df["Magnitude"]
    return len(df), mag.mean() if mag.count() else np.nan, mag.std() if mag.count() > 1 else np.nan


def conteo_profundidad(df):
    return df["Categoria_profundidad"].value_counts().reindex(CATEGORIAS, fill_value=0)


# 2. Controles: estado persistente durante la sesión, con dos modos de rango.
def restablecer_filtros(lo, hi):
    estado = st.session_state
    estado["tipo_magnitud"] = "Todos"
    estado["modo_profundidad"] = "Deslizador"
    estado["rango_activo"] = (lo, hi)
    # Nueva identidad para reiniciar widgets sin alterar un widget ya creado.
    estado["revision_rango"] = estado.get("revision_rango", 0) + 1


def cambiar_modo():
    # El último rango válido se conserva al cambiar de modo.
    st.session_state["revision_rango"] += 1


def normalizar_cero(valor):
    # Evita residuos de coma flotante alrededor del cero en el deslizador.
    return 0.0 if abs(valor) < 1e-9 else float(valor)


def guardar_deslizador(clave):
    st.session_state["rango_activo"] = tuple(
        normalizar_cero(round(v, 10)) for v in st.session_state[clave]
    )


def guardar_exacto(clave_min, clave_max):
    estado = st.session_state
    lo, hi = float(estado[clave_min]), float(estado[clave_max])
    if lo <= hi:
        estado["rango_activo"] = (normalizar_cero(lo), normalizar_cero(hi))


def mostrar_filtros(general):
    lo, hi = general["prof_min"], general["prof_max"]
    estado = st.session_state
    if "rango_activo" not in estado:
        estado["rango_activo"] = (lo, hi)
    if "revision_rango" not in estado:
        estado["revision_rango"] = 0
    with st.sidebar:
        st.header("Filtros de exploración")
        tipo = st.selectbox("Tipo de magnitud", general["tipos"], key="tipo_magnitud",
                            help="Selecciona el método de medición de magnitud.")
        modo = st.radio("Ajustar profundidad con", ["Deslizador", "Valores exactos"],
                        key="modo_profundidad", on_change=cambiar_modo, horizontal=True)
        revision = estado["revision_rango"]
        rango = estado["rango_activo"]
        if lo == hi:
            st.caption(f"Única profundidad disponible: {lo:.2f} km.")
        elif modo == "Deslizador":
            clave = f"rango_slider_{revision}"
            st.slider("Rango de profundidad (km)", min_value=lo, max_value=hi,
                      value=rango, step=0.1, format="%.2f", key=clave,
                      on_change=guardar_deslizador, args=(clave,))
        else:
            clave_min, clave_max = f"prof_min_{revision}", f"prof_max_{revision}"
            minimo = st.number_input("Profundidad mínima (km)", min_value=lo, max_value=hi,
                                     value=float(rango[0]), step=0.1, format="%.2f", key=clave_min,
                                     on_change=guardar_exacto, args=(clave_min, clave_max))
            maximo = st.number_input("Profundidad máxima (km)", min_value=lo, max_value=hi,
                                     value=float(rango[1]), step=0.1, format="%.2f", key=clave_max,
                                     on_change=guardar_exacto, args=(clave_min, clave_max))
            if minimo > maximo:
                st.warning("La profundidad mínima no puede superar la máxima. Se mantiene el último rango válido.")
        st.caption(f"Rango aplicado: {normalizar_cero(estado['rango_activo'][0]):.2f} a {normalizar_cero(estado['rango_activo'][1]):.2f} km.")
        st.button("Restablecer filtros", on_click=restablecer_filtros, args=(lo, hi), width="stretch")
        st.info("Los filtros actualizan Exploración y Visualizaciones. Validación y Hallazgos muestran todos los terremotos.")
    return tipo, estado["rango_activo"]


# 3. Funciones de gráficos: se conservan las visualizaciones del EDA.
def grafico_frecuencia(df):
    frecuencia = df["Tipo_magnitud"].value_counts()
    fig, ax = plt.subplots(figsize=(7, max(2.1, 0.32 * len(frecuencia) + 1.3)))
    ax.barh(frecuencia.index, frecuencia.values, color="steelblue", height=0.55)
    ax.invert_yaxis()
    ax.bar_label(ax.containers[0], padding=3, fontsize=9)
    ax.set_xlim(0, frecuencia.max() * 1.23)
    ax.set_xlabel("Número de terremotos")
    ax.set_ylabel("Tipo de magnitud")
    fig.tight_layout()
    return fig


def grafico_profundidad(df):
    profundidad = df["Depth"].dropna()
    q1, q3 = profundidad.quantile([0.25, 0.75])
    limite = q3 + 1.5 * (q3 - q1)
    fig, ax = plt.subplots(figsize=(10, 2.6))
    sns.boxplot(x=profundidad, color="lightblue", ax=ax, flierprops={"markersize": 3})
    ax.axvline(limite, color="red", linestyle="--", label=f"Límite superior: {limite:.2f} km")
    ax.set_xlabel("Profundidad (km)")
    ax.legend(loc="best", fontsize=9)
    fig.tight_layout()
    return fig, limite


def grafico_circular(conteo):
    presentes = conteo[conteo > 0]
    fig, ax = plt.subplots(figsize=(6, 4))
    colores = [COLORES[CATEGORIAS.index(c)] for c in presentes.index]
    etiquetas = [f"{c}\n({n:,})" for c, n in presentes.items()]
    ax.pie(presentes.values, labels=etiquetas, colors=colores, autopct="%1.1f%%",
           startangle=90, wedgeprops={"edgecolor": "white"}, textprops={"fontsize": 10})
    ax.set_aspect("equal")
    fig.tight_layout()
    return fig


def grafico_comparativo(df, general):
    fig, ax = plt.subplots(figsize=(6, 4))
    datos = df.loc[df["Magnitude Type"].isin(["MB", "MS"])]
    sns.boxplot(data=datos, x="Magnitude Type", y="Depth", order=["MB", "MS"],
                color="lightblue", ax=ax, flierprops={"markersize": 2.5, "alpha": 0.5})
    medias = [general["mb_media"], general["ms_media"]]
    for i, media in enumerate(medias):
        if np.isfinite(media):
            ax.scatter(i, media, color="darkred", marker="D", s=40, zorder=5)
            ax.annotate(f"{media:.2f} km", (i, media), xytext=(12, 8),
                        textcoords="offset points", color="darkred", fontsize=9)
    ax.set_title("Profundidad según el método de medición")
    ax.set_xlabel("Tipo de magnitud (rombo: promedio)")
    ax.set_ylabel("Profundidad (km)")
    fig.tight_layout()
    return fig


def grafico_magnitudes(df, general):
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.histplot(df["Magnitude"].dropna(), bins=25, color="steelblue", ax=ax)
    ax.axvline(general["mag_media"], color="red", linestyle="--",
               label=f"Promedio: {general['mag_media']:.2f}")
    ax.set_title("Cómo se distribuyen las magnitudes")
    ax.set_xlabel("Magnitud")
    ax.set_ylabel("Número de terremotos")
    ax.legend()
    fig.tight_layout()
    return fig


def grafico_dispersion(df):
    # Usar todos los pares válidos del conjunto completo, sin muestreo.
    pares = df[["Depth", "Magnitude"]].dropna()
    pares = pares.loc[np.isfinite(pares).all(axis=1)]
    x = pares["Depth"].to_numpy(dtype=float)
    y = pares["Magnitude"].to_numpy(dtype=float)
    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.scatter(x, y, s=9, alpha=0.18, color="steelblue", edgecolors="none",
               label=f"Terremotos ({len(pares):,} pares válidos)")
    if len(x) >= 2 and np.ptp(x) > 0:
        ajuste = stats.linregress(x, y)
        extremos = np.array([x.min(), x.max()])
        ax.plot(extremos, ajuste.intercept + ajuste.slope * extremos,
                color="darkred", linestyle="--", linewidth=2,
                label="Tendencia lineal")
    ax.set_title("Relación entre magnitud y profundidad")
    ax.set_xlabel("Profundidad (km)")
    ax.set_ylabel("Magnitud")
    ax.legend(loc="best", fontsize=9)
    fig.tight_layout()
    return fig


def numero_es(valor, decimales=2):
    # Formato español para mantener la narrativa idéntica a la del notebook.
    return f"{valor:,.{decimales}f}".translate(str.maketrans({",": ".", ".": ","}))


def mostrar_figura(fig, ancho="stretch"):
    try:
        st.pyplot(fig, width=ancho)
    finally:
        plt.close(fig)


# 4. Presentación de cada pestaña.
def mostrar_exploracion(df):
    st.header("Exploración de datos")
    n, media, desviacion = resumen_filtrado(df)
    a, b, c = st.columns(3)
    a.metric("Cantidad de terremotos", f"{n:,}")
    b.metric("Magnitud promedio", f"{media:.2f}" if pd.notna(media) else "No disponible")
    c.metric("Desviación estándar de magnitud", f"{desviacion:.2f}" if pd.notna(desviacion) else "No disponible")
    st.caption("La desviación estándar indica cuánto varían las magnitudes respecto de su promedio.")
    nombres = {"Date": "Fecha", "Time": "Hora", "Latitude": "Latitud", "Longitude": "Longitud",
               "Depth": "Profundidad (km)", "Categoria_profundidad": "Categoría de profundidad",
               "Magnitude": "Magnitud", "Tipo_magnitud": "Tipo de magnitud"}
    tabla = df[[c for c in nombres if c in df]].rename(columns=nombres).copy()
    tabla["Categoría de profundidad"] = tabla["Categoría de profundidad"].astype("object").fillna("Sin clasificar")
    st.dataframe(tabla, width="stretch", hide_index=True)
    if n == 0:
        st.warning("No hay terremotos con los filtros seleccionados.")


def mostrar_visualizaciones(df):
    st.header("Visualizaciones exploratorias")
    st.caption(f"Resultados de los filtros activos: {len(df):,} terremotos.")
    if df.empty:
        st.warning("No hay registros para graficar. Cambie los filtros.")
        return
    izquierda, derecha = st.columns(2)
    with izquierda:
        st.subheader("Frecuencia de los tipos de magnitud")
        mostrar_figura(grafico_frecuencia(df))
    with derecha:
        st.subheader("Proporción de terremotos según su profundidad")
        conteo = conteo_profundidad(df)
        if conteo.sum() > 0:
            mostrar_figura(grafico_circular(conteo), ancho=460)
        else:
            st.info("No hay profundidades clasificadas en la selección.")
        sin_clasificar = int(df["Categoria_profundidad"].isna().sum())
        st.caption(f"Sin clasificar: {sin_clasificar:,}. Las profundidades negativas (o faltantes) no pertenecen a los rangos definidos. Los porcentajes se calculan solo con registros clasificados.")
    st.subheader("Distribución de las profundidades de los terremotos")
    if df["Depth"].notna().any():
        fig, limite = grafico_profundidad(df)
        mostrar_figura(fig, ancho=900)
        st.caption(f"La línea roja marca {limite:.2f} km: por encima de ella están valores alejados de la mayoría. No son necesariamente errores. Este límite cambia con los filtros.")
    with st.expander("¿Cómo se definieron las categorías y el límite estadístico?"):
        st.write("Baja: 0 a 15 km; intermedia: más de 15 y hasta 54,8 km; alta: más de 54,8 km. Los cortes corresponden a los percentiles 25 y 75 del EDA original, es decir, valores que delimitan aproximadamente el primer y los primeros tres cuartos de los registros. Son categorías estadísticas, no geológicas.")
        st.write("El límite superior del diagrama de caja se calcula como Q3 + 1,5 × (Q3 − Q1), usando los cuartiles de los datos filtrados.")


def mostrar_validacion(general):
    st.header("Comparación de profundidades entre MB y MS")
    st.info(AVISO_GENERAL)
    st.caption("MB: magnitud basada en ondas de cuerpo; MS: magnitud basada en ondas superficiales.")
    if general["mb_n"] < 2 or general["ms_n"] < 2 or not np.isfinite(general["p"]):
        st.warning("No hay suficientes datos válidos para comparar ambos grupos.")
        return
    a, b = st.columns(2)
    a.metric("Profundidad promedio MB", f"{general['mb_media']:.2f} km")
    b.metric("Profundidad promedio MS", f"{general['ms_media']:.2f} km")
    if general["p"] < 0.05:
        st.write(f"En los registros analizados, los terremotos medidos con MB y MS tienen profundidades promedio distintas: la diferencia es de {abs(general['mb_media'] - general['ms_media']):.2f} km. La prueba respalda esta diferencia, pero no demuestra que el método de medición sea su causa.")
    else:
        st.write("La prueba no aporta evidencia suficiente para afirmar que las profundidades promedio sean diferentes.")
    with st.expander("Detalles estadísticos – prueba t de Welch"):
        st.write(f"MB: {general['mb_n']:,} registros; desviación estándar: {general['mb_std']:.2f} km.")
        st.write(f"MS: {general['ms_n']:,} registros; desviación estándar: {general['ms_std']:.2f} km.")
        st.write(f"Estadístico t: {general['t']:.4f}; valor p: {general['p']:.4e}; nivel de significancia: 0,05.")
        st.write("La hipótesis nula plantea que ambos grupos tienen igual profundidad promedio. El valor p expresa, bajo dicha hipótesis y los supuestos de la prueba, la probabilidad de observar un resultado tan extremo como el obtenido o más extremo. Se utiliza la prueba de Welch sin suponer varianzas iguales.")


def mostrar_hallazgos(df, g):
    st.header("Hallazgos y recomendaciones")
    st.info(AVISO_GENERAL)
    st.markdown(f"""
**¿Qué analicé?**

Analicé {numero_es(g['total'], 0)} registros de terremotos ocurridos entre 1965 y 2016, pertenecientes al conjunto de datos Significant Earthquakes. El propósito fue conocer cómo se distribuyen las magnitudes y profundidades de los terremotos registrados, identificar sus principales características y explorar si existe una relación entre ambas variables.

**¿Qué encontré?**

Los terremotos analizados presentaron magnitudes entre {numero_es(g['mag_min'])} y {numero_es(g['mag_max'])}, con un promedio de {numero_es(g['mag_media'])}. En cuanto a la profundidad, el promedio fue de {numero_es(g['prof_media'])} kilómetros, aunque al menos la mitad de los registros se ubicó a {numero_es(g['prof_mediana'], 0)} kilómetros o menos. También encontré diferencias entre las profundidades promedio de los terremotos registrados mediante los tipos de magnitud MB y MS, con valores de {numero_es(g['mb_media'])} y {numero_es(g['ms_media'])} kilómetros, respectivamente.

Al comparar la magnitud y la profundidad, no observé una tendencia clara de aumento o disminución lineal de la magnitud a medida que aumenta la profundidad.

**¿Qué significa?**

Los resultados indican que conocer únicamente la profundidad de un terremoto no es suficiente para estimar adecuadamente su magnitud mediante una relación lineal. Esto no significa que ambas variables sean completamente independientes ni permite establecer relaciones de causa y efecto. Asimismo, las diferencias entre los grupos MB y MS no demuestran que el método de medición sea la causa de las diferencias de profundidad.

**¿Qué se recomendaría?**

Recomiendo examinar la magnitud y la profundidad tanto por separado como de manera conjunta, sin utilizar una como único indicador de la otra. También es conveniente complementar los promedios con gráficos que permitan comprender la distribución de los registros y revisar los valores poco habituales antes de descartarlos.

Para tomar decisiones relacionadas con el riesgo sísmico, sería necesario complementar este análisis con información sobre la ubicación de los eventos, las características del territorio y la vulnerabilidad de las construcciones y poblaciones. Los resultados obtenidos permiten comprender el comportamiento de los terremotos registrados, pero no predecir futuros eventos.
""")
    st.subheader("Gráficos de apoyo a los hallazgos")
    c1, c2 = st.columns(2)
    with c1:
        mostrar_figura(grafico_comparativo(df, g))
    with c2:
        mostrar_figura(grafico_magnitudes(df, g))
    st.subheader("Relación entre magnitud y profundidad")
    mostrar_figura(grafico_dispersion(df), ancho=900)
    st.caption("Cada punto representa un terremoto con ambos datos disponibles. La línea resume la tendencia lineal: es muy débil y no permite concluir que las variables sean independientes o que una cause la otra.")
    with st.expander("Detalle técnico y notas metodológicas"):
        st.write(f"Correlación lineal de Pearson magnitud–profundidad: {numero_es(g['correlacion'], 4)}. Un valor cercano a cero indica una asociación lineal muy débil, no ausencia de toda relación ni causalidad.")
        st.write("El gráfico de dispersión y la recta de mínimos cuadrados utilizan todos los pares válidos del conjunto completo, incluidas las profundidades negativas registradas, para conservar el criterio del EDA. El catálogo no contiene todos los terremotos del mundo.")
        st.write("MB y MS son magnitudes basadas en ondas de cuerpo y superficiales, respectivamente. Los cortes de profundidad proceden del EDA original (percentiles 25 y 75).")


# 5. Ejecución: solo se renderiza la pestaña activa (Streamlit >= 1.55).
def main():
    st.set_page_config(page_title="Actividad sísmica mundial", layout="wide")
    sns.set_theme(style="whitegrid")
    try:
        meta = RUTA.stat()
        df = cargar_datos(RUTA, (meta.st_mtime_ns, meta.st_size))
    except (OSError, ValueError) as error:
        st.error(f"No se pudo cargar database.csv: {error}")
        st.stop()
        return
    if df.empty or df["Depth"].dropna().empty:
        st.error("No hay registros de terremotos con profundidad disponible.")
        st.stop()
        return
    general = estadisticas_generales(df)
    st.title("Análisis interactivo de la actividad sísmica mundial (1965–2016)")
    st.caption("Significant Earthquakes, 1965–2016 | Programación para el análisis de datos | UNAD")
    tipo, rango = mostrar_filtros(general)
    tab1, tab2, tab3, tab4 = st.tabs(PESTANAS, key="pestana_activa", on_change="rerun")
    if tab1.open:
        with tab1:
            mostrar_exploracion(filtrar_datos(df, tipo, rango))
    if tab2.open:
        with tab2:
            mostrar_visualizaciones(filtrar_datos(df, tipo, rango))
    if tab3.open:
        with tab3:
            mostrar_validacion(general)
    if tab4.open:
        with tab4:
            mostrar_hallazgos(df, general)


if __name__ == "__main__":
    main()
