import html

import streamlit as st

from potalib import estilo
from potalib.datos import HOGARES, NEGOCIOS, PERFIL, cargar, opciones

df = cargar()

estilo.encabezado(
    "Instrumento",
    "Cuestionario <span class='pt-acc'>aplicado</span>",
    "Encuesta en línea de 13 preguntas con dos ramas. La primera pregunta identifica el perfil y dirige a cada "
    "participante a las preguntas de su contexto: negocios de alimentos u hogares.",
    numero="01",
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Plataforma", "Forms", "Google Forms en línea", delta_color="off", delta_arrow="off")
c2.metric("Aplicación", "3 días", "9 al 11 de octubre de 2026", delta_color="off", delta_arrow="off")
c3.metric("Respuestas", f"{len(df)}")
c4.metric("Preguntas por rama", "12 + P1")

st.write("")
a, b, c = st.columns(3)
a.markdown(estilo.tarjeta("Rama de negocios", "Volumen diario, proceso actual, utilidad, disposición de uso, plazo, "
                          "factores y barreras de compra, tiempo dedicado y precio.", "16 respuestas"), unsafe_allow_html=True)
b.markdown(estilo.tarjeta("Rama de hogares", "Frecuencia y consumo, tarea más laboriosa, herramientas actuales, "
                          "utilidad, intención de compra, aspectos valorados y precio.", "134 respuestas"), unsafe_allow_html=True)
c.markdown(estilo.tarjeta("Fin del formulario", "Quienes declararon que no cocinan o no consumen papa terminaron "
                          "en P1; cuentan solo en la distribución de perfiles.", "10 respuestas"), unsafe_allow_html=True)

estilo.nota(
    "Alcance del instrumento: el cuestionario se aplicó cuando el concepto contemplaba pelado y corte. "
    "Para la peladora automatizada se usan las respuestas sobre pelado, tiempo, desperdicio, limpieza, espacio, "
    "seguridad y precio; las opciones referidas al corte se informan, pero no se trasladan a los requisitos."
)

st.write("")
st.subheader("Preguntas y opciones registradas")
rama = st.segmented_control("Rama", ["Negocios de alimentos", "Hogares"], default="Negocios de alimentos",
                            label_visibility="collapsed")
preguntas = NEGOCIOS if rama == "Negocios de alimentos" else HOGARES


def bloque(p) -> str:
    vals = opciones(df[p.codigo]) if p.tipo == "multiple" else df[p.codigo].dropna().str.strip()
    presentes = list(vals.unique())
    orden = [o for o in p.orden if o in presentes] + [o for o in presentes if o not in p.orden] if p.orden else sorted(presentes)
    tipo = {"multiple": "Selección múltiple", "escala": "Escala de 1 a 5"}.get(p.tipo, "Selección única")
    chips = "".join(
        f'<span style="display:inline-block;margin:3px 6px 3px 0;padding:4px 10px;border:1px solid #e6e9e6;'
        f'border-radius:999px;font-size:.82rem;color:#3d4541;background:#fbfbfa">{html.escape(o)}</span>'
        for o in orden
    )
    return (
        f'<div class="pt-card" style="margin-bottom:12px"><span class="pt-tag">{p.numero} · {tipo}</span>'
        f"<h4>{html.escape(p.texto)}</h4><div style='margin-top:8px'>{chips}</div></div>"
    )


st.markdown(bloque(PERFIL), unsafe_allow_html=True)
izq, der = st.columns(2, gap="medium")
for i, p in enumerate(preguntas):
    (izq if i % 2 == 0 else der).markdown(bloque(p), unsafe_allow_html=True)

estilo.nota("Se muestran las opciones que recibieron al menos una respuesta. Las respuestas escritas en «Otro» se "
            "reemplazaron por una etiqueta genérica durante la anonimización.")

st.write("")
st.subheader("Datos anonimizados")
st.markdown(
    '<p class="pt-lead">La exportación publicada no contiene marcas temporales, correos ni nombres. Cada registro '
    "lleva un identificador aleatorio (R001–R160) que no sigue el orden de llegada. El script "
    "<code>scripts/anonimizar.py</code> reproduce el proceso a partir del archivo original de Google Forms.</p>",
    unsafe_allow_html=True,
)
with st.expander("Vista previa de los datos"):
    st.dataframe(df, hide_index=True, use_container_width=True, height=320)
st.download_button("Descargar CSV anonimizado", df.to_csv(index=False).encode("utf-8-sig"),
                   "potatech_encuesta_anonimizada.csv", "text/csv", icon=":material/download:")
