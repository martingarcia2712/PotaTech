"""Identidad visual: colores, plantilla de Plotly y piezas de interfaz."""
from __future__ import annotations

import base64
import html
from functools import lru_cache
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

# Paleta categórica de la marca, validada para daltonismo (orden fijo, nunca rotado): verde y ámbar separan
# bien por luminosidad (ΔE CVD 22,9). Se conservan los nombres históricos de las constantes.
AZUL, NARANJA, AQUA = "#1f7048", "#e8a33d", "#2b3a33"
VERDE_MARCA, VERDE_OSCURO = "#1f5e3b", "#123826"
CREMA, CREMA_CLARO, AMBAR, SALVIA = "#f3e3d3", "#faf5ee", "#f2b24c", "#dde8df"
TINTA, TINTA_2, TINTA_3 = "#18201c", "#5b645f", "#8a928d"
BORDE, SUPERFICIE = "#e8e4dc", "#f6f4ef"
GRIS_MEDIO = "#efefef"
SECUENCIAL = ["#eef6f1", "#d2e8da", "#a9d3b8", "#7dbb95", "#52a073", "#2f8457", "#1f6a45", "#134a30"]
DIVERGENTE = [[0.0, "#b5452b"], [0.5, GRIS_MEDIO], [1.0, "#1f7048"]]

COLOR_SEGMENTO = {"Negocio de alimentos": AZUL, "Hogar": NARANJA, "No cocina / no consume papa": "#9aa19c"}

CONFIG_PLOTLY = {"displayModeBar": False, "responsive": True}

pio.templates["potatech"] = go.layout.Template(
    layout=dict(
        separators=",.",
        font=dict(family="Inter, system-ui, -apple-system, Segoe UI, sans-serif", size=13, color=TINTA),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        colorway=[AZUL, NARANJA, "#8a928d", AQUA],
        margin=dict(l=20, r=22, t=56, b=20),
        title=dict(font=dict(size=15, color=TINTA, family="Manrope, Inter, sans-serif"), x=0, xanchor="left", y=0.98,
                   pad=dict(l=14)),
        xaxis=dict(automargin=True, ticklabelstandoff=4, gridcolor="#eeebe5", zeroline=False, linecolor=BORDE, tickfont=dict(color=TINTA_2)),
        yaxis=dict(automargin=True, ticklabelstandoff=6, gridcolor="#eeebe5", zeroline=False, linecolor=BORDE, tickfont=dict(color=TINTA_2)),
        hoverlabel=dict(bgcolor="white", bordercolor=BORDE, font=dict(color=TINTA, size=12)),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, font=dict(color=TINTA_2)),
        bargap=0.35,
    )
)
pio.templates.default = "potatech"

IMAGENES = Path(__file__).resolve().parents[1] / "static"


@lru_cache(maxsize=None)
def img(nombre: str) -> str:
    """Imagen incrustada como data URI: no depende de la configuración del servidor ni de un reinicio."""
    datos = (IMAGENES / nombre).read_bytes()
    return "data:image/webp;base64," + base64.b64encode(datos).decode()

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Manrope:wght@600;700;800&display=swap');
:root {{ --pt-ease: cubic-bezier(.2,.7,.2,1); }}
html, body, [class*="css"], .stMarkdown, .stText, button, input, textarea {{
  font-family: 'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif;
}}
.block-container {{ padding-top: 4.6rem; padding-bottom: 3rem; max-width: 1200px; }}
h1, h2, h3, .pt-display, .pt-banda-h, .pt-h2 {{ font-family: 'Manrope', 'Inter', sans-serif; letter-spacing: -0.03em; color: {TINTA}; }}
h2 {{ font-weight: 800; font-size: 1.6rem !important; margin-top: .6rem; }}
h3 {{ font-weight: 700; font-size: 1.15rem !important; }}
p, li {{ color: {TINTA_2}; line-height: 1.6; }}

/* Tarjetas de Streamlit */
div[data-testid="stMetric"] {{
  background: white; border: 1px solid {BORDE}; border-radius: 20px; padding: 18px 20px;
  transition: transform .25s var(--pt-ease), box-shadow .25s var(--pt-ease);
}}
div[data-testid="stMetric"]:hover {{ transform: translateY(-3px); box-shadow: 0 14px 34px rgba(24,32,28,.08); }}
div[data-testid="stMetricLabel"] p {{ color: {TINTA_3}; font-size: .76rem; text-transform: uppercase; letter-spacing: .08em; }}
div[data-testid="stMetricValue"], div[data-testid="stMetricValue"] * {{ font-family: 'Manrope', sans-serif; font-weight: 800; color: {TINTA} !important; letter-spacing: -.02em; }}
div[data-testid="stPlotlyChart"] {{ border: 1px solid {BORDE}; border-radius: 20px; background: white; overflow: hidden; }}
div[data-testid="stExpander"] details {{ border-radius: 16px; border-color: {BORDE}; background: white; }}
div[data-testid="stDataFrame"] {{ border-radius: 14px; overflow: hidden; }}
.stTabs [data-baseweb="tab-list"] {{ gap: 4px; }}
.stTabs [data-baseweb="tab"] {{ border-radius: 999px; padding: 6px 14px; }}
.stTabs [aria-selected="true"] {{ background: {SALVIA}; }}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] {{ display: none; }}

/* Botones de enlace */
.pt-botones {{ display:flex; gap:12px; flex-wrap:wrap; justify-content:center; margin-top: 22px; }}
.pt-btn {{ display:inline-flex; align-items:center; gap:8px; padding: 13px 24px; border-radius: 999px; font-weight: 600;
  font-size: .98rem; text-decoration: none !important; transition: transform .2s var(--pt-ease), box-shadow .2s var(--pt-ease), background .2s; }}
.pt-btn:hover {{ transform: translateY(-2px); }}
.pt-btn-1 {{ background: {VERDE_MARCA}; color: white !important; box-shadow: 0 10px 24px rgba(31,94,59,.28); }}
.pt-btn-1:hover {{ background: {VERDE_OSCURO}; box-shadow: 0 14px 30px rgba(31,94,59,.34); }}
.pt-btn-2 {{ background: rgba(255,255,255,.75); color: {TINTA} !important; border: 1px solid rgba(24,32,28,.10); backdrop-filter: blur(6px); }}
.pt-btn-2:hover {{ background: white; }}

/* Portada a pantalla completa */
[data-testid="stMain"] {{ overflow-x: hidden; }}
.pt-portada {{ position: relative; overflow: hidden; border-radius: 0 0 40px 40px;
  width: 100vw; margin-left: calc(50% - 50vw); margin-top: -3.2rem;
  min-height: calc(100vh - 60px); display:flex; flex-direction:column; align-items:center; justify-content:flex-start;
  padding: clamp(28px, 5vh, 56px) clamp(18px, 4vw, 48px) 0;
  background: radial-gradient(90% 80% at 50% 78%, #f6e6d6 0%, #f3e2d2 45%, #ead5c1 100%); }}
.pt-pills {{ display:flex; gap:8px; flex-wrap:wrap; justify-content:center; animation: ptSube .8s var(--pt-ease) both; }}
.pt-pill {{ font-size:.72rem; font-weight:600; letter-spacing:.14em; text-transform:uppercase; color:{VERDE_OSCURO};
  background: rgba(255,255,255,.6); border:1px solid rgba(31,94,59,.14); padding:6px 12px; border-radius:999px; }}
.pt-display {{ font-weight: 800; font-size: clamp(2.3rem, 5.6vw, 4.7rem); line-height: 1.02; text-align:center;
  margin: 18px 0 0; max-width: 980px; animation: ptSube .9s .08s var(--pt-ease) both; }}
.pt-display em {{ font-style: normal; color: {VERDE_MARCA}; }}
.pt-portada p.pt-sub {{ text-align:center; font-size: clamp(1rem, 1.4vw, 1.14rem); max-width: 660px; margin: 16px auto 0;
  color: {TINTA_2}; animation: ptSube .9s .16s var(--pt-ease) both; }}
.pt-portada .pt-botones {{ animation: ptSube .9s .24s var(--pt-ease) both; }}
.pt-escena {{ position: relative; margin-top: auto; padding-top: 18px; width: 100%; display:flex; justify-content:center; }}
.pt-escena img.pt-maquina {{ height: clamp(250px, 46vh, 500px); width:auto; display:block; position:relative; z-index:1;
  animation: ptEntra 1.1s .2s var(--pt-ease) both;
  mix-blend-mode: multiply; }}
.pt-flota {{ position:absolute; z-index:2; display:flex; flex-direction:column; gap:2px; padding: 12px 16px;
  background: rgba(255,255,255,.88); backdrop-filter: blur(8px); border-radius: 18px; border:1px solid rgba(24,32,28,.06);
  box-shadow: 0 16px 40px rgba(24,32,28,.12); font-size:.86rem; color:{TINTA_2}; max-width: 220px;
  animation: ptPop .8s var(--pt-ease) both, ptFlota 6s ease-in-out infinite; }}
.pt-flota b {{ color:{TINTA}; font-family:'Manrope',sans-serif; font-size: .98rem; }}
.pt-flota .pt-dot {{ width:8px; height:8px; border-radius:50%; background:{AMBAR}; display:inline-block; margin-right:6px; }}
.pt-flota.f1 {{ left: 6%; top: 18%; animation-delay: .55s, .55s; }}
.pt-flota.f2 {{ left: 12%; bottom: 14%; animation-delay: .7s, 1.6s; }}
.pt-flota.f3 {{ right: 7%; top: 26%; animation-delay: .85s, .9s; }}
.pt-flota.f4 {{ right: 12%; bottom: 10%; animation-delay: 1s, 2.2s; }}
.pt-credito {{ position:absolute; right: 18px; bottom: 14px; z-index:3; font-size:.7rem; color: {TINTA_3};
  background: rgba(255,255,255,.6); padding: 3px 9px; border-radius: 999px; }}

/* Títulos de bloque */
.pt-kicker {{ font-size:.74rem; font-weight:700; letter-spacing:.16em; text-transform:uppercase; color:{VERDE_MARCA}; }}
.pt-h2 {{ font-weight: 800; font-size: clamp(1.8rem, 3.6vw, 3rem); line-height: 1.06; margin: 8px 0 10px; }}
.pt-h2 em {{ font-style: normal; color: {VERDE_MARCA}; }}
.pt-centro {{ text-align:center; }}
.pt-lead {{ font-size:1.02rem; color:{TINTA_2}; max-width: 820px; margin-bottom: .4rem; }}
.pt-centro .pt-lead {{ margin-left:auto; margin-right:auto; }}

/* Escena con fotos flotantes */
.pt-galeria {{ position: relative; min-height: 690px; margin: 40px 0 10px; display:flex; align-items:center; justify-content:center; }}
.pt-galeria .pt-texto {{ max-width: 470px; text-align:center; position: relative; z-index: 2; }}
.pt-foto {{ position:absolute; margin:0; width: clamp(140px, 15vw, 190px); background:white; padding:8px 8px 10px;
  border-radius: 20px; box-shadow: 0 20px 50px rgba(24,32,28,.14); transition: transform .4s var(--pt-ease); }}
.pt-foto:hover {{ transform: translateY(-6px) rotate(0deg) !important; z-index:3; }}
.pt-foto img {{ width:100%; aspect-ratio: 4/5; object-fit: cover; border-radius: 14px; display:block; }}
.pt-foto figcaption {{ font-size:.72rem; font-weight:600; letter-spacing:.06em; text-transform: uppercase; color:{TINTA_2};
  margin-top: 8px; text-align:center; }}
.pt-foto figcaption span {{ display:block; font-weight:500; letter-spacing:0; text-transform:none; color:{TINTA_3}; }}
.pt-foto.g1 {{ left: 0; top: 0; transform: rotate(-4deg); }}
.pt-foto.g2 {{ left: 4%; bottom: 0; transform: rotate(3deg); }}
.pt-foto.g3 {{ right: 0; top: 2%; transform: rotate(4deg); }}
.pt-foto.g4 {{ right: 4%; bottom: 0; transform: rotate(-3deg); }}

/* Paneles que se apilan al desplazarse */
.pt-pila {{ position: relative; margin: 20px 0 40px; }}
.pt-panel {{ position: sticky; top: calc(86px + var(--i) * 18px); min-height: 400px; margin-bottom: 26px;
  border-radius: 32px; padding: clamp(26px, 4vw, 52px); display:grid; grid-template-columns: 1.15fr .85fr; gap: clamp(20px, 4vw, 48px);
  align-items: center; box-shadow: 0 -10px 40px rgba(24,32,28,.06); overflow: hidden; }}
.pt-panel .pt-num {{ font-family:'Manrope',sans-serif; font-weight:800; font-size:.9rem; letter-spacing:.14em; opacity:.7; }}
.pt-panel .pt-ph {{ font-family:'Manrope',sans-serif; font-weight:800; font-size: clamp(1.8rem, 3.4vw, 2.9rem);
  line-height:1.05; margin: 10px 0 14px; letter-spacing:-.03em; }}
.pt-panel p {{ font-size: 1.06rem; color: inherit; opacity: .86; max-width: 520px; margin:0; }}
.pt-panel .pt-tag2 {{ display:inline-block; margin-top: 18px; font-size:.78rem; font-weight:600; padding: 5px 12px; border-radius:999px;
  background: rgba(255,255,255,.16); border: 1px solid rgba(255,255,255,.3); }}
.pt-panel figure {{ margin:0; }}
.pt-panel figure img {{ width:100%; height: 300px; object-fit: cover; border-radius: 22px; display:block; }}
.pt-panel figcaption {{ font-size:.74rem; margin-top:8px; opacity:.75; }}
.pt-panel .pt-cifra {{ font-family:'Manrope',sans-serif; font-weight:800; font-size: clamp(3.2rem, 7vw, 6rem); line-height:1;
  letter-spacing:-.04em; text-align:center; }}
.pt-panel .pt-cifra small {{ display:block; font-family:'Inter',sans-serif; font-weight:500; font-size: .95rem; letter-spacing:0; margin-top: 12px; opacity:.8; }}
.pt-rgb {{ text-align:center; }}
.pt-papa {{ width: 150px; height: 120px; margin: 0 auto 22px; border-radius: 50% 46% 52% 48% / 58% 52% 48% 42%;
  background: linear-gradient(110deg, #8a5a32 0%, #a87442 38%, #e9c46a 62%, #f6dc8a 100%); transform: rotate(-12deg);
  box-shadow: inset -10px -12px 24px rgba(0,0,0,.18), 0 18px 30px rgba(24,32,28,.18); }}
.pt-barra {{ position:relative; height: 16px; border-radius: 999px; background: rgba(24,32,28,.12); overflow: visible; }}
.pt-llena {{ position:absolute; inset:0 auto 0 0; width: 92%; border-radius: 999px;
  background: linear-gradient(90deg, #8a5a32, #c99a55 55%, #f6dc8a); }}
.pt-barra i {{ position:absolute; top:-8px; width: 3px; height: 32px; background: {TINTA}; border-radius: 2px; }}
.pt-escala {{ display:flex; justify-content:space-between; font-size:.78rem; margin-top: 10px; opacity:.8; }}
.pt-rgb small {{ display:block; margin-top: 14px; font-size:.88rem; opacity:.8; }}
@supports (animation-timeline: view()) {{
  .pt-llena {{ animation: ptLlena linear both; animation-timeline: view(); animation-range: entry 20% cover 55%; }}
}}
@keyframes ptLlena {{ from {{ width: 4%; }} to {{ width: 92%; }} }}
.pt-c1 {{ --i:0; background: {CREMA}; color: {TINTA}; }}
.pt-c2 {{ --i:1; background: {VERDE_MARCA}; color: #f4efe6; }}
.pt-c3 {{ --i:2; background: {AMBAR}; color: {TINTA}; }}
.pt-c4 {{ --i:3; background: {TINTA}; color: #f4efe6; }}
.pt-c5 {{ --i:4; background: {SALVIA}; color: {TINTA}; }}
.pt-c1 .pt-tag2, .pt-c3 .pt-tag2, .pt-c5 .pt-tag2 {{ background: rgba(255,255,255,.55); border-color: rgba(24,32,28,.08); }}
.pt-c4 .pt-cifra em {{ font-style:normal; color: {AMBAR}; }}

/* Bandas de encabezado de cada sección */
.pt-banda {{ position: relative; overflow:hidden; border-radius: 30px; padding: clamp(28px, 4.5vw, 54px);
  background: radial-gradient(110% 140% at 100% 0%, #2b7450 0%, {VERDE_MARCA} 38%, {VERDE_OSCURO} 100%); color: #f4efe6;
  margin: -6px 0 26px; animation: ptSube .8s var(--pt-ease) both; }}
.pt-banda-num {{ position:absolute; right: clamp(14px, 3vw, 40px); bottom: -0.18em; font-family:'Manrope',sans-serif; font-weight:800;
  font-size: clamp(7rem, 16vw, 13rem); line-height:1; color: rgba(255,255,255,.07); letter-spacing:-.06em; pointer-events:none; }}
.pt-banda .pt-ojo {{ font-size:.72rem; font-weight:700; letter-spacing:.16em; text-transform:uppercase; color:{AMBAR}; }}
.pt-banda-h {{ font-weight: 800; font-size: clamp(2rem, 4.4vw, 3.5rem); line-height: 1.04; margin: 12px 0 12px; color:#fbf7f0 !important; max-width: 860px; }}
.pt-banda-h .pt-acc {{ color: {AMBAR}; }}
.pt-banda p {{ color: rgba(244,239,230,.84); font-size: 1.04rem; max-width: 760px; margin: 0; position:relative; }}

/* Piezas sueltas */
.pt-card {{ background:white; border:1px solid {BORDE}; border-radius:20px; padding:18px 20px; height:100%;
  transition: transform .25s var(--pt-ease), box-shadow .25s var(--pt-ease); }}
.pt-card:hover {{ transform: translateY(-3px); box-shadow: 0 14px 34px rgba(24,32,28,.08); }}
.pt-card h4 {{ margin:0 0 6px; font-size:1rem; color:{TINTA}; font-weight:700; font-family:'Manrope',sans-serif; }}
.pt-card p {{ margin:0; font-size:.9rem; }}
.pt-tag {{ display:inline-block; font-size:.7rem; font-weight:700; letter-spacing:.06em; text-transform:uppercase; color:{VERDE_MARCA};
  background:{SALVIA}; padding:3px 9px; border-radius:999px; margin-bottom:10px; }}
.pt-note {{ font-size:.86rem; color:{TINTA_3}; border-left:3px solid {AMBAR}; padding-left:12px; margin:10px 0 4px; }}
.pt-foot {{ margin-top:56px; padding:22px 24px; border-radius: 22px; background: {SUPERFICIE}; font-size:.8rem; color:{TINTA_3}; }}
.pt-foot b {{ color:{TINTA}; font-family:'Manrope',sans-serif; }}

/* Contenedor destacado del simulador del lote */
.st-key-simulador {{ background: {CREMA_CLARO}; border: 1px solid {BORDE}; border-radius: 32px; padding: clamp(18px, 3.5vw, 40px); }}

@keyframes ptSube {{ from {{ opacity:0; transform: translateY(22px); }} to {{ opacity:1; transform:none; }} }}
@keyframes ptEntra {{ from {{ opacity:0; transform: translateY(40px) scale(.96); }} to {{ opacity:1; transform:none; }} }}
@keyframes ptPop {{ from {{ opacity:0; transform: translateY(16px) scale(.9); }} to {{ opacity:1; transform:none; }} }}
@keyframes ptFlota {{ 0%,100% {{ translate: 0 0; }} 50% {{ translate: 0 -8px; }} }}
@keyframes ptRevela {{ from {{ opacity:0; transform: translateY(46px) scale(.97); }} to {{ opacity:1; transform:none; }} }}

/* Animaciones ligadas al desplazamiento (navegadores compatibles; en el resto todo se ve sin animación) */
@supports (animation-timeline: view()) {{
  .pt-rev, .pt-foto, div[data-testid="stPlotlyChart"], div[data-testid="stMetric"], .pt-card {{
    animation: ptRevela linear both; animation-timeline: view(); animation-range: entry 0% cover 28%; }}
  .pt-foto.g1, .pt-foto.g4 {{ animation-range: entry 10% cover 38%; }}
  .pt-panel > * {{ animation: ptRevela linear both; animation-timeline: view(); animation-range: entry 5% cover 30%; }}
}}
@media (prefers-reduced-motion: reduce) {{
  *, *::before, *::after {{ animation: none !important; transition: none !important; }}
}}

/* Celular */
@media (max-width: 760px) {{
  .block-container {{ padding-left: 1rem; padding-right: 1rem; }}
  .pt-portada {{ border-radius: 0 0 28px 28px; min-height: auto; padding: 30px 16px 18px; }}
  .pt-escena {{ flex-wrap: wrap; gap: 8px; justify-content: center; }}
  .pt-escena img.pt-maquina {{ height: 290px; width: 100%; flex: 0 0 100%; object-fit: contain; }}
  .pt-flota {{ position: static; padding: 9px 12px; font-size: .76rem; max-width: none; border-radius: 14px;
    flex: 0 0 calc(50% - 4px); box-sizing: border-box; animation: ptPop .8s var(--pt-ease) both; }}
  .pt-flota b {{ font-size: .84rem; }}
  .pt-credito {{ position: static; display:block; margin: 10px auto 0; width: fit-content; }}
  .pt-banda-num {{ display: none; }}
  .pt-galeria {{ display:grid; grid-template-columns: 1fr 1fr; gap: 14px; min-height: 0; }}
  .pt-galeria .pt-texto {{ grid-column: 1 / -1; order: -1; margin-bottom: 8px; }}
  .pt-foto {{ position: static; width: auto; transform: none !important; }}
  .pt-panel {{ position: relative; top: 0; grid-template-columns: 1fr; min-height: 0; border-radius: 24px; margin-bottom: 16px; }}
  .pt-panel .pt-cifra {{ font-size: 3.4rem; }}
  div[data-testid="stHorizontalBlock"]:has(> div[data-testid="stColumn"] div[data-testid="stMetric"]) {{ flex-wrap: wrap; gap: .75rem; }}
  div[data-testid="stHorizontalBlock"]:has(> div[data-testid="stColumn"] div[data-testid="stMetric"]) > div[data-testid="stColumn"] {{
    min-width: calc(50% - .4rem) !important; flex: 1 1 calc(50% - .4rem) !important; width: calc(50% - .4rem) !important; }}
  div[data-testid="stMetric"] {{ padding: 14px 14px; border-radius: 16px; }}
  div[data-testid="stMetricValue"] {{ font-size: 1.7rem !important; }}
  .pt-panel figure img {{ height: 200px; }}
  .pt-banda {{ border-radius: 24px; }}
}}
</style>
"""


def es(texto: str) -> str:
    """Coma decimal (convención del informe)."""
    return texto.replace(".", ",")


def num(v: float, decimales: int = 0) -> str:
    """Número en formato español: punto de miles y coma decimal."""
    s = f"{v:,.{decimales}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


def tabla_es(df: pd.DataFrame, decimales: dict[str, int] | None = None, por_defecto: int = 0):
    """Redondea las columnas numéricas y las presenta con separadores en español."""
    decimales = decimales or {}
    df = df.copy()
    columnas = df.select_dtypes("number").columns
    for c in columnas:
        df[c] = df[c].round(decimales.get(c, por_defecto))
    fmt = {c: (lambda v, d=decimales.get(c, por_defecto): "" if pd.isna(v) else num(v, d)) for c in columnas}
    return df.style.format(fmt)


def aplicar() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def encabezado(etiqueta: str, titulo: str, texto: str = "", numero: str = "") -> None:
    """Banda de color con el título de la sección (lenguaje visual común a todas las páginas)."""
    st.markdown(
        '<section class="pt-banda">'
        + (f'<div class="pt-banda-num">{html.escape(numero)}</div>' if numero else "")
        + f'<div class="pt-ojo">{html.escape(etiqueta)}</div>'
        f'<div class="pt-banda-h" role="heading" aria-level="1">{titulo}</div>'
        + (f"<p>{texto}</p>" if texto else "")
        + "</section>",
        unsafe_allow_html=True,
    )


def titulo_seccion(kicker: str, titulo: str, texto: str = "", centrado: bool = False, ancla: str = "") -> None:
    clase = "pt-rev pt-centro" if centrado else "pt-rev"
    st.markdown(
        f'<div class="{clase}"' + (f' id="{ancla}"' if ancla else "") + f'><div class="pt-kicker">{html.escape(kicker)}</div>'
        f'<div class="pt-h2" role="heading" aria-level="2">{titulo}</div>'
        + (f'<p class="pt-lead">{texto}</p>' if texto else "")
        + "</div>",
        unsafe_allow_html=True,
    )


def nota(texto: str) -> None:
    st.markdown(f'<div class="pt-note">{texto}</div>', unsafe_allow_html=True)


def tarjeta(titulo: str, texto: str, etiqueta: str = "") -> str:
    tag = f'<span class="pt-tag">{html.escape(etiqueta)}</span>' if etiqueta else ""
    return f'<div class="pt-card">{tag}<h4>{titulo}</h4><p>{texto}</p></div>'


def pie() -> None:
    st.markdown(
        '<div class="pt-foot"><b>PotaTech</b> · Proyecto integrador de Diseño de Máquinas · Escuela Politécnica Nacional · '
        "GR2 · 2026-B. Datos de encuesta reales y anonimizados; los parámetros de simulación son supuestos editables.</div>",
        unsafe_allow_html=True,
    )


def grafico(fig: go.Figure, alto: int | None = None) -> None:
    if alto:
        fig.update_layout(height=alto)
    st.plotly_chart(fig, use_container_width=True, config=CONFIG_PLOTLY, theme=None)
