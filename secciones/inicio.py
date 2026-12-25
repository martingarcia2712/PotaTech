from pathlib import Path

import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components
from plotly.subplots import make_subplots

from potalib import estilo
from potalib.datos import HOGAR, NEGOCIO, cargar
from potalib.estilo import AQUA, AZUL, BORDE, NARANJA, TINTA, TINTA_2, VERDE_MARCA
from potalib.modelos import simular_lote

df = cargar()
neg, hog = df[df.perfil == NEGOCIO], df[df.perfil == HOGAR]

estilo.encabezado(
    "Diseño de Máquinas · EPN",
    "Peladora de papas <span class='pt-acc'>automatizada</span> con lazo cerrado",
    "PotaTech pela lotes de hasta 25 lb (11,34 kg) en un tambor abrasivo y decide por sí misma cuándo detenerse: "
    "pesa la carga, regula el agua y la velocidad del motor, y para el ciclo cuando el sensor de color confirma "
    "que la papa está pelada.",
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Respuestas reales", f"{len(df)}", "9–11 oct 2026", delta_color="off", delta_arrow="off")
dispuestos = neg.N_P7.isin(["Definitivamente la utilizaría", "Probablemente la utilizaría"]).sum()
c2.metric("Negocios dispuestos a usarla", f"{dispuestos} de {len(neg)}", f"{dispuestos / len(neg):.0%}", delta_color="off", delta_arrow="off")
tiempo = hog.H_P4.eq("El tiempo que toma pelar cada papa").sum()
c3.metric("Hogares: lo más laborioso es pelar", f"{tiempo / len(hog):.0%}", f"{tiempo} de {len(hog)}", delta_color="off", delta_arrow="off")
c4.metric("Carga nominal por lote", "11,34 kg", "25 lb", delta_color="off", delta_arrow="off")

st.write("")
izq, der = st.columns([1.25, 1], gap="large")
with izq:
    st.subheader("Cómo se cierra el lazo")
    st.markdown(
        '<p class="pt-lead">El ESP32 compara lo que miden los sensores con la consigna del operador y actúa sobre el '
        "variador y la electroválvula. La realimentación del sensor RGB es la que convierte el pelado por tiempo fijo "
        "en un pelado por resultado.</p>",
        unsafe_allow_html=True,
    )
    components.html((Path(__file__).resolve().parents[1] / "assets" / "lazo.svg").read_text(encoding="utf-8"), height=330)
with der:
    st.image(str(Path(__file__).resolve().parents[1] / "assets" / "isometrico.png"),
             caption="Modelo CAD vigente de la peladora (bastidor, tambor y descarga lateral).", use_container_width=True)

st.write("")
cols = st.columns(5)
componentes = [
    ("Celda de carga", "Mide la masa del lote antes de arrancar y ajusta agua, velocidad y tiempo previsto.", "Sensor"),
    ("Sensor RGB", "Lee el color de la superficie: la pulpa expuesta es más clara que la cáscara. Ordena detener.", "Sensor"),
    ("ESP32", "Ejecuta la lógica del ciclo, compara con la consigna y registra cada lote.", "Controlador"),
    ("Variador de frecuencia", "Arranque suave y velocidad del tambor según la masa del lote.", "Actuador"),
    ("Electroválvula", "Abre el agua solo durante el pelado y el enjuague final.", "Actuador"),
]
for col, (t, d, e) in zip(cols, componentes):
    col.markdown(estilo.tarjeta(t, d, e), unsafe_allow_html=True)

st.write("")
st.subheader("Simula un lote")
st.markdown(
    '<p class="pt-lead">Ajusta la carga, la consigna de pelado y la frecuencia del variador. El ciclo se detiene solo '
    "cuando el índice RGB alcanza la consigna.</p>",
    unsafe_allow_html=True,
)
a, b, c = st.columns(3)
masa = a.slider("Masa del lote (kg)", 2.0, 11.34, 11.34, 0.1, help="Lectura de la celda de carga. Máximo: 25 lb.")
objetivo = b.slider("Consigna de pelado (%)", 80, 98, 92, 1, help="Índice RGB al que el ESP32 ordena detener.")
frecuencia = c.slider("Frecuencia del variador (Hz)", 30, 60, 50, 1,
                      help="Motor de 0,55 kW a 50 Hz; la velocidad del tambor es proporcional a la frecuencia.")

sim = simular_lote(masa, objetivo / 100, frecuencia)
pelado = sim[sim.fase == "Pelado"]
t_ciclo = sim.t.max()
m1, m2, m3, m4 = st.columns(4)
m1.metric("Duración del ciclo", f"{t_ciclo / 60:.1f} min".replace(".", ","), f"{len(pelado)} s de pelado", delta_color="off", delta_arrow="off")
m2.metric("Grado de pelado final", f"{sim.P.max():.0f} %")
m3.metric("Pérdida de pulpa estimada", f"{(1 - sim.masa.iloc[-1] / masa) * 100:.1f} %".replace(".", ","))
m4.metric("Rendimiento", f"{masa / (t_ciclo / 3600):.0f} kg/h", "por lote", delta_color="off", delta_arrow="off")

fig = make_subplots(rows=3, cols=1, shared_xaxes=True, vertical_spacing=0.06, row_heights=[0.5, 0.28, 0.22],
                    subplot_titles=("Índice de pelado leído por el sensor RGB (%)", "Frecuencia del variador (Hz)",
                                    "Electroválvula"))
fig.add_trace(go.Scatter(x=sim.t, y=sim.P, mode="lines", line=dict(color=AZUL, width=2.5), name="Índice RGB",
                         hovertemplate="t = %{x:.0f} s<br>Pelado: %{y:.1f} %<extra></extra>"), 1, 1)
fig.add_hline(y=objetivo, line=dict(color=NARANJA, dash="dash", width=1.5), row=1, col=1,
              annotation_text=f"Consigna {objetivo} %", annotation_position="bottom left",
              annotation_font=dict(color=TINTA_2, size=11))
fig.add_trace(go.Scatter(x=sim.t, y=sim.f, mode="lines", line=dict(color=VERDE_MARCA, width=2, shape="hv"),
                         name="Variador", hovertemplate="t = %{x:.0f} s<br>%{y:.0f} Hz<extra></extra>"), 2, 1)
fig.add_trace(go.Scatter(x=sim.t, y=sim.valvula, mode="lines", line=dict(color=AQUA, width=0, shape="hv"),
                         fill="tozeroy", fillcolor="rgba(0,184,148,0.35)", name="Válvula",
                         hovertemplate="t = %{x:.0f} s<br>%{customdata}<extra></extra>",
                         customdata=["Abierta" if v else "Cerrada" for v in sim.valvula]), 3, 1)
fin = pelado.t.max() if len(pelado) else 0
for r in (1, 2, 3):
    fig.add_vline(x=fin, line=dict(color=BORDE, width=1), row=r, col=1)
fig.update_yaxes(range=[0, 102], row=1, col=1)
fig.update_yaxes(range=[0, 65], row=2, col=1)
fig.update_yaxes(range=[0, 1.15], tickvals=[0, 1], ticktext=["Cerrada", "Abierta"], row=3, col=1)
fig.update_xaxes(title_text="Tiempo (s)", row=3, col=1)
fig.update_layout(height=560, showlegend=False, hovermode="x unified", margin=dict(t=40))
fig.update_annotations(font=dict(size=12, color=TINTA))
estilo.grafico(fig)
estilo.nota(
    "Simulación ilustrativa: el pelado se modela como un proceso de primer orden y la pérdida de pulpa crece con el "
    "tiempo de contacto. Las constantes son supuestos para explicar la lógica de control, no mediciones de la máquina; "
    "se reemplazarán con los ensayos de la segunda fase. Velocidad del tambor estimada con la placa del motor "
    "(1110 rpm a 60 Hz) y la relación de poleas 54/154."
)
with st.expander("Secuencia de control del ESP32"):
    st.markdown(
        """
1. **Pesaje.** Con la tapa cerrada, la celda de carga mide la masa *m* del lote (≤ 11,34 kg).
2. **Arranque.** El ESP32 abre la electroválvula y ordena al variador una rampa hasta la frecuencia de trabajo.
3. **Pelado con realimentación.** El sensor RGB entrega un índice de pelado *P(t)*. Mientras `P < P*`, el ciclo sigue.
4. **Parada por resultado.** Cuando `P ≥ P*`, el variador detiene el motor y se cierra la electroválvula.
5. **Descarga y registro.** Se abre la compuerta lateral y el ESP32 guarda masa, duración y consigna del lote.
"""
    )
