import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from potalib import estilo
from potalib.datos import HOGAR, NEGOCIO, cargar
from potalib.estilo import AZUL, NARANJA, TINTA, TINTA_2, VERDE_MARCA
from potalib.modelos import DESCARTADAS, NECESIDADES, jerarquizar

df = cargar()
n_neg, n_hog = (df.perfil == NEGOCIO).sum(), (df.perfil == HOGAR).sum()

estilo.encabezado(
    "Voz del cliente",
    "Jerarquización de necesidades",
    "Cada necesidad de la peladora automatizada se sostiene en respuestas concretas de la encuesta. Su importancia "
    "combina cuántas personas de cada segmento la mencionaron, con un peso mayor para los negocios, que son el usuario "
    "objetivo de un equipo de 25 lb por lote.",
)

w = st.slider("Peso del segmento de negocios en el puntaje combinado", 0.0, 1.0,
              st.session_state.get("w_neg", 0.7), 0.05,
              help="0 = solo hogares · 1 = solo negocios. La matriz QFD usa este mismo valor.")
st.session_state["w_neg"] = w
t = jerarquizar(df, w)
st.session_state["pesos_necesidades"] = t.set_index("ID")["Importancia"]

top = t.iloc[0]
c1, c2, c3 = st.columns(3)
c1.metric("Necesidad prioritaria", top.ID, top.Necesidad, delta_color="off", delta_arrow="off")
c2.metric("Necesidades evaluadas", f"{len(t)}", "con evidencia en la encuesta", delta_color="off", delta_arrow="off")
c3.metric("Mezcla de segmentos", f"{w:.0%} negocios", f"{1 - w:.0%} hogares", delta_color="off", delta_arrow="off")

st.write("")
orden = t.iloc[::-1]
fig = make_subplots(rows=1, cols=2, shared_yaxes=True, horizontal_spacing=0.04, column_widths=[0.45, 0.55],
                    subplot_titles=("Importancia (1–5)", "Personas que la mencionan (% de su segmento)"))
fig.add_bar(x=orden.Importancia, y=orden.Necesidad, orientation="h", marker=dict(color=VERDE_MARCA, cornerradius=4),
            text=[estilo.es(f"{v:.2f}") for v in orden.Importancia], textposition="outside", textfont=dict(color=TINTA_2),
            cliponaxis=False, showlegend=False, customdata=orden[["ID", "Peso %"]],
            hovertemplate="<b>%{customdata[0]} · %{y}</b><br>Importancia %{x:.2f} · peso %{customdata[1]:.1f} %<extra></extra>",
            row=1, col=1)
for nombre, col_f, col_m, n_s, color in (("Hogares", "f_hog", "m_hog", n_hog, NARANJA),
                                         ("Negocios", "f_neg", "m_neg", n_neg, AZUL)):
    fig.add_bar(x=orden[col_f] * 100, y=orden.Necesidad, orientation="h", name=f"{nombre} (n = {n_s})",
                marker=dict(color=color, cornerradius=3), customdata=orden[col_m],
                hovertemplate="%{y}<br>%{customdata} de " + str(n_s) + " " + nombre.lower() + " (%{x:.1f} %)<extra></extra>",
                row=1, col=2)
fig.update_layout(height=560, barmode="group", bargap=0.25, bargroupgap=0.06, margin=dict(t=90),
                  legend=dict(x=0.47, y=1.08, traceorder="reversed"))
fig.update_xaxes(range=[0, 5.9], showgrid=False, showticklabels=False, row=1, col=1)
fig.update_xaxes(ticksuffix=" %", row=1, col=2)
fig.update_yaxes(tickfont=dict(color=TINTA, size=12), row=1, col=1)
fig.update_annotations(font=dict(size=14, color=TINTA), x=None, xanchor="left")
fig.layout.annotations[0].x, fig.layout.annotations[1].x = 0.0, 0.47
estilo.grafico(fig)

st.subheader("Tabla de necesidades y respuesta del diseño")
_ev = {n["id"]: n["evidencia"] for n in NECESIDADES}


def _tiene(i: str, prefijo: str) -> bool:
    return any(c.startswith(prefijo) for c in _ev[i])


vista = t.assign(
    Negocios=[f"{m} de {n_neg}" if _tiene(i, "N_") else "—" for i, m in zip(t.ID, t.m_neg)],
    Hogares=[f"{m} de {n_hog}" if _tiene(i, "H_") else "—" for i, m in zip(t.ID, t.m_hog)],
)[["Rango", "ID", "Necesidad", "Negocios", "Hogares", "Importancia", "Peso %", "Respuesta"]]
st.dataframe(
    vista, hide_index=True, use_container_width=True, height=36 * (len(vista) + 1) + 4,
    column_config={
        "Importancia": st.column_config.ProgressColumn("Importancia", format="%.2f", min_value=0, max_value=5),
        "Peso %": st.column_config.NumberColumn("Peso %", format="%.1f"),
        "Respuesta": st.column_config.TextColumn("Cómo responde la máquina", width="large"),
    },
)
st.download_button("Descargar jerarquización (CSV)", t.to_csv(index=False).encode("utf-8-sig"),
                   "potatech_necesidades.csv", "text/csv", icon=":material/download:")

with st.expander("Método de cálculo y evidencia de cada necesidad"):
    st.markdown("Para cada necesidad *i* y segmento *s*, se cuenta a las personas que eligieron al menos una de las "
                "respuestas asociadas (sin contar dos veces a quien marcó varias):")
    st.latex(r"f_{i,s}=\frac{\text{personas de } s \text{ que mencionan } i}{n_s}\qquad "
             r"F_i=w\,f_{i,\mathrm{neg}}+(1-w)\,f_{i,\mathrm{hog}}")
    st.latex(r"I_i=1+4\,\frac{F_i}{\max_k F_k}\qquad \text{peso}_i=\frac{I_i}{\sum_k I_k}")
    for n in NECESIDADES:
        partes = [f"**{col.replace('N_', 'Negocios ').replace('H_', 'Hogares ')}**: " + "; ".join(f"«{r}»" for r in rs)
                  for col, rs in n["evidencia"].items()]
        st.markdown(f"- **{n['id']} · {n['necesidad']}** ← " + " · ".join(partes))
    st.markdown("**Respuestas no trasladadas:** " + "; ".join(f"«{k}» ({v})" for k, v in DESCARTADAS.items()) + ".")
estilo.nota("La ponderación es una decisión de ingeniería documentada y ajustable; las Casas de la Calidad del informe "
            "parten de estos pesos y los justifican.")
