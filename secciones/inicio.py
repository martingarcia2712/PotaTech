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

I = estilo.img

# ── Portada a pantalla completa ────────────────────────────────────────────────────────────────────────────────
st.markdown(
    '<section class="pt-portada">'
    '<div class="pt-pills"><span class="pt-pill">Diseño de Máquinas · EPN</span><span class="pt-pill">Lazo cerrado</span>'
    '<span class="pt-pill">25 lb por lote</span></div>'
    '<div class="pt-display" role="heading" aria-level="1">La peladora que sabe<br><em>cuándo detenerse.</em></div>'
    '<p class="pt-sub">PotaTech pesa cada lote, abre el agua solo mientras pela, mantiene el disco abrasivo a velocidad constante y termina el pelado '
    'cuando el sensor de color confirma que la papa está lista. Sin vigilar el reloj.</p>'
    '<div class="pt-botones"><a class="pt-btn pt-btn-1" href="#simula-un-lote" target="_self">Simular un lote →</a>'
    '<a class="pt-btn pt-btn-2" href="#como-funciona" target="_self">Ver cómo funciona</a></div>'
    '<div class="pt-escena">'
    f'<img class="pt-maquina" src="{I("maquina.webp")}" alt="Render conceptual de la peladora PotaTech de acero inoxidable">'
    '<div class="pt-flota f1"><b><span class="pt-dot"></span>Celda de carga</b>pesa el lote y bloquea sobre 11,34 kg</div>'
    '<div class="pt-flota f2"><b><span class="pt-dot"></span>Electroválvula</b>agua solo mientras pela</div>'
    '<div class="pt-flota f3"><b><span class="pt-dot"></span>Sensor RGB</b>mide el grado de pelado</div>'
    '<div class="pt-flota f4"><b><span class="pt-dot"></span>≈ 303 rpm</b>disco a 50 Hz con variador</div>'
    '</div><span class="pt-credito">Render conceptual del modelo V17</span></section>',
    unsafe_allow_html=True,
)

# ── Cifras de la encuesta ──────────────────────────────────────────────────────────────────────────────────────
st.write("")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Respuestas reales", f"{len(df)}", "9–11 oct 2026", delta_color="off", delta_arrow="off")
dispuestos = neg.N_P7.isin(["Definitivamente la utilizaría", "Probablemente la utilizaría"]).sum()
c2.metric("Negocios dispuestos a usarla", f"{dispuestos} de {len(neg)}", f"{dispuestos / len(neg):.0%}", delta_color="off", delta_arrow="off")
tiempo = hog.H_P4.eq("El tiempo que toma pelar cada papa").sum()
c3.metric("Hogares: lo más laborioso es pelar", f"{tiempo / len(hog):.0%}", f"{tiempo} de {len(hog)}", delta_color="off", delta_arrow="off")
c4.metric("Carga nominal por lote", "11,34 kg", "25 lb", delta_color="off", delta_arrow="off")

# ── Escena con fotos flotantes ─────────────────────────────────────────────────────────────────────────────────
st.markdown(
    '<section class="pt-galeria">'
    f'<figure class="pt-foto g1"><img src="{I("real_base.webp")}" alt="Peladora base fotografiada">'
    '<figcaption>Punto de partida<span>Peladora base · foto real</span></figcaption></figure>'
    f'<figure class="pt-foto g2"><img src="{I("real_disco.webp")}" alt="Disco abrasivo en el fondo de la cámara">'
    '<figcaption>Disco abrasivo<span>Máquina base · foto real</span></figcaption></figure>'
    '<div class="pt-texto pt-rev"><div class="pt-kicker">De la peladora manual al lazo cerrado</div>'
    '<div class="pt-h2" role="heading" aria-level="2">Del lote sin pelar a la bandeja, <em>sin vigilar el reloj.</em></div>'
    '<p class="pt-lead">Se partió de una peladora de disco abrasivo existente y se la rediseñó en torno a cinco componentes '
    'que miden, deciden y actúan. Así, el pelado termina cuando la papa está lista y no cuando vence un tiempo fijo.</p></div>'
    f'<figure class="pt-foto g3"><img src="{I("cad.webp")}" alt="Modelo CAD isométrico de PotaTech" style="object-fit:contain;background:#f6f4ef">'
    '<figcaption>Modelo CAD V17<span>Cámara fija de acero inoxidable</span></figcaption></figure>'
    f'<figure class="pt-foto g4"><img src="{I("corte.webp")}" alt="Corte A-A del ensamble" style="object-fit:cover;object-position:top;background:white">'
    '<figcaption>Corte A-A<span>Disco, transmisión y motor</span></figcaption></figure>'
    '</section>',
    unsafe_allow_html=True,
)

# ── Paneles que se apilan: la secuencia del lote ───────────────────────────────────────────────────────────────
st.markdown('<div id="como-funciona"></div>', unsafe_allow_html=True)
estilo.titulo_seccion("Cómo funciona", "Un lote, <em>cinco decisiones.</em>",
                      "La secuencia que ejecuta el ESP32 en cada ciclo, de la tara a la descarga.", centrado=True)
st.markdown(
    '<div class="pt-pila">'
    '<article class="pt-panel pt-c1"><div><div class="pt-num">01 · PESA</div>'
    '<div class="pt-ph">Sabe cuánto le cargaron.</div>'
    '<p>La celda de carga tara la cámara y mide el lote. Si la masa supera los 11,34 kg nominales, el controlador '
    'bloquea el arranque y avisa al operador.</p><span class="pt-tag2">Celda de carga</span></div>'
    '<div class="pt-cifra">11,34 kg<small>máximo por lote · 25 lb</small></div></article>'
    '<article class="pt-panel pt-c2"><div><div class="pt-num">02 · ARRANCA</div>'
    '<div class="pt-ph">Acelera suave y abre el agua.</div>'
    '<p>Con la tapa cerrada, el variador lleva el motor a velocidad con una rampa y la electroválvula abre el paso del '
    'agua solo durante el pelado.</p><span class="pt-tag2">Variador de frecuencia · Electroválvula</span></div>'
    f'<figure><img src="{I("render_tapa.webp")}" alt="Tapa con abertura de carga y seguro"><figcaption>Tapa con abertura de carga · render conceptual</figcaption></figure></article>'
    '<article class="pt-panel pt-c3"><div><div class="pt-num">03 · PELA Y OBSERVA</div>'
    '<div class="pt-ph">El color le dice cómo va.</div>'
    '<p>El disco abrasivo gira a unas 303 rpm mientras el sensor RGB muestrea la superficie de los tubérculos y el '
    'controlador calcula el índice de pelado <i>P(t)</i>.</p><span class="pt-tag2">Sensor RGB</span></div>'
    '<div class="pt-rgb"><div class="pt-papa"></div><div class="pt-barra"><span class="pt-llena"></span><i style="left:92%"></i></div>'
    '<div class="pt-escala"><span>0 %</span><span>índice de pelado <b>P(t)</b></span><span>100 %</span></div>'
    '<small>De la cáscara a la pulpa: el color guía la detención.</small></div></article>'
    '<article class="pt-panel pt-c4"><div><div class="pt-num">04 · DECIDE</div>'
    '<div class="pt-ph">Se detiene en el punto justo.</div>'
    '<p>Cuando el índice alcanza el umbral <i>P*</i>, el ESP32 cierra el agua y reduce la velocidad. Un temporizador '
    'de seguridad pone el límite en cualquier caso, y el enclavamiento de la tapa actúa con independencia del programa.</p>'
    '<span class="pt-tag2">ESP32</span></div>'
    '<div class="pt-cifra">P ≥ <em>P*</em><small>umbral de pelado, ajustable por lote</small></div></article>'
    '<article class="pt-panel pt-c5"><div><div class="pt-num">05 · DESCARGA</div>'
    '<div class="pt-ph">Sale a la bandeja y queda registrado.</div>'
    '<p>El operador abre la compuerta con el disco en giro lento y el lote sale hacia la bandeja. Después del enjuague, '
    'el ESP32 registra la masa, la duración y el umbral del lote.</p><span class="pt-tag2">Registro por lote</span></div>'
    f'<figure><img src="{I("render_bandeja.webp")}" alt="Compuerta y bandeja de descarga"><figcaption>Compuerta y bandeja de descarga · render conceptual</figcaption></figure></article>'
    '</div>',
    unsafe_allow_html=True,
)

# ── Lazo de control ────────────────────────────────────────────────────────────────────────────────────────────
izq, der = st.columns([1.25, 1], gap="large")
with izq:
    estilo.titulo_seccion("El lazo de control", "Mide, compara <em>y corrige.</em>",
                          "El ESP32 compara lo que miden los sensores con el umbral de pelado y actúa sobre el variador "
                          "y la electroválvula. La realimentación del sensor RGB convierte el pelado por tiempo fijo en un "
                          "pelado por resultado.")
    components.html((Path(__file__).resolve().parents[1] / "assets" / "lazo.svg").read_text(encoding="utf-8"), height=330)
with der:
    st.image(str(Path(__file__).resolve().parents[1] / "assets" / "isometrico.png"),
             caption="Modelo CAD vigente: cámara fija de acero inoxidable, tapa con abertura de carga, compuerta y bandeja de descarga.", use_container_width=True)

st.write("")
cols = st.columns(5)
componentes = [
    ("Celda de carga", "Mide la masa del lote al cargarlo, bloquea el arranque si supera 11,34 kg y estima el tiempo de pelado según la masa.", "Sensor"),
    ("Sensor RGB", "Estima el grado de pelado por el color de la superficie y señala el instante de detención.", "Sensor"),
    ("ESP32", "Ejecuta la secuencia, compara con los umbrales, aplica los temporizadores de seguridad y registra cada lote.", "Controlador"),
    ("Variador de frecuencia", "Arranca y detiene el motor con rampas, fija la velocidad del disco y lo protege de sobrecargas.", "Actuador"),
    ("Electroválvula", "Abre el agua solo durante el pelado y el enjuague final.", "Actuador"),
]
for col, (t, d, e) in zip(cols, componentes):
    col.markdown(estilo.tarjeta(t, d, e), unsafe_allow_html=True)

st.write("")
st.write("")
estilo.titulo_seccion("Pruébalo", "Simula un lote", "Ajusta la carga, el umbral de pelado, la frecuencia del variador y el "
                      "temporizador de seguridad. El pelado termina cuando el índice RGB alcanza el umbral o, en todo "
                      "caso, cuando vence el temporizador.", ancla="simula-un-lote")
with st.container(key="simulador"):
    a, b, c, d = st.columns(4)
    masas = [round(2 + 0.1 * i, 1) for i in range(94)] + [11.34]
    masa = a.select_slider("Masa del lote (kg)", masas, 11.34, format_func=lambda v: estilo.num(v, 2 if v == 11.34 else 1),
                           help="Lectura de la celda de carga. Máximo: 25 lb.")
    objetivo = b.slider("Umbral de pelado (%)", 80, 98, 92, 1, help="Índice RGB al que el ESP32 da por terminado el pelado.")
    frecuencia = c.slider("Frecuencia del variador (Hz)", 30, 50, 50, 1,
                          help="50 Hz es el valor nominal y máximo: el disco gira a unas 303 rpm. La velocidad es "
                               "proporcional a la frecuencia y no depende de la masa del lote.")
    t_max = d.slider("Temporizador de seguridad (min)", 3, 15, 10, 1, help="Duración máxima del pelado.")

    sim = simular_lote(masa, objetivo / 100, frecuencia, t_max_s=t_max * 60)
    pelado = sim[sim.fase == "Pelado"]
    t_ciclo = sim.t.max()
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Duración del ciclo", f"{t_ciclo / 60:.1f} min".replace(".", ","), f"{len(pelado)} s de pelado", delta_color="off", delta_arrow="off")
    m2.metric("Grado de pelado final", f"{sim.P.max():.0f} %",
              "detenido por el umbral" if sim.attrs["motivo"] == "umbral" else "detenido por el temporizador",
              delta_color="off" if sim.attrs["motivo"] == "umbral" else "inverse", delta_arrow="off")
    m3.metric("Pérdida de pulpa estimada", f"{(1 - sim.masa.iloc[-1] / masa) * 100:.1f} %".replace(".", ","),
              "de la masa cargada", delta_color="off", delta_arrow="off")
    m4.metric("Rendimiento", f"{masa / (t_ciclo / 3600):.0f} kg/h", "carga ÷ duración", delta_color="off", delta_arrow="off")

    fig = make_subplots(rows=3, cols=1, shared_xaxes=True, vertical_spacing=0.06, row_heights=[0.5, 0.28, 0.22],
                        subplot_titles=("Índice de pelado leído por el sensor RGB (%)", "Frecuencia del variador (Hz)",
                                        "Electroválvula"))
    fig.add_trace(go.Scatter(x=sim.t, y=sim.P, mode="lines", line=dict(color=AZUL, width=2.5), name="Índice RGB",
                             hovertemplate="t = %{x:.0f} s<br>Pelado: %{y:.1f} %<extra></extra>"), 1, 1)
    fig.add_hline(y=objetivo, line=dict(color=NARANJA, dash="dash", width=1.5), row=1, col=1,
                  annotation_text=f"Umbral {objetivo} %", annotation_position="bottom left",
                  annotation_font=dict(color=TINTA_2, size=11))
    fig.add_trace(go.Scatter(x=sim.t, y=sim.f, mode="lines", line=dict(color=TINTA, width=2, shape="hv"),
                             name="Variador", hovertemplate="t = %{x:.0f} s<br>%{y:.0f} Hz<extra></extra>"), 2, 1)
    fig.add_trace(go.Scatter(x=sim.t, y=sim.valvula, mode="lines", line=dict(color=AZUL, width=0, shape="hv"),
                             fill="tozeroy", fillcolor="rgba(31,112,72,0.22)", name="Válvula",
                             hovertemplate="t = %{x:.0f} s<br>%{customdata}<extra></extra>",
                             customdata=["Abierta" if v else "Cerrada" for v in sim.valvula]), 3, 1)
    fin = sim.attrs["fin_pelado"]
    for r in (1, 2, 3):
        fig.add_vrect(x0=fin, x1=t_ciclo, fillcolor="#f2f4f1", line_width=0, layer="below", row=r, col=1)
    fig.add_annotation(x=fin, y=30, text="Descarga con<br>disco lento ", showarrow=False, xanchor="right", row=2, col=1,
                       font=dict(size=10, color=TINTA_2))
    fig.update_yaxes(range=[0, 102], row=1, col=1)
    fig.update_yaxes(range=[0, 55], tickvals=[0, 25, 50], row=2, col=1)
    fig.update_yaxes(range=[0, 1.15], tickvals=[0, 1], ticktext=["Cerrada", "Abierta"], row=3, col=1)
    fig.update_xaxes(title_text="Tiempo (s)", row=3, col=1)
    fig.update_layout(height=560, showlegend=False, hovermode="x unified", margin=dict(t=40))
    fig.update_annotations(font=dict(size=12, color=TINTA))
    estilo.grafico(fig)
    estilo.nota(
        "Simulación ilustrativa: el pelado se modela como un proceso de primer orden y la pérdida de pulpa crece con el "
        "tiempo de contacto. Las constantes son supuestos para explicar la lógica de control, no mediciones de la máquina; "
        "se reemplazarán con los ensayos de la segunda fase. Velocidad del disco estimada con el motor a 50 Hz "
        "(910 rpm) y los diámetros de referencia de las poleas, 50 mm y 150 mm: 910 × 50/150 ≈ 303 rpm."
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
