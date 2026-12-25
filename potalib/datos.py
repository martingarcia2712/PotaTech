"""Lectura de la encuesta anonimizada y catálogo de preguntas."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd
import streamlit as st

RUTA = Path(__file__).resolve().parents[1] / "data" / "encuesta_anonimizada.csv"

NEGOCIO = "Negocio de alimentos"
HOGAR = "Hogar"
NO_APLICA = "No cocina / no consume papa"


@dataclass(frozen=True)
class Pregunta:
    codigo: str            # columna del CSV
    numero: str            # número en el formulario
    texto: str             # enunciado tal como se aplicó
    corto: str             # rótulo breve para gráficos
    tipo: str = "unica"    # unica | multiple | escala
    orden: tuple = field(default_factory=tuple)  # orden lógico de las categorías


PERFIL = Pregunta(
    "perfil", "P1", "¿Cuál de las siguientes opciones describe mejor su perfil?", "Perfil",
    orden=(HOGAR, NEGOCIO, NO_APLICA),
)

NEGOCIOS = [
    Pregunta("N_P2", "P2", "Aproximadamente, ¿cuántos kilogramos de papa utiliza su establecimiento en un día normal?",
             "Papa utilizada al día", orden=("Menos de 5 kg", "5–10 kg", "11–20 kg", "21–40 kg", "41–100 kg", "Más de 100 kg")),
    Pregunta("N_P3", "P3", "¿Su establecimiento realiza actualmente el pelado o corte de papa?", "Realiza pelado o corte",
             orden=("Sí, realiza pelado y corte", "Solo realiza pelado", "Solo realiza corte",
                    "Compra la papa ya pelada o cortada", "No utiliza papa regularmente")),
    Pregunta("N_P4", "P4", "¿Conocía alguna máquina que integre en un mismo equipo el pelado y el corte de papa?",
             "Conocía máquinas integradas", orden=("Sí", "No", "No estoy seguro/a")),
    Pregunta("N_P5", "P5", "¿Ha adquirido su establecimiento alguna máquina o equipo para el procesamiento de papa?",
             "Equipos adquiridos"),
    Pregunta("N_P6", "P6", "¿Qué tan útil considera una máquina que integre el pelado y el corte de papa en un solo equipo?",
             "Utilidad percibida (1–5)", tipo="escala",
             orden=("1 = Nada útil", "2 = Poco útil", "3 = Moderadamente útil", "4 = Útil", "5 = Muy útil")),
    Pregunta("N_P7", "P7", "Si existiera una máquina de estas características y demostrara funcionar correctamente, "
             "¿qué tan dispuesto estaría su establecimiento a utilizarla?", "Disposición a utilizarla",
             orden=("Definitivamente la utilizaría", "Probablemente la utilizaría", "Tal vez la utilizaría",
                    "Probablemente no la utilizaría", "Definitivamente no la utilizaría")),
    Pregunta("N_P8", "P8", "¿En qué plazo consideraría incorporar una máquina de este tipo?", "Plazo de incorporación",
             orden=("Inmediatamente o en menos de 3 meses", "Entre 3 y 6 meses", "Entre 6 meses y 1 año",
                    "Más adelante", "No consideraría adquirirla")),
    Pregunta("N_P9", "P9", "¿Qué característica tendría mayor influencia en su decisión de adquirirla?",
             "Factores de compra", tipo="multiple"),
    Pregunta("N_P10", "P10", "¿Cuál sería la principal razón para NO adquirir una máquina de este tipo?",
             "Barreras de compra", tipo="multiple"),
    Pregunta("N_P11", "P11", "Aproximadamente, ¿cuánto tiempo dedica su establecimiento diariamente al pelado y corte de papa?",
             "Tiempo diario de pelado y corte",
             orden=("Menos de 30 minutos", "30 minutos–1 hora", "1–2 horas", "2–3 horas", "Más de 3 horas",
                    "Otro (ya no realiza el pelado)")),
    Pregunta("N_P12", "P12", "¿Cuál sería el precio máximo que consideraría pagar por una máquina semiautomática que integre "
             "el pelado y corte de papa y que demuestre reducir tiempo y desperdicio?", "Precio máximo (USD)",
             orden=("Menos de USD 200", "USD 200–399", "USD 400–599", "USD 600–999", "USD 1.000–1.499",
                    "USD 1.500–2.499", "USD 2.500 o más")),
    Pregunta("N_P13", "P13", "¿A partir de qué precio consideraría que una máquina de este tipo es demasiado costosa para su "
             "establecimiento?", "Umbral «demasiado costosa» (USD)",
             orden=("Menos de USD 200", "USD 200–399", "USD 400–599", "USD 600–999", "USD 1.000–1.499",
                    "USD 1.500–2.499", "USD 2.500 o más")),
]

HOGARES = [
    Pregunta("H_P2", "P2", "¿Con qué frecuencia preparan en su hogar platillos que requieran pelar y cortar papas "
             "(ej. papas fritas, guisos)?", "Frecuencia de preparación",
             orden=("Varias veces a la semana", "Una vez a la semana", "2–3 veces al mes", "Ocasionalmente / Casi nunca")),
    Pregunta("H_P3", "P3", "Aproximadamente, ¿cuántas libras o kilos de papa consumen en su hogar por semana?",
             "Consumo semanal", orden=("Menos de 2 kg (4 lbs)", "2–5 kg (4–11 lbs)", "5–10 kg (11–22 lbs)",
                                       "Más de 10 kg (22 lbs)")),
    Pregunta("H_P4", "P4", "¿Qué es lo que más le resulta molesto o laborioso al preparar papa en casa?", "Lo más laborioso"),
    Pregunta("H_P5", "P5", "¿Actualmente utiliza algún electrodoméstico o procesador para facilitar la preparación de "
             "vegetales en casa?", "Herramientas que usa"),
    Pregunta("H_P6", "P6", "¿Sabía que existen propuestas de diseño para integrar en un solo aparato el pelado y el corte "
             "automático de papa?", "Conocía propuestas integradas"),
    Pregunta("H_P7", "P7", "Si existiera un electrodoméstico compacto para el hogar que pele y pique la papa automáticamente "
             "en pocos minutos, ¿qué tan útil le parecería?", "Utilidad percibida (1–5)", tipo="escala",
             orden=("1 = Nada útil", "2 = Poco útil", "3 = Moderadamente útil", "4 = Útil", "5 = Muy útil")),
    Pregunta("H_P8", "P8", "¿Estaría dispuesto/a a comprar un equipo de este tipo para su hogar?", "Intención de compra",
             orden=("Definitivamente sí", "Probablemente sí", "Tal vez", "Probablemente no", "Definitivamente no")),
    Pregunta("H_P9", "P9", "¿Qué aspecto valora más al comprar un electrodoméstico para su cocina?",
             "Aspectos valorados", tipo="multiple"),
    Pregunta("H_P10", "P10", "¿Cuál sería el motivo principal por el que NO compraría este aparato para su casa?",
             "Barreras de compra"),
    Pregunta("H_P11", "P11", "¿En qué plazo consideraría adquirir un electrodoméstico de este tipo si sale al mercado?",
             "Plazo de compra", orden=("En cuanto esté disponible", "En los primeros 6 meses",
                                       "Esperaría opiniones de otros usuarios antes de comprar",
                                       "Solo si me lo regalan o estuviera en oferta", "No lo compraría")),
    Pregunta("H_P12", "P12", "¿Cuál sería el precio máximo que consideraría justo pagar por un equipo compacto para el hogar?",
             "Precio máximo (USD)", orden=("Menos de USD 50", "USD 50–99", "USD 100–149", "USD 150–199",
                                           "USD 200–299", "Más de USD 300")),
    Pregunta("H_P13", "P13", "¿A partir de qué valor consideraría que este electrodoméstico es demasiado costoso para el uso "
             "doméstico?", "Umbral «demasiado costoso» (USD)",
             orden=("Menos de USD 50", "USD 50–99", "USD 100–149", "USD 150–199", "USD 200–299", "Más de USD 300")),
]

POR_CODIGO = {p.codigo: p for p in [PERFIL, *NEGOCIOS, *HOGARES]}

# Límites (USD) de los tramos de precio: (inferior, superior).
TRAMOS_NEGOCIO = {
    "Menos de USD 200": (0, 199), "USD 200–399": (200, 399), "USD 400–599": (400, 599),
    "USD 600–999": (600, 999), "USD 1.000–1.499": (1000, 1499), "USD 1.500–2.499": (1500, 2499),
    "USD 2.500 o más": (2500, 4000),
}


@st.cache_data(show_spinner=False)
def cargar() -> pd.DataFrame:
    return pd.read_csv(RUTA, dtype=str)


def segmento(df: pd.DataFrame, perfil: str) -> pd.DataFrame:
    return df[df["perfil"] == perfil]


def opciones(serie: pd.Series) -> pd.Series:
    """Separa respuestas de selección múltiple (separador «;») en filas."""
    return serie.dropna().str.split(";").explode().str.strip().loc[lambda s: s != ""]


def frecuencias(df: pd.DataFrame, p: Pregunta) -> pd.DataFrame:
    """Recuento y porcentaje por categoría. En selección múltiple, el porcentaje es sobre quienes respondieron."""
    serie = df[p.codigo]
    n = int(serie.notna().sum())
    valores = opciones(serie) if p.tipo == "multiple" else serie.dropna().str.strip()
    vc = valores.value_counts()
    if p.orden:
        presentes = [c for c in p.orden if c in vc.index]
        resto = [c for c in vc.index if c not in presentes]
        vc = vc.reindex(presentes + resto)
    out = vc.rename_axis("Respuesta").reset_index(name="Respuestas")
    out["%"] = (out["Respuestas"] / max(n, 1) * 100).round(1)
    out.attrs["n"] = n
    return out


def escala_numerica(serie: pd.Series) -> pd.Series:
    return pd.to_numeric(serie.dropna().str.extract(r"^(\d)")[0], errors="coerce").dropna()
