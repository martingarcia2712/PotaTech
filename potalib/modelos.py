"""Cálculos: jerarquización de necesidades, QFD exploratorio, lazo de control y negocio."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .datos import HOGAR, NEGOCIO, TRAMOS_NEGOCIO

# ---------------------------------------------------------------------------
# 1. Necesidades: cada una se apoya en respuestas concretas de la encuesta.
# ---------------------------------------------------------------------------
NECESIDADES = [
    dict(id="N1", necesidad="Reducir el tiempo de pelado",
         evidencia={"N_P9": ["Reducción del tiempo de preparación"],
                    "H_P4": ["El tiempo que toma pelar cada papa"], "H_P9": ["Rapidez en el proceso"]},
         respuesta="Ciclo automático: el sensor RGB detiene el pelado en cuanto se alcanza el grado objetivo."),
    dict(id="N2", necesidad="Minimizar la pérdida de pulpa",
         evidencia={"N_P9": ["Reducción del desperdicio de papa"], "H_P4": ["La suciedad o desperdicio al pelar"]},
         respuesta="Parada por grado de pelado (RGB) con el disco a velocidad nominal fijada por el variador: se evita sobrepelar."),
    dict(id="N3", necesidad="Precio de adquisición accesible",
         evidencia={"N_P9": ["Precio de adquisición"], "N_P10": ["Precio demasiado alto"],
                    "H_P9": ["Precio accesible"], "H_P10": ["El precio podría ser elevado"]},
         respuesta="Componentes comerciales de bajo costo (ESP32, celda de carga, sensor RGB) sobre una estructura existente."),
    dict(id="N4", necesidad="Operación segura",
         evidencia={"N_P9": ["Seguridad"], "H_P9": ["Seguridad al usarlo"]},
         respuesta="Enclavamiento cableado de la tapa y paro de emergencia, independientes del programa; rampas del variador."),
    dict(id="N5", necesidad="Limpieza fácil e higiénica",
         evidencia={"N_P9": ["Facilidad de limpieza"], "N_P10": ["Dificultad de limpieza"],
                    "H_P4": ["Limpiar los utensilios después de preparar"], "H_P9": ["Facilidad de limpieza"],
                    "H_P10": ["Sería difícil o peligroso de lavar"]},
         respuesta="Enjuague con la electroválvula al final del ciclo y acceso a la cámara sin herramientas."),
    dict(id="N6", necesidad="Equipo compacto",
         evidencia={"N_P10": ["Falta de espacio"], "H_P9": ["Tamaño compacto (que no ocupe mucho espacio)"],
                    "H_P10": ["Ocuparía demasiado espacio en la cocina"]},
         respuesta="Módulo electrónico compacto y desmontable en la propia máquina; sin equipos auxiliares externos."),
    dict(id="N7", necesidad="Menos mano de obra por lote",
         evidencia={"N_P9": ["Ahorro de mano de obra"]},
         respuesta="El operador solo carga y descarga: pesaje, agua, velocidad y parada son automáticos."),
    dict(id="N8", necesidad="Resultado confiable y repetible",
         evidencia={"N_P10": ["Desconfianza en una máquina nueva", "Prefiero realizar el proceso manualmente"],
                    "H_P10": ["Prefiero hacerlo de manera manual"]},
         respuesta="El lazo cerrado repite el mismo criterio de parada en cada lote, sin depender del operador."),
    dict(id="N9", necesidad="Capacidad ajustable al volumen",
         evidencia={"N_P10": ["Mi volumen de papa no justifica la compra"],
                    "H_P10": ["No consumo suficiente papa como para justificarlo"]},
         respuesta="La celda de carga mide cada lote (hasta 25 lb) y el tiempo de pelado se ajusta a la masa real; la velocidad es la misma para cualquier carga."),
    dict(id="N10", necesidad="Bajo consumo de agua y energía",
         evidencia={"N_P9": ["Bajo consumo de energía", "Bajo consumo de agua"], "N_P10": ["Alto consumo de energía"]},
         respuesta="Agua solo durante el pelado (electroválvula) y motor a velocidad nominal con arranque en rampa (variador)."),
    dict(id="N11", necesidad="Durabilidad y mantenimiento sencillo",
         evidencia={"N_P9": ["Facilidad de mantenimiento"], "N_P10": ["Costos de mantenimiento"],
                    "H_P9": ["Durabilidad de los materiales"]},
         respuesta="Arranque suave con variador (menos esfuerzo en las correas y los rodamientos) y registro de ciclos en el ESP32."),
]

DESCARTADAS = {
    "Uniformidad del corte": "corresponde a la función de corte, eliminada del alcance actual",
    "Cortar las papas de forma uniforme": "corresponde a la función de corte, eliminada del alcance actual",
}


def _menciona(df: pd.DataFrame, evidencia: dict[str, list[str]]) -> pd.Series:
    marca = pd.Series(False, index=df.index)
    for col, respuestas in evidencia.items():
        partes = df[col].fillna("").str.split(";")
        marca |= partes.map(lambda xs: any(x.strip() in respuestas for x in xs))
    return marca


def jerarquizar(df: pd.DataFrame, peso_negocios: float) -> pd.DataFrame:
    """Frecuencia de mención por segmento, puntaje combinado e importancia 1–5.

    f_s = personas del segmento s que mencionan la necesidad / tamaño del segmento s
    F   = w·f_negocios + (1 − w)·f_hogares
    I   = 1 + 4·F / max(F)        peso relativo = I / ΣI
    """
    neg, hog = df[df.perfil == NEGOCIO], df[df.perfil == HOGAR]
    filas = []
    for n in NECESIDADES:
        ev_n = {k: v for k, v in n["evidencia"].items() if k.startswith("N_")}
        ev_h = {k: v for k, v in n["evidencia"].items() if k.startswith("H_")}
        m_n = int(_menciona(neg, ev_n).sum()) if ev_n else 0
        m_h = int(_menciona(hog, ev_h).sum()) if ev_h else 0
        filas.append(dict(ID=n["id"], Necesidad=n["necesidad"], m_neg=m_n, m_hog=m_h,
                          f_neg=m_n / len(neg), f_hog=m_h / len(hog), Respuesta=n["respuesta"]))
    t = pd.DataFrame(filas)
    t["F"] = peso_negocios * t.f_neg + (1 - peso_negocios) * t.f_hog
    t["Importancia"] = 1 + 4 * t.F / t.F.max()
    t["Peso %"] = t.Importancia / t.Importancia.sum() * 100
    t = t.sort_values("F", ascending=False).reset_index(drop=True)
    t.insert(0, "Rango", t.index + 1)
    return t


# ---------------------------------------------------------------------------
# 2. QFD exploratorio: necesidades frente a características técnicas.
# ---------------------------------------------------------------------------
CARACTERISTICAS = pd.DataFrame(
    [
        ("T1", "Tiempo de ciclo por lote", "min/lote", "▼", "≤ 4 min con 25 lb"),
        ("T2", "Pérdida de pulpa", "% masa", "▼", "≤ 8 %"),
        ("T3", "Grado de pelado al detener", "% (índice RGB)", "▲", "≥ 90 %"),
        ("T4", "Resolución del pesaje", "g", "▼", "≤ 50 g"),
        ("T5", "Consumo de agua", "L/kg", "▼", "≤ 1,5 L/kg"),
        ("T6", "Energía específica", "Wh/kg", "▼", "≤ 5 Wh/kg"),
        ("T7", "Costo de fabricación", "USD", "▼", "Por definir con cotizaciones"),
        ("T8", "Huella en planta", "m²", "▼", "≤ 0,35 m²"),
        ("T9", "Tiempo de limpieza", "min", "▼", "≤ 5 min"),
        ("T10", "Protecciones y enclavamientos", "n.º", "▲", "Tapa + paro de emergencia"),
        ("T11", "Intervención del operador", "min/lote", "▼", "≤ 1 min (carga y descarga)"),
    ],
    columns=["Código", "Característica", "Unidad", "Sentido", "Meta preliminar"],
)

# Relaciones 9 (fuerte), 3 (media), 1 (débil), 0 (ninguna). Filas en el orden de NECESIDADES.
RELACIONES = np.array([
    #  T1 T2 T3 T4 T5 T6 T7 T8 T9 T10 T11
    [9, 1, 3, 1, 0, 1, 0, 0, 0, 0, 3],   # N1 tiempo
    [3, 9, 9, 1, 1, 0, 0, 0, 0, 0, 0],   # N2 pulpa
    [0, 0, 1, 1, 1, 1, 9, 3, 0, 1, 0],   # N3 precio
    [0, 0, 0, 0, 0, 0, 1, 0, 1, 9, 3],   # N4 seguridad
    [0, 0, 0, 0, 3, 0, 0, 1, 9, 1, 1],   # N5 limpieza
    [0, 0, 0, 0, 0, 0, 3, 9, 1, 0, 0],   # N6 compacto
    [3, 0, 3, 3, 0, 0, 0, 0, 1, 1, 9],   # N7 mano de obra
    [1, 3, 9, 3, 0, 0, 0, 0, 0, 1, 3],   # N8 repetible
    [3, 1, 1, 9, 1, 1, 0, 0, 0, 0, 0],   # N9 capacidad
    [1, 0, 0, 1, 9, 9, 0, 0, 1, 0, 0],   # N10 consumo
    [0, 0, 0, 0, 0, 3, 3, 0, 3, 1, 0],   # N11 durabilidad
])


def qfd(pesos: pd.Series, relaciones: pd.DataFrame) -> pd.DataFrame:
    """P_j = Σ_i w_i·r_ij ; R_j = 100·P_j / Σ_k P_k."""
    w = pesos.reindex(relaciones.index).fillna(0).to_numpy()
    p = w @ relaciones.to_numpy(dtype=float)
    out = CARACTERISTICAS.copy()
    out["Puntaje"] = p
    out["Prioridad %"] = p / p.sum() * 100 if p.sum() else 0
    return out.sort_values("Puntaje", ascending=False).reset_index(drop=True)


# ---------------------------------------------------------------------------
# 3. Lazo cerrado: simulación ilustrativa de un lote.
# ---------------------------------------------------------------------------
def simular_lote(masa_kg: float, objetivo: float, frecuencia_hz: float = 50.0, t_max_s: float = 600,
                 f_descarga_hz: float = 15.0, dt: float = 1.0) -> pd.DataFrame:
    """Modelo didáctico de primer orden (parámetros supuestos, no medidos).

    Grado de pelado: dP/dt = k·(1 − P), con k proporcional a la velocidad del disco
    y decreciente con la masa del lote. La velocidad no depende de la masa: un lote mayor
    solo tarda más. La pérdida de pulpa crece con el tiempo de contacto.
    Estados: tara y carga → arranque (rampa del variador y apertura de la electroválvula)
    → pelado → detención (P ≥ umbral o temporizador de seguridad: se cierra la válvula
    y el variador reduce la velocidad) → descarga con el disco en giro lento.
    """
    rpm_disco_50 = 910 * 50 / 150             # motor a 50 Hz y poleas de 50 y 150 mm de diámetro de referencia (≈ 303 rpm)
    rpm = rpm_disco_50 * frecuencia_hz / 50
    k = 0.0105 * (rpm / rpm_disco_50) * (11.34 / max(masa_kg, 0.5)) ** 0.35   # 1/s, supuesto (caso base: 50 Hz)
    rampa, t_carga, t_descarga = 4.0, 3.0, 15.0
    t, p, filas, fin_pelado, motivo = 0.0, 0.0, [], None, "umbral"
    while True:
        if t < t_carga:
            fase, f_act, valv = "Tara y carga", 0.0, 0
        elif fin_pelado is None and p < objetivo and t - t_carga < t_max_s:
            fase = "Pelado"
            f_act = min(frecuencia_hz, frecuencia_hz * (t - t_carga) / rampa)
            valv = 1
            p += k * (f_act / frecuencia_hz) * (1 - p) * dt
        else:
            if fin_pelado is None:
                fin_pelado = t
                motivo = "umbral" if p >= objetivo else "temporizador"
            fase, f_act, valv = "Descarga", min(f_descarga_hz, frecuencia_hz), 0
        contacto = min(t, fin_pelado if fin_pelado is not None else t) - t_carga
        perdida = 1.2 + 0.0085 * max(contacto, 0) * (frecuencia_hz / 50) if t >= t_carga else 0.0
        filas.append(dict(t=t, fase=fase, P=min(p, 1.0) * 100, f=f_act, valvula=valv,
                          masa=masa_kg * (1 - perdida / 100)))
        if fin_pelado is not None and t - fin_pelado >= t_descarga:
            break
        t += dt
    out = pd.DataFrame(filas)
    out.attrs["motivo"] = motivo
    out.attrs["fin_pelado"] = fin_pelado
    return out


# ---------------------------------------------------------------------------
# 4. Negocio: ciclo de vida comercial a 48 meses (estructura del ejemplo docente).
# ---------------------------------------------------------------------------
PESOS_INTENCION = {
    "Definitivamente la utilizaría": 1.0, "Probablemente la utilizaría": 0.5, "Tal vez la utilizaría": 0.2,
    "Probablemente no la utilizaría": 0.0, "Definitivamente no la utilizaría": 0.0,
}

# Escenario base del informe (Sección 1.6 y anexo comercial): 16 trimestres, USD 1 200 de precio,
# USD 900 de costo variable, USD 150 de costo fijo por trimestre, garantía del 1,5 % de los ingresos,
# promoción de USD 350, 250, 150 y 100 por trimestre según la etapa y capital de referencia de USD 6 000.
UNIDADES_INFORME = [1, 2, 3, 4, 6, 8, 10, 12, 12, 14, 14, 14, 11, 9, 7, 5]
ETAPAS_INFORME = ["Introducción", "Crecimiento", "Madurez", "Declive"]
PROMO_TRIMESTRAL = {"Desarrollo": 0, "Introducción": 350, "Crecimiento": 250, "Introducción y crecimiento": 300,
                    "Madurez": 150, "Saturación": 150, "Declive": 100}

DEFAULT = dict(
    modo="informe", mercado=2000, conversion=0.30, precio=1200, variable=900, fijo=50, garantia=0.015,
    inversion=6000, activo=0, capacidad=8, inflacion=0.0, precio_var=0.0, descuento=0.12,
    lanzamiento=4, madurez=16, saturacion=28, declive=38, cola=0.25, filtro="P13",
)


def acepta_precio(neg: pd.DataFrame, precio: float, filtro: str) -> pd.Series:
    """Indicador de disposición de pago para cada negocio encuestado.

    P12: compra si el precio no supera el límite superior de su tramo de precio máximo.
    P13: compra si el precio es menor que el límite inferior de su tramo «demasiado costosa».
    Sin filtro: no se aplica restricción de precio.
    """
    if filtro == "P12":
        return neg["N_P12"].map(lambda v: TRAMOS_NEGOCIO.get(v, (0, -1))[1] >= precio)
    if filtro == "P13":
        return neg["N_P13"].map(lambda v: TRAMOS_NEGOCIO.get(v, (0, 0))[0] > precio)
    return pd.Series(True, index=neg.index)


def curva_precio(neg: pd.DataFrame, precios: np.ndarray) -> pd.DataFrame:
    filas = []
    for pr in precios:
        filas.append(dict(Precio=pr, P12=acepta_precio(neg, pr, "P12").mean() * 100,
                          P13=acepta_precio(neg, pr, "P13").mean() * 100))
    return pd.DataFrame(filas)


def potencial(neg: pd.DataFrame, p: dict) -> float:
    peso = neg["N_P7"].map(PESOS_INTENCION).fillna(0) * p["conversion"]
    ok = acepta_precio(neg, p["precio"], p["filtro"]).astype(float)
    return p["mercado"] * float((peso * ok).mean())


def _reparto(valores: list[float], partes: int = 3) -> np.ndarray:
    """Reparte cada valor trimestral en meses enteros con redondeo por diferencias acumuladas."""
    mensual = np.repeat(np.asarray(valores, dtype=float) / partes, partes)
    return np.diff(np.r_[0, np.floor(np.cumsum(mensual) + 1e-9)]).astype(int)


def calcular(neg: pd.DataFrame, p: dict) -> tuple[pd.DataFrame, dict]:
    """Ciclo comercial mensual a 48 meses.

    modo «informe»: ventas del escenario base del informe (132 máquinas en 16 trimestres).
    modo «encuesta»: demanda = potencial de la encuesta distribuido con la curva de ciclo de vida.
    """
    meses = np.arange(1, 49)
    anio = (meses - 1) // 12
    if p["modo"] == "informe":
        unidades = [u * p.get("factor_ventas", 1.0) for u in UNIDADES_INFORME]
        demanda = _reparto(unidades)
        pot = float(sum(unidades))
        etapa = np.array([ETAPAS_INFORME[(m - 1) // 12] for m in meses])
    else:
        pot = potencial(neg, p) * p.get("factor_ventas", 1.0)
        nodos = [1, p["lanzamiento"], p["madurez"], p["declive"], 48]
        niveles = [0, 0.12, 1, 1, p["cola"]]
        curva = np.interp(meses, nodos, niveles)
        curva[meses < p["lanzamiento"]] = 0
        deseada = pot * curva / curva.sum() if curva.sum() else np.zeros(48)
        demanda = np.diff(np.r_[0, np.floor(np.cumsum(deseada) + 1e-9)]).astype(int)
        etapa = np.select(
            [meses < p["lanzamiento"], meses < p["madurez"], meses < p["saturacion"], meses < p["declive"]],
            ["Desarrollo", "Introducción y crecimiento", "Madurez", "Saturación"], default="Declive")
    ventas = np.minimum(demanda, p["capacidad"]).astype(int)
    precio = p["precio"] * (1 + p["precio_var"]) ** anio
    costo = p["variable"] * (1 + p["inflacion"]) ** anio
    fijo = p["fijo"] * (1 + p["inflacion"]) ** anio
    ingresos, variable = ventas * precio, ventas * costo
    garantia = p["garantia"] * ingresos
    promocion = np.array([PROMO_TRIMESTRAL[e] / 3 for e in etapa])
    ebitda = ingresos - variable - fijo - garantia - promocion
    dep = np.full(48, p["activo"] / 48)
    flujo = ebitda.copy()
    flujo[0] -= p["inversion"]
    acumulado = np.cumsum(flujo)
    tasa = (1 + p["descuento"]) ** (1 / 12) - 1
    van = -p["inversion"] + float(np.sum(ebitda / (1 + tasa) ** meses))
    rec = np.flatnonzero(acumulado >= 0)
    tabla = pd.DataFrame({
        "Mes": meses, "Año": anio + 1, "Etapa": etapa, "Demanda": demanda, "Ventas": ventas,
        "Demanda no atendida": demanda - ventas, "Precio": precio, "Ingresos": ingresos,
        "Costo variable": variable, "Costo fijo": fijo, "Garantía": garantia, "Promoción": promocion,
        "EBITDA": ebitda, "Depreciación": dep, "Utilidad operativa": ebitda - dep, "Flujo neto": flujo,
        "Caja acumulada": acumulado,
    })
    return tabla, dict(potencial=pot, van=van, recuperacion=int(rec[0] + 1) if len(rec) else None)
