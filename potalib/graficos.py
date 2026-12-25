"""Gráficos reutilizables con Plotly."""
from __future__ import annotations

import textwrap

import pandas as pd
import plotly.graph_objects as go

from .estilo import AZUL, BORDE, TINTA, TINTA_2


def _envolver(txt: str, ancho: int = 34) -> str:
    return "<br>".join(textwrap.wrap(str(txt), ancho)) or str(txt)


def barras(tabla: pd.DataFrame, titulo: str, color: str = AZUL, ancho_etiqueta: int = 34) -> go.Figure:
    """Barras horizontales con recuento y porcentaje del grupo."""
    t = tabla.iloc[::-1]
    etiquetas = [_envolver(r, ancho_etiqueta) for r in t["Respuesta"]]
    n = tabla.attrs.get("n", int(tabla["Respuestas"].sum()))
    fig = go.Figure(
        go.Bar(
            x=t["Respuestas"], y=etiquetas, orientation="h", marker=dict(color=color, cornerradius=4),
            text=[f"{c}  ·  {p:.1f} %".replace(".", ",") for c, p in zip(t["Respuestas"], t["%"])], textposition="outside",
            textfont=dict(color=TINTA_2, size=12), cliponaxis=False,
            customdata=list(zip(t["Respuesta"], t["%"])),
            hovertemplate="<b>%{customdata[0]}</b><br>%{x} de " + str(n) + " (%{customdata[1]:.1f} %)<extra></extra>",
        )
    )
    alto = max(240, 46 * len(t) + 90)
    fig.update_layout(
        title=titulo, height=alto, showlegend=False,
        xaxis=dict(title=None, showgrid=False, showticklabels=False, range=[0, t["Respuestas"].max() * 1.35]),
        yaxis=dict(title=None, tickfont=dict(color=TINTA, size=12)),
    )
    return fig


def dona(valores: pd.Series, colores: list[str], titulo: str, centro: str) -> go.Figure:
    fig = go.Figure(
        go.Pie(
            labels=valores.index, values=valores.values, hole=0.68, sort=False, direction="clockwise",
            marker=dict(colors=colores, line=dict(color="white", width=2)), textinfo="none",
            hovertemplate="<b>%{label}</b><br>%{value} respuestas (%{percent})<extra></extra>",
        )
    )
    fig.update_layout(
        title=titulo, height=340, showlegend=True,
        legend=dict(orientation="h", y=-0.08, yanchor="top", x=0.5, xanchor="center"),
        annotations=[dict(text=centro, showarrow=False, font=dict(size=20, color=TINTA), x=0.5, y=0.5, xref="paper", yref="paper")],
        margin=dict(l=16, r=16, t=56, b=50),
    )
    return fig


def marco_vacio(fig: go.Figure) -> go.Figure:
    fig.update_xaxes(showline=True, linecolor=BORDE)
    return fig
