import json

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from potalib import estilo
from potalib.datos import NEGOCIO, cargar
from potalib.estilo import AQUA, AZUL, BORDE, DIVERGENTE, NARANJA, TINTA, TINTA_2, VERDE_MARCA
from potalib.modelos import DEFAULT, PESOS_INTENCION, acepta_precio, calcular, curva_precio

df = cargar()
neg = df[df.perfil == NEGOCIO]

estilo.encabezado(
    "Ciclo de vida comercial",
    "Simulador de negocio <span class='pt-acc'>a 48 meses</span>",
    "Parte del escenario base del informe (USD 1 200 de precio, USD 900 de costo variable y 132 máquinas en cuatro "
    "años) y permite contrastarlo con la demanda que se deriva de las 16 respuestas reales de negocios. Todos los "
    "supuestos son editables para explorar otros escenarios.",
    numero="05",
)

p = DEFAULT.copy()
with st.expander("Supuestos del escenario", expanded=True, icon=":material/tune:"):
    modos = {"informe": "Escenario base del informe", "encuesta": "Demanda según la encuesta"}
    m1, m2 = st.columns([1.4, 1], gap="large")
    p["modo"] = m1.segmented_control("Volumen de ventas", list(modos), format_func=modos.get, default="informe") or "informe"
    esc = m2.segmented_control("Escenario", ["Conservador", "Base", "Optimista"], default="Base") or "Base"
    a, b, c = st.columns(3, gap="large")
    with a:
        if p["modo"] == "informe":
            st.markdown("**Ventas supuestas**")
            st.caption("1, 2, 3 y 4 máquinas por trimestre en la introducción; 6, 8, 10 y 12 en el crecimiento; "
                       "12, 14, 14 y 14 en la madurez; 11, 9, 7 y 5 en el declive (132 en total), repartidas por mes.")
            etiquetas = {"P13": "Umbral «demasiado costosa» (P13)", "P12": "Precio máximo declarado (P12)"}
            p["filtro"] = st.selectbox("Contraste con la disposición de pago", list(etiquetas), format_func=etiquetas.get)
        else:
            st.markdown("**Mercado y demanda**")
            p["mercado"] = st.number_input("Negocios en el mercado objetivo", 100, 50000, DEFAULT["mercado"], 100,
                                           help="Supuesto: establecimientos de comida que pelan papa en la ciudad "
                                                "objetivo.")
            p["conversion"] = st.slider("Conversión de intención a compra", 5, 100, round(DEFAULT["conversion"] * 100), 5,
                                        format="%d %%") / 100
            etiquetas = {"P13": "Umbral «demasiado costosa» (P13)", "P12": "Precio máximo declarado (P12)",
                         "Ninguno": "Sin filtro de precio"}
            p["filtro"] = st.selectbox("Filtro de disposición de pago", list(etiquetas), format_func=etiquetas.get)
    with b:
        st.markdown("**Precio y costos (USD)**")
        p["precio"] = st.number_input("Precio de venta por máquina", 200, 10000, DEFAULT["precio"], 50)
        p["variable"] = st.number_input("Costo variable por máquina", 100, 10000, DEFAULT["variable"], 50,
                                        help="Valor del escenario base del informe; se actualizará con las "
                                             "cotizaciones del paquete de automatización.")
        p["fijo"] = st.number_input("Costo fijo mensual", 0, 20000, DEFAULT["fijo"], 10,
                                    help="USD 150 por trimestre en el informe.")
        p["garantia"] = st.select_slider("Reserva de garantía (% de ingresos)", [x / 2 for x in range(21)],
                                          DEFAULT["garantia"] * 100, format_func=lambda v: estilo.num(v, 1) + " %") / 100
        p["inversion"] = st.number_input("Capital de referencia (inversión inicial)", 0, 500000, DEFAULT["inversion"], 500)
    with c:
        st.markdown("**Operación y ciclo de vida**")
        p["capacidad"] = st.slider("Capacidad de fabricación (máquinas/mes)", 1, 40, DEFAULT["capacidad"])
        p["descuento"] = st.slider("Tasa de descuento anual", 0, 40, round(DEFAULT["descuento"] * 100), 1, format="%d %%") / 100
        p["inflacion"] = st.slider("Crecimiento anual de costos", 0, 20, round(DEFAULT["inflacion"] * 100), 1, format="%d %%") / 100
        if p["modo"] == "encuesta":
            lan, mad = st.slider("Salida al mercado y madurez (mes)", 2, 30, (DEFAULT["lanzamiento"], DEFAULT["madurez"]))
            sat, dec = st.slider("Saturación y declive (mes)", 6, 47, (DEFAULT["saturacion"], DEFAULT["declive"]))
            mad = max(mad, lan + 1)
            sat = max(sat, mad + 1)
            dec = min(max(dec, sat + 1), 47)
            p.update(lanzamiento=lan, madurez=mad, saturacion=sat, declive=dec)
        else:
            st.caption("Etapas del informe: introducción (meses 1–12), crecimiento (13–24), madurez (25–36) y "
                       "declive (37–48).")

if esc == "Conservador":
    p["factor_ventas"] = 0.7
    p["variable"] *= 1.15
elif esc == "Optimista":
    p["factor_ventas"] = 1.25
    p["variable"] *= 0.9

tabla, k = calcular(neg, p)
margen = p["precio"] - p["variable"]


def usd(v: float) -> str:
    signo = "−" if v < 0 else ""
    v = abs(v)
    return f"{signo}{v / 1000:,.1f} mil".replace(".", ",") if v >= 1000 else f"{signo}{v:,.0f}"


c1, c2, c3, c4 = st.columns(4)
c1.metric("Máquinas vendidas · 4 años", f"{int(tabla.Ventas.sum())}", f"potencial {k['potencial']:.0f}", delta_color="off", delta_arrow="off")
c2.metric("Ingresos · 4 años (USD)", usd(tabla.Ingresos.sum()))
c3.metric("VAN (USD)", usd(k["van"]), "positivo" if k["van"] > 0 else "negativo",
          delta_color="normal" if k["van"] > 0 else "inverse", delta_arrow="off")
c4.metric("Recuperación simple", f"mes {k['recuperacion']}" if k["recuperacion"] else "—",
          f"margen unitario USD {margen:,.0f}".replace(",", ".") if k["recuperacion"] else "no se recupera en 48 meses",
          delta_color="off", delta_arrow="off")

aceptan = (pd.Series(neg["N_P7"].map(PESOS_INTENCION)).gt(0)).sum()
acept = int(acepta_precio(neg, p["precio"], p["filtro"]).sum())
if p["filtro"] != "Ninguno":
    st.info(f"Con un precio de USD {p['precio']:,}".replace(",", ".") + f", {acept} de {len(neg)} negocios encuestados lo "
            "aceptarían según su respuesta a " + p["filtro"] + ". Esta brecha entre precio y disposición de pago es el "
            "hallazgo económico central: revísela en la pestaña «Precio frente a disposición».", icon=":material/info:")
if p["modo"] == "encuesta":
    estilo.nota(
        f"Potencial = negocios del mercado × promedio de (peso de intención × conversión × acepta el precio) sobre las "
        f"{len(neg)} respuestas. Pesos de intención: definitivamente 1, probablemente 0,5, tal vez 0,2, otras 0 "
        f"({aceptan} de {len(neg)} negocios con peso mayor que cero)."
    )
else:
    estilo.nota("Con los valores iniciales, el simulador reproduce el anexo comercial del informe: 132 máquinas y "
                "USD 31 424 de utilidad acumulada. Añade el VAN mensual y la recuperación con la inversión en el mes 0.")

t1, t2, t3, t4, t5 = st.tabs(["Demanda y ciclo", "Resultados y caja", "Sensibilidad", "Precio frente a disposición",
                              "Fórmulas y límites"])
colores_etapa = {"Desarrollo": "#f0efec", "Introducción y crecimiento": "#f6f0e6", "Introducción": "#f6f0e6",
                 "Crecimiento": "#eef6f1", "Madurez": "#e2eee6", "Saturación": "#fbf1df", "Declive": "#f6e7e1"}


def bandas(fig):
    for etapa, g in tabla.groupby("Etapa", sort=False):
        fig.add_vrect(x0=g.Mes.min() - 0.5, x1=g.Mes.max() + 0.5, fillcolor=colores_etapa[etapa], line_width=0, layer="below",
                      annotation_text=etapa, annotation_position="top left",
                      annotation_font=dict(size=10, color=TINTA_2))
    return fig


with t1:
    fig = go.Figure()
    fig.add_bar(x=tabla.Mes, y=tabla.Ventas, name="Ventas", marker=dict(color=AZUL, cornerradius=3),
                hovertemplate="Mes %{x}<br>%{y} máquinas vendidas<extra></extra>")
    fig.add_scatter(x=tabla.Mes, y=tabla.Demanda, name="Demanda", mode="markers", marker=dict(color=NARANJA, size=8, symbol="line-ew-open", line=dict(width=3, color=NARANJA)),
                    hovertemplate="Mes %{x}<br>Demanda %{y}<extra></extra>")
    fig.update_layout(title="Demanda y ventas mensuales (máquinas)", height=420, margin=dict(t=80),
                      xaxis=dict(title="Mes", dtick=6), yaxis=dict(title="Máquinas/mes"), bargap=0.15)
    estilo.grafico(bandas(fig))
    anual = tabla.groupby("Año")[["Ventas", "Demanda no atendida", "Ingresos", "Garantía", "Promoción", "Utilidad operativa"]].sum()
    st.dataframe(estilo.tabla_es(anual), use_container_width=True)
    st.caption("La curva describe ventas mensuales, no adopción acumulada. Las unidades no atendidas por capacidad se pierden.")

with t2:
    caja = pd.concat([pd.DataFrame({"Mes": [0], "Caja acumulada": [-p["inversion"]]}), tabla[["Mes", "Caja acumulada"]]])
    fig = go.Figure()
    fig.add_scatter(x=caja.Mes, y=caja["Caja acumulada"], mode="lines", line=dict(color=VERDE_MARCA, width=2.5),
                    fill="tozeroy", fillcolor="rgba(31,112,72,0.08)", name="Caja acumulada",
                    hovertemplate="Mes %{x}<br>USD %{y:,.0f}<extra></extra>")
    fig.add_hline(y=0, line=dict(color=BORDE, width=1.2))
    if k["recuperacion"]:
        fig.add_vline(x=k["recuperacion"], line=dict(color=NARANJA, dash="dot"),
                      annotation_text=f"Recuperación · mes {k['recuperacion']}", annotation_font=dict(color=TINTA_2, size=11))
    fig.update_layout(title="Caja acumulada con la inversión inicial (USD)", height=380, xaxis=dict(title="Mes", dtick=6),
                      yaxis=dict(title="USD", tickformat=",.0f"), showlegend=False)
    estilo.grafico(fig)
    fig = go.Figure()
    for nombre, color in (("Ingresos", AZUL), ("Costo variable", NARANJA), ("Costo fijo", "#8a928d"), ("Utilidad operativa", AQUA)):
        fig.add_scatter(x=tabla.Mes, y=tabla[nombre], mode="lines", name=nombre, line=dict(color=color, width=2),
                        hovertemplate="Mes %{x}<br>USD %{y:,.0f}<extra>" + nombre + "</extra>")
    fig.update_layout(title="Resultados mensuales (USD)", height=380, xaxis=dict(title="Mes", dtick=6),
                      yaxis=dict(tickformat=",.0f"), margin=dict(t=80))
    estilo.grafico(fig)
    eq = int(np.ceil(p["fijo"] / margen)) if margen > 0 else None
    st.markdown(f"Punto de equilibrio operativo inicial: **{eq} máquinas/mes**." if eq else
                "Sin punto de equilibrio: el margen unitario no es positivo.")
    with st.expander("Tabla mensual completa"):
        st.dataframe(estilo.tabla_es(tabla), hide_index=True, use_container_width=True)
    d1, d2 = st.columns(2)
    d1.download_button("Descargar resultados mensuales", tabla.to_csv(index=False).encode("utf-8-sig"),
                       "potatech_48_meses.csv", "text/csv", icon=":material/download:", use_container_width=True)
    d2.download_button("Descargar supuestos", json.dumps(p, indent=2, ensure_ascii=False), "potatech_supuestos.json",
                       "application/json", icon=":material/download:", use_container_width=True)

with t3:
    fp = [0.8, 0.9, 1.0, 1.1, 1.2]
    fc = [0.6, 0.8, 1.0, 1.2, 1.4]
    z = []
    for c_ in fc:
        fila = []
        for f_ in fp:
            q = p.copy()
            q["precio"] *= f_
            q["factor_ventas"] = p.get("factor_ventas", 1.0) * c_
            fila.append(calcular(neg, q)[1]["van"])
        z.append(fila)
    lim = max(abs(np.min(z)), abs(np.max(z)), 1)
    fig = go.Figure(go.Heatmap(
        z=z, x=[f"{f:.0%}" for f in fp], y=[f"{c:.0%}" for c in fc], zmin=-lim, zmax=lim, colorscale=DIVERGENTE,
        xgap=3, ygap=3, text=[[f"{v:,.0f}".replace(",", ".") for v in fila] for fila in z], texttemplate="%{text}",
        colorbar=dict(title="VAN (USD)", thickness=12, outlinewidth=0),
        hovertemplate="Precio %{x} del base · volumen %{y}<br>VAN USD %{z:,.0f}<extra></extra>"))
    fig.update_layout(title="VAN ante cambios de precio y volumen de ventas", height=430,
                      xaxis=dict(title="Precio relativo al escenario", type="category"), yaxis=dict(title="Volumen de ventas relativo", type="category"))
    estilo.grafico(fig)
    st.caption("En el modo de encuesta, la disposición de pago se vuelve a filtrar en cada precio, de modo que subirlo puede "
               "reducir compradores; en el escenario del informe el volumen no depende del precio. Escenarios "
               "deterministas, sin probabilidades.")

with t4:
    precios = np.arange(100, 3101, 50)
    cp = curva_precio(neg, precios)
    fig = go.Figure()
    fig.add_scatter(x=cp.Precio, y=cp.P12, name="Precio máximo no superado (P12)", mode="lines",
                    line=dict(color=AZUL, width=2.5, shape="hv"), hovertemplate="USD %{x}<br>%{y:.1f} % de negocios<extra></extra>")
    fig.add_scatter(x=cp.Precio, y=cp.P13, name="Aún no «demasiado costosa» (P13)", mode="lines",
                    line=dict(color=NARANJA, width=2.5, shape="hv"), hovertemplate="USD %{x}<br>%{y:.1f} % de negocios<extra></extra>")
    fig.add_vline(x=p["precio"], line=dict(color=TINTA, dash="dot", width=1),
                  annotation_text=f"Precio del escenario · USD {p['precio']:,}".replace(",", "."),
                  annotation_font=dict(color=TINTA_2, size=11))
    fig.update_layout(title="Negocios que aceptarían cada precio (n = 16)", height=420, margin=dict(t=80),
                      xaxis=dict(title="Precio (USD)", tickformat=",.0f"), yaxis=dict(title="% de negocios", ticksuffix=" %", range=[0, 105]))
    estilo.grafico(fig)
    st.markdown(
        "Esta curva es la restricción más fuerte del modelo: la mayoría de los negocios declaró precios máximos por "
        "debajo de USD 400, mientras que una peladora automatizada de 25 lb con variador y sensores difícilmente se "
        "fabrica por ese valor. Cerrar esta brecha exige apoyarse en el valor del ahorro de mano de obra, en el "
        "segmento de mayor volumen o en esquemas de alquiler y financiamiento."
    )

with t5:
    st.markdown(
        """
- **Escenario del informe**: ventas trimestrales supuestas (132 máquinas en 16 trimestres) repartidas en meses con redondeo por diferencias acumuladas. Es el escenario de la Sección 1.6 y del anexo comercial.
- **Demanda según la encuesta**: potencial = negocios del mercado × promedio (peso de intención × conversión × indicador de precio aceptado), distribuido con una curva lineal por tramos (salida, madurez, declive). **Ventas** = mín(demanda, capacidad).
- **Ingresos** = ventas × precio · **Garantía** = 1,5 % de los ingresos · **Promoción** = USD 350, 250, 150 y 100 por trimestre según la etapa (en el modo de encuesta: 300 en introducción y crecimiento, 150 en madurez y saturación, 100 en declive).
- **EBITDA** = ingresos − costos variables − costos fijos − garantía − promoción. Sin depreciación, como en el informe.
- **VAN** = −inversión + Σ EBITDA<sub>m</sub> / (1 + i<sub>m</sub>)<sup>m</sup>, con i<sub>m</sub> = (1 + i<sub>anual</sub>)<sup>1/12</sup> − 1. **Recuperación**: primer mes con caja acumulada ≥ 0, sin descuento. El informe interpola 20,5 meses; el simulador, que trabaja por meses enteros, da el mes 21.
- **Límites**: sin impuestos, deuda, capital de trabajo, valor residual, posventa ni reinversión. El horizonte de cuatro años es un supuesto de planificación, no una vida útil demostrada. La muestra de negocios es pequeña (n = 16): una respuesta mueve el potencial en 6,25 %.
""",
        unsafe_allow_html=True,
    )
