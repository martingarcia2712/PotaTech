"""Genera la exportación anonimizada de la encuesta de PotaTech.

Uso:
    python scripts/anonimizar.py ruta/al/export_google_forms.csv

Elimina la marca temporal (y cualquier columna de correo o nombre, si existiera),
asigna un identificador secuencial sin relación con el orden de llegada,
abrevia los encabezados y normaliza los textos libres de la opción «Otro».
El resultado se guarda en data/encuesta_anonimizada.csv.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "data" / "encuesta_anonimizada.csv"

# Orden de las columnas del export original de Google Forms (26 columnas).
NOMBRES = [
    "marca_temporal", "perfil",
    # Rama de negocios de alimentos
    "N_P2", "N_P3", "N_P4", "N_P5", "N_P6", "N_P7", "N_P8", "N_P9", "N_P10", "N_P11", "N_P12", "N_P13",
    # Rama de hogares
    "H_P2", "H_P3", "H_P4", "H_P5", "H_P6", "H_P7", "H_P8", "H_P9", "H_P10", "H_P11", "H_P12", "H_P13",
]

PERFILES = {
    "Trabajo o soy propietario/a de un negocio de alimentos": "Negocio de alimentos",
    "Consumidor general / Preparo alimentos en el hogar": "Hogar",
    "No suelo cocinar": "No cocina / no consume papa",
}

# Respuestas escritas en «Otro» que se reescriben con una etiqueta genérica.
OTROS = {
    "Era propietaria, actualmente no tengo el negocio": "Otro (ya no tiene el negocio)",
    "Ya no tengo el negocio": "Otro (ya no tiene el negocio)",
    "Ya no realizó el pelado de papas": "Otro (ya no realiza el pelado)",
}

COLUMNAS_SENSIBLES = ("correo", "email", "e-mail", "nombre", "teléfono", "telefono", "cédula", "cedula")


def main(origen: str) -> None:
    df = pd.read_csv(origen, dtype=str)
    sensibles = [c for c in df.columns if any(k in c.lower() for k in COLUMNAS_SENSIBLES)]
    df = df.drop(columns=sensibles)
    if df.shape[1] != len(NOMBRES):
        raise SystemExit(f"Se esperaban {len(NOMBRES)} columnas y llegaron {df.shape[1]}.")
    df.columns = NOMBRES
    df = df.drop(columns=["marca_temporal"])

    df["perfil"] = df["perfil"].str.strip().map(
        lambda v: next((corto for largo, corto in PERFILES.items() if str(v).startswith(largo)), v)
    )
    for col in df.columns[1:]:
        df[col] = df[col].map(lambda v: v if pd.isna(v) else ";".join(OTROS.get(p.strip(), p.strip()) for p in str(v).split(";")))

    # Orden aleatorio con semilla fija: el identificador no revela el orden de llegada.
    df = df.sample(frac=1.0, random_state=np.random.RandomState(2026)).reset_index(drop=True)
    df.insert(0, "id", [f"R{i:03d}" for i in range(1, len(df) + 1)])
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(SALIDA, index=False, encoding="utf-8")
    print(f"{len(df)} respuestas anonimizadas → {SALIDA}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
