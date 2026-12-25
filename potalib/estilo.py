"""Identidad visual: colores, plantilla de Plotly y piezas de interfaz."""
from __future__ import annotations

import html

import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

# Paleta categórica validada para daltonismo (orden fijo, nunca rotado).
AZUL, NARANJA, AQUA = "#257de0", "#f47230", "#00b894"
VERDE_MARCA = "#1f5e3b"
TINTA, TINTA_2, TINTA_3 = "#18201c", "#5b645f", "#8a928d"
BORDE, SUPERFICIE = "#e6e9e6", "#f6f7f5"
GRIS_MEDIO = "#efefef"
SECUENCIAL = ["#eef5fe", "#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
DIVERGENTE = [[0.0, "#c43c3d"], [0.5, GRIS_MEDIO], [1.0, "#1b64be"]]

COLOR_SEGMENTO = {"Negocio de alimentos": AZUL, "Hogar": NARANJA, "No cocina / no consume papa": "#9aa19c"}

CONFIG_PLOTLY = {"displayModeBar": False, "responsive": True}

pio.templates["potatech"] = go.layout.Template(
    layout=dict(
        separators=",.",
        font=dict(family="Inter, system-ui, -apple-system, Segoe UI, sans-serif", size=13, color=TINTA),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        colorway=[AZUL, NARANJA, AQUA, "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"],
        margin=dict(l=16, r=20, t=56, b=20),
        title=dict(font=dict(size=15, color=TINTA), x=0, xanchor="left", y=0.98),
        xaxis=dict(gridcolor="#eceeec", zeroline=False, linecolor=BORDE, tickfont=dict(color=TINTA_2)),
        yaxis=dict(gridcolor="#eceeec", zeroline=False, linecolor=BORDE, tickfont=dict(color=TINTA_2)),
        hoverlabel=dict(bgcolor="white", bordercolor=BORDE, font=dict(color=TINTA, size=12)),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, font=dict(color=TINTA_2)),
        bargap=0.35,
    )
)
pio.templates.default = "potatech"

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html, body, [class*="css"], .stMarkdown, .stText, button, input, textarea {{
  font-family: 'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif;
}}
.block-container {{ padding-top: 4.2rem; padding-bottom: 4rem; max-width: 1180px; }}
h1, h2, h3 {{ letter-spacing: -0.02em; color: {TINTA}; }}
h1 {{ font-weight: 700; }}
h2 {{ font-weight: 650; font-size: 1.45rem !important; margin-top: .6rem; }}
h3 {{ font-weight: 600; font-size: 1.08rem !important; }}
p, li {{ color: {TINTA_2}; line-height: 1.6; }}
div[data-testid="stMetric"] {{
  background: white; border: 1px solid {BORDE}; border-radius: 14px; padding: 16px 18px;
  transition: transform .18s ease, box-shadow .18s ease;
}}
div[data-testid="stMetric"]:hover {{ transform: translateY(-2px); box-shadow: 0 8px 24px rgba(24,32,28,.06); }}
div[data-testid="stMetricLabel"] p {{ color: {TINTA_3}; font-size: .8rem; text-transform: uppercase; letter-spacing: .06em; }}
div[data-testid="stMetricValue"] {{ font-weight: 650; color: {TINTA}; }}
div[data-testid="stPlotlyChart"] {{ border: 1px solid {BORDE}; border-radius: 14px; background: white; overflow: hidden; }}
div[data-testid="stExpander"] details {{ border-radius: 12px; border-color: {BORDE}; }}
.pt-hero {{ padding: 8px 0 18px; animation: ptFade .6s ease both; }}
.pt-eyebrow {{ display:inline-block; font-size:.75rem; font-weight:600; letter-spacing:.12em; text-transform:uppercase;
  color:{VERDE_MARCA}; background:#e8f1ec; padding:5px 10px; border-radius:999px; }}
.pt-hero h1 {{ font-size: 2.6rem !important; line-height:1.1; margin: 14px 0 10px; color:{TINTA} !important; }}
.pt-hero h1 .pt-acc {{ color:{VERDE_MARCA} !important; }}
.pt-hero p {{ font-size:1.05rem; max-width: 760px; }}
.pt-lead {{ font-size:1.0rem; color:{TINTA_2}; max-width: 820px; margin-bottom: .4rem; }}
.pt-card {{ background:white; border:1px solid {BORDE}; border-radius:14px; padding:16px 18px; height:100%;
  transition: transform .18s ease, box-shadow .18s ease; animation: ptFade .5s ease both; }}
.pt-card:hover {{ transform: translateY(-2px); box-shadow: 0 8px 24px rgba(24,32,28,.06); }}
.pt-card h4 {{ margin:0 0 6px; font-size:.98rem; color:{TINTA}; font-weight:600; }}
.pt-card p {{ margin:0; font-size:.9rem; }}
.pt-tag {{ display:inline-block; font-size:.72rem; font-weight:600; color:{TINTA_2}; background:{SUPERFICIE};
  border:1px solid {BORDE}; padding:2px 8px; border-radius:999px; margin-bottom:8px; }}
.pt-note {{ font-size:.85rem; color:{TINTA_3}; border-left:3px solid {BORDE}; padding-left:12px; margin:8px 0 4px; }}
.pt-foot {{ margin-top:48px; padding-top:16px; border-top:1px solid {BORDE}; font-size:.8rem; color:{TINTA_3}; }}
@keyframes ptFade {{ from {{ opacity:0; transform: translateY(6px); }} to {{ opacity:1; transform:none; }} }}
</style>
"""


def es(texto: str) -> str:
    """Coma decimal (convención del informe)."""
    return texto.replace(".", ",")


def aplicar() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def encabezado(etiqueta: str, titulo: str, texto: str = "") -> None:
    st.markdown(
        f'<div class="pt-hero"><span class="pt-eyebrow">{html.escape(etiqueta)}</span>'
        f'<h1 style="color:{TINTA}">{titulo}</h1>' + (f"<p>{texto}</p>" if texto else "") + "</div>",
        unsafe_allow_html=True,
    )


def nota(texto: str) -> None:
    st.markdown(f'<div class="pt-note">{texto}</div>', unsafe_allow_html=True)


def tarjeta(titulo: str, texto: str, etiqueta: str = "") -> str:
    tag = f'<span class="pt-tag">{html.escape(etiqueta)}</span>' if etiqueta else ""
    return f'<div class="pt-card">{tag}<h4>{titulo}</h4><p>{texto}</p></div>'


def pie() -> None:
    st.markdown(
        '<div class="pt-foot">PotaTech · Proyecto integrador de Diseño de Máquinas · Escuela Politécnica Nacional · '
        "GR2 · 2026-B. Datos de encuesta reales y anonimizados; los parámetros de simulación son supuestos editables.</div>",
        unsafe_allow_html=True,
    )


def grafico(fig: go.Figure, alto: int | None = None) -> None:
    if alto:
        fig.update_layout(height=alto)
    st.plotly_chart(fig, use_container_width=True, config=CONFIG_PLOTLY)
