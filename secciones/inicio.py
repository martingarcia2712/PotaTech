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
    "PotaTech pela lotes de hasta 25 lb (11,34 kg) en una cámara fija revestida de abrasivo, sobre un disco abrasivo "
    "que gira en el fondo, y decide por sí misma cuándo detenerse: pesa la carga, regula el agua y la velocidad del "
    "disco, y termina el pelado cuando el sensor de color confirma que la papa está pelada.",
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
        '<p class="pt-lead">El ESP32 compara lo que miden los sensores con el umbral de pelado y actúa sobre el '
        "variador y la electroválvula. La realimentación del sensor RGB es la que convierte el pelado por tiempo fijo "
        "en un pelado por resultado.</p>",
        unsafe_allow_html=True,
    )
    components.html((Path(__file__).resolve().parents[1] / "assets" / "lazo.svg").read_text(encoding="utf-8"), height=330)
with der:
    st.image(str(Path(__file__).resolve().parents[1] / "assets" / "isometrico.png"),
             caption="Modelo CAD vigente: cámara fija de acero inoxidable, tapa con abertura de carga, compuerta y bandeja de descarga.", use_container_width=True)

st.write("")
cols = st.columns(5)
componentes = [
    ("Celda de carga", "Mide la masa del lote al cargarlo, bloquea el arranque si supera 11,34 kg y ajusta los parámetros iniciales.", "Sensor"),
    ("Sensor RGB", "Estima el grado de pelado por el color de la superficie y señala el instante de detención.", "Sensor"),
    ("ESP32", "Ejecuta la secuencia, compara con los umbrales, aplica los temporizadores de seguridad y registra cada lote.", "Controlador"),
    ("Variador de frecuencia", "Arranca y detiene el motor con rampas, fija la velocidad del disco y lo protege de sobrecargas.", "Actuador"),
    ("Electroválvula", "Abre el agua solo durante el pelado y el enjuague final.", "Actuador"),
]
for col, (t, d, e) in zip(cols, componentes):
    col.markdown(estilo.tarjeta(t, d, e), unsafe_allow_html=True)

st.write("")
st.subheader("Simula un lote")
st.markdown(
    '<p class="pt-lead">Ajusta la carga, el umbral de pelado, la frecuencia del variador y el temporizador de seguridad. '
    "El pelado termina cuando el índice RGB alcanza el umbral o, en todo caso, cuando vence el temporizador.</p>",
    unsafe_allow_html=True,
)
a, b, c, d = st.columns(4)
masa = a.slider("Masa del lote (kg)", 2.0, 11.34, 11.34, 0.1, help="Lectura de la celda de carga. Máximo: 25 lb.")
objetivo = b.slider("Umbral de pelado (%)", 80, 98, 92, 1, help="Índice RGB al que el ESP32 da por terminado el pelado.")
frecuencia = c.slider("Frecuencia del variador (Hz)", 30, 60, 60, 1,
                      help="A 60 Hz, frecuencia de la red ecuatoriana, el disco gira a unas 390 rpm; la velocidad es "
                           "proporcional a la frecuencia.")
t_max = d.slider("Temporizador de seguridad (min)", 3, 15, 10, 1, help="Duración máxima del pelado.")

sim = simular_lote(masa, objetivo / 100, frecuencia, t_max_s=t_max * 60)
pelado = sim[sim.fase == "Pelado"]
t_ciclo = sim.t.max()
m1, m2, m3, m4 = st.columns(4)
m1.metric("Duración del ciclo", f"{t_ciclo / 60:.1f} min".replace(".", ","), f"{len(pelado)} s de pelado", delta_color="off", delta_arrow="off")
m2.metric("Grado de pelado final", f"{sim.P.max():.0f} %",
          "detenido por el umbral" if sim.attrs["motivo"] == "umbral" else "detenido por el temporizador",
          delta_color="off" if sim.attrs["motivo"] == "umbral" else "inverse", delta_arrow="off")
m3.metric("Pérdida de pulpa estimada", f"{(1 - sim.masa.iloc[-1] / masa) * 100:.1f} %".replace(".", ","))
m4.metric("Rendimiento", f"{masa / (t_ciclo / 3600):.0f} kg/h", "por lote", delta_color="off", delta_arrow="off")

fig = make_subplots(rows=3, cols=1, shared_xaxes=True, vertical_spacing=0.06, row_heights=[0.5, 0.28, 0.22],
                    subplot_titles=("Índice de pelado leído por el sensor RGB (%)", "Frecuencia del variador (Hz)",
                                    "Electroválvula"))
fig.add_trace(go.Scatter(x=sim.t, y=sim.P, mode="lines", line=dict(color=AZUL, width=2.5), name="Índice RGB",
                         hovertemplate="t = %{x:.0f} s<br>Pelado: %{y:.1f} %<extra></extra>"), 1, 1)
fig.add_hline(y=objetivo, line=dict(color=NARANJA, dash="dash", width=1.5), row=1, col=1,
              annotation_text=f"Umbral {objetivo} %", annotation_position="bottom left",
              annotation_font=dict(color=TINTA_2, size=11))
fig.add_trace(go.Scatter(x=sim.t, y=sim.f, mode="lines", line=dict(color=VERDE_MARCA, width=2, shape="hv"),
                         name="Variador", hovertemplate="t = %{x:.0f} s<br>%{y:.0f} Hz<extra></extra>"), 2, 1)
fig.add_trace(go.Scatter(x=sim.t, y=sim.valvula, mode="lines", line=dict(color=AQUA, width=0, shape="hv"),
                         fill="tozeroy", fillcolor="rgba(0,184,148,0.35)", name="Válvula",
                         hovertemplate="t = %{x:.0f} s<br>%{customdata}<extra></extra>",
                         customdata=["Abierta" if v else "Cerrada" for v in sim.valvula]), 3, 1)
fin = sim.attrs["fin_pelado"]
for r in (1, 2, 3):
    fig.add_vrect(x0=fin, x1=t_ciclo, fillcolor="#f2f4f1", line_width=0, layer="below", row=r, col=1)
fig.add_annotation(x=fin, y=30, text="Descarga con<br>disco lento ", showarrow=False, xanchor="right", row=2, col=1,
                   font=dict(size=10, color=TINTA_2))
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
    "se reemplazarán con los ensayos de la segunda fase. Velocidad del disco estimada con la placa del motor "
    "(1110 rpm a 60 Hz) y las poleas de 54 mm y 154 mm: 1110 × 54/154 ≈ 390 rpm."
)
with st.expander("Secuencia de control del ESP32"):
    st.markdown(
        """
1. **Tara y carga.** El ESP32 tara la celda de carga y el operador deposita el lote. Si la masa supera los 11,34 kg nominales, el controlador bloquea el arranque y emite un aviso.
2. **Arranque.** Verificado el cierre de la tapa, el variador acelera el motor con una rampa y la electroválvula abre el paso del agua.
3. **Pelado.** El sensor de color muestrea la superficie de los tubérculos y el controlador calcula un índice de pelado *P(t)*, que compara con el umbral `P*`. Un temporizador de seguridad limita, en todo caso, la duración máxima.
4. **Detención.** Alcanzado el umbral, se cierra la electroválvula y el variador reduce la velocidad.
5. **Descarga.** El operador abre la compuerta con el disco en giro lento y el lote sale hacia la bandeja. Después viene el enjuague final y el ESP32 registra la masa, la duración y el umbral del lote.

El enclavamiento de la tapa y el paro de emergencia actúan con independencia del programa del microcontrolador.
"""
    )
