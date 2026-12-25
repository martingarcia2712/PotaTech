import plotly.graph_objects as go
import streamlit as st

from potalib import estilo, graficos
from potalib.datos import HOGAR, HOGARES, NEGOCIO, NEGOCIOS, NO_APLICA, POR_CODIGO, cargar, escala_numerica, frecuencias
from potalib.estilo import AZUL, COLOR_SEGMENTO, NARANJA, TINTA_2

df = cargar()

estilo.encabezado(
    "Procesamiento estadístico",
    "Resultados por perfil",
    "Recuentos y porcentajes de cada grupo con su propio denominador. En los negocios (n = 16) una respuesta "
    "equivale a 6,25 puntos porcentuales; en selección múltiple los porcentajes pueden sumar más de 100 %.",
)

izq, der = st.columns([1, 1.35], gap="large")
with izq:
    perfiles = df.perfil.value_counts().reindex([HOGAR, NEGOCIO, NO_APLICA])
    estilo.grafico(graficos.dona(perfiles, [COLOR_SEGMENTO[k] for k in perfiles.index],
                                 "Participantes por perfil (P1)", f"<b>{len(df)}</b><br><span style='font-size:12px'>respuestas</span>"))
with der:
    # Utilidad percibida comparada entre segmentos (escala 1–5).
    esc = {"Negocios": escala_numerica(df.N_P6), "Hogares": escala_numerica(df.H_P7)}
    fig = go.Figure()
    for nombre, color in (("Negocios", AZUL), ("Hogares", NARANJA)):
        s = esc[nombre]
        pct = s.value_counts(normalize=True).reindex([1, 2, 3, 4, 5], fill_value=0) * 100
        cnt = s.value_counts().reindex([1, 2, 3, 4, 5], fill_value=0)
        fig.add_bar(x=["1 · Nada", "2 · Poco", "3 · Moderada", "4 · Útil", "5 · Muy útil"], y=pct, name=f"{nombre} (n = {len(s)})",
                    marker=dict(color=color, cornerradius=4), customdata=cnt,
                    hovertemplate="%{x}<br>%{y:.1f} % (%{customdata} respuestas)<extra>" + nombre + "</extra>")
    fig.update_layout(title="Utilidad percibida del equipo (escala 1–5)", barmode="group", bargap=0.3, bargroupgap=0.08,
                      yaxis=dict(title="% del grupo", ticksuffix=" %"), height=340, margin=dict(t=84, b=30))
    estilo.grafico(fig)

st.write("")
seg = st.segmented_control("Segmento", ["Negocios de alimentos", "Hogares"], default="Negocios de alimentos")
es_neg = seg != "Hogares"
datos = df[df.perfil == (NEGOCIO if es_neg else HOGAR)]
color = AZUL if es_neg else NARANJA
util = escala_numerica(datos.N_P6 if es_neg else datos.H_P7)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Participantes", f"{len(datos)}", estilo.es(f"{len(datos) / len(df):.1%} de la muestra"), delta_color="off", delta_arrow="off")
c2.metric("Utilidad media (1–5)", estilo.es(f"{util.mean():.2f}"), estilo.es(f"mediana {util.median():.0f} · DE {util.std():.2f}"), delta_color="off", delta_arrow="off")
if es_neg:
    fav = datos.N_P7.isin(["Definitivamente la utilizaría", "Probablemente la utilizaría"]).sum()
    c3.metric("Usaría el equipo", f"{fav / len(datos):.0%}", f"{fav} de {len(datos)} · definitiva o probable", delta_color="off", delta_arrow="off")
    barato = datos.N_P12.isin(["Menos de USD 200", "USD 200–399"]).sum()
    c4.metric("Precio máximo < USD 400", f"{barato / len(datos):.0%}", f"{barato} de {len(datos)}", delta_color="off", delta_arrow="off")
else:
    fav = datos.H_P8.isin(["Definitivamente sí", "Probablemente sí"]).sum()
    c3.metric("Compraría el equipo", f"{fav / len(datos):.0%}", f"{fav} de {len(datos)} · definitiva o probable", delta_color="off", delta_arrow="off")
    barato = datos.H_P12.isin(["Menos de USD 50", "USD 50–99"]).sum()
    c4.metric("Precio máximo < USD 100", f"{barato / len(datos):.0%}", f"{barato} de {len(datos)}", delta_color="off", delta_arrow="off")

st.write("")
a, b = st.columns(2, gap="medium")
claves = ("N_P9", "N_P10") if es_neg else ("H_P4", "H_P10")
for col, cod in zip((a, b), claves):
    p = POR_CODIGO[cod]
    with col:
        estilo.grafico(graficos.barras(frecuencias(datos, p), f"{p.numero} · {p.corto}", color, 30))

st.subheader("Explora cualquier pregunta")
lista = NEGOCIOS if es_neg else HOGARES
p = st.selectbox("Pregunta", lista, format_func=lambda q: f"{q.numero} · {q.texto}", label_visibility="collapsed")
tabla = frecuencias(datos, p)
g, t = st.columns([1.6, 1], gap="medium")
with g:
    estilo.grafico(graficos.barras(tabla, f"{p.numero} · {p.corto}  (n = {tabla.attrs['n']})", color, 38))
with t:
    st.dataframe(tabla, hide_index=True, use_container_width=True,
                 column_config={"%": st.column_config.ProgressColumn("%", format="%.1f %%", min_value=0, max_value=100)})
    if p.tipo == "multiple":
        st.caption("Selección múltiple: el porcentaje se calcula sobre quienes respondieron la pregunta.")
    if "corte" in p.texto.lower():
        st.caption("El enunciado menciona el corte porque el cuestionario evaluó la versión anterior del concepto. "
                   "La respuesta se interpreta como interés por mecanizar la preparación de la papa.")

estilo.nota("Las cifras describen la muestra y orientan el diseño; no se extrapolan como estimaciones poblacionales.")
