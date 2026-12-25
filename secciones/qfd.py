import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from potalib import estilo
from potalib.datos import cargar
from potalib.estilo import SECUENCIAL, TINTA, TINTA_2, VERDE_MARCA
from potalib.modelos import CARACTERISTICAS, NECESIDADES, RELACIONES, jerarquizar, qfd

df = cargar()
w = st.session_state.get("w_neg", 0.7)
jer = jerarquizar(df, w).set_index("ID")
ids = [n["id"] for n in NECESIDADES]
nombres = {n["id"]: n["necesidad"] for n in NECESIDADES}

estilo.encabezado(
    "Despliegue de la función de calidad",
    "Matriz exploratoria necesidades–requisitos",
    "Primera aproximación a la Casa de la Calidad: las necesidades jerarquizadas se cruzan con características "
    "técnicas medibles de la peladora automatizada. Las relaciones se pueden editar para examinar cómo cambian las "
    "prioridades.",
)
estilo.nota(f"Pesos de las necesidades tomados de la sección Necesidades ({w:.0%} negocios, {1 - w:.0%} hogares). "
            "Las tres casas formales, con techo de correlaciones y evaluación competitiva, se documentan en el informe.")

if "rel" not in st.session_state:
    st.session_state.rel = pd.DataFrame(RELACIONES, index=ids, columns=CARACTERISTICAS["Código"])

base = st.session_state.rel.copy()
base.insert(0, "Peso", jer.loc[ids, "Importancia"].round(2).to_numpy())
base.insert(0, "Necesidad", [f"{i} · {nombres[i]}" for i in ids])

with st.expander("Editar matriz de relaciones (0 · 1 · 3 · 9)", expanded=False):
    cfg = {c: st.column_config.SelectboxColumn(c, options=[0, 1, 3, 9], width="small", required=True)
           for c in CARACTERISTICAS["Código"]}
    cfg["Necesidad"] = st.column_config.TextColumn("Necesidad", width="medium", disabled=True)
    cfg["Peso"] = st.column_config.NumberColumn("Peso", format="%.2f", disabled=True)
    editada = st.data_editor(base, column_config=cfg, hide_index=True, use_container_width=True, key="editor_rel")
    st.session_state.rel = editada[CARACTERISTICAS["Código"]].set_index(pd.Index(ids)).astype(int)
    if st.button("Restablecer relaciones iniciales", icon=":material/restart_alt:"):
        st.session_state.rel = pd.DataFrame(RELACIONES, index=ids, columns=CARACTERISTICAS["Código"])
        st.session_state.pop("editor_rel", None)
        st.rerun()
    st.caption(" · ".join(f"**{r['Código']}** {r['Característica']}" for _, r in CARACTERISTICAS.iterrows()))

rel = st.session_state.rel
res = qfd(jer["Importancia"], rel)

c1, c2, c3 = st.columns(3)
for col, (_, r), lugar in zip((c1, c2, c3), res.head(3).iterrows(), ("1.ª", "2.ª", "3.ª")):
    col.metric(f"{lugar} prioridad técnica", f"{r['Código']} · " + estilo.es(f"{r['Prioridad %']:.1f} %"), r["Característica"], delta_color="off", delta_arrow="off")

st.write("")
a, b = st.columns([1.35, 1], gap="medium")
with a:
    z = rel.to_numpy()
    etiquetas_y = [f"{i} · {nombres[i]}" for i in ids]
    fig = go.Figure(go.Heatmap(
        z=z, x=[f"{c}" for c in rel.columns], y=etiquetas_y, zmin=0, zmax=9,
        colorscale=[[i / (len(SECUENCIAL) - 1), c] for i, c in enumerate(SECUENCIAL)], showscale=False,
        xgap=3, ygap=3, text=[[str(v) if v else "" for v in fila] for fila in z], texttemplate="%{text}",
        textfont=dict(size=12), customdata=[[CARACTERISTICAS.set_index("Código").loc[c, "Característica"] for c in rel.columns]] * len(ids),
        hovertemplate="<b>%{y}</b><br>%{x} · %{customdata}<br>Relación: %{z}<extra></extra>"))
    fig.update_layout(title="Relaciones necesidad–característica", height=520,
                      yaxis=dict(autorange="reversed", tickfont=dict(color=TINTA, size=11)), xaxis=dict(side="top"),
                      margin=dict(t=80))
    estilo.grafico(fig)
with b:
    o = res.iloc[::-1]
    fig = go.Figure(go.Bar(
        x=o["Prioridad %"], y=[f"{c} · {n}" for c, n in zip(o["Código"], o["Característica"])], orientation="h",
        marker=dict(color=VERDE_MARCA, cornerradius=4), text=[estilo.es(f"{v:.1f} %") for v in o["Prioridad %"]],
        textposition="outside", textfont=dict(color=TINTA_2), cliponaxis=False, customdata=o["Puntaje"],
        hovertemplate="<b>%{y}</b><br>Puntaje %{customdata:.1f} · %{x:.1f} %<extra></extra>"))
    fig.update_layout(title="Prioridad técnica relativa", height=520,
                      xaxis=dict(showgrid=False, showticklabels=False, range=[0, o["Prioridad %"].max() * 1.3]),
                      yaxis=dict(tickfont=dict(color=TINTA, size=11)))
    estilo.grafico(fig)

st.subheader("Características técnicas priorizadas")
tabla = res.copy()
tabla.insert(0, "Prioridad", range(1, len(tabla) + 1))
st.dataframe(tabla, hide_index=True, use_container_width=True,
             column_config={"Puntaje": st.column_config.NumberColumn(format="%.1f"),
                            "Prioridad %": st.column_config.ProgressColumn("Prioridad %", format="%.1f %%", min_value=0,
                                                                           max_value=float(tabla["Prioridad %"].max()))})
st.download_button("Descargar matriz y resultados (CSV)",
                   rel.assign(Peso=jer.loc[ids, "Importancia"].round(3)).to_csv().encode("utf-8-sig"),
                   "potatech_qfd_relaciones.csv", "text/csv", icon=":material/download:")

with st.expander("Fórmulas"):
    st.latex(r"P_j=\sum_i w_i\,r_{ij}\qquad R_j=100\,\frac{P_j}{\sum_k P_k}")
    st.markdown("*w<sub>i</sub>*: importancia de la necesidad (1–5) · *r<sub>ij</sub>*: relación 9 fuerte, 3 media, "
                "1 débil, 0 nula · *P<sub>j</sub>*: puntaje de la característica · *R<sub>j</sub>*: prioridad relativa. "
                "Las metas son preliminares y se verifican en la segunda fase.", unsafe_allow_html=True)
