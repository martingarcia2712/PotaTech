# PotaTech · Peladora de papas automatizada con lazo cerrado

Aplicación en Python y Streamlit del proyecto integrador de **Diseño de Máquinas** (Escuela Politécnica Nacional, GR2).
Presenta el cuestionario aplicado, procesa las **160 respuestas reales** (Google Forms, 9 al 11 de octubre de 2026),
jerarquiza las necesidades del usuario para la peladora automatizada, construye una matriz QFD exploratoria y simula
el ciclo de vida comercial a 48 meses con VAN, recuperación y sensibilidad.

## Secciones

| Sección | Contenido |
| --- | --- |
| Proyecto | Concepto, diagrama del lazo cerrado (celda de carga, sensor RGB, ESP32, variador, electroválvula) y simulación ilustrativa de un lote. |
| Cuestionario | Las dos ramas del instrumento (negocios y hogares), opciones registradas y descarga de los datos anonimizados. |
| Resultados | Distribución por perfil, comparación de utilidad percibida y exploración de cada pregunta con recuentos y porcentajes. |
| Necesidades | Once necesidades con su evidencia en la encuesta, peso ajustable entre segmentos, importancia 1–5 y peso relativo. |
| QFD | Matriz necesidades–características técnicas editable (0, 1, 3, 9), puntajes `P_j = Σ w_i r_ij` y prioridad relativa. |
| Negocio | Escenario base del informe (USD 1 200, USD 900, 132 máquinas) o demanda derivada de la encuesta (P7 y P12/P13); ciclo de vida de 48 meses, VAN, recuperación, sensibilidad y curva de precio. |

## Ejecución local

Requiere Python 3.11 o superior.

```bash
python -m venv .venv
source .venv/bin/activate          # En Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Se abre en <http://localhost:8501>. En PyCharm: configuración *Run* con **Module name** `streamlit`,
**Parameters** `run app.py` y **Working directory** en esta carpeta.

## Publicación en Streamlit Community Cloud

1. Suba esta carpeta, tal como está, a un repositorio de GitHub (público o privado).
2. Ingrese en <https://share.streamlit.io> con su cuenta de GitHub y pulse **Create app**.
3. Elija el repositorio, la rama `main` y el archivo principal `app.py`. En *Advanced settings* seleccione Python 3.12.
4. Pulse **Deploy**. La plataforma instala `requirements.txt` y aplica el tema de `.streamlit/config.toml`.
5. Copie el enlace público (`https://<nombre>.streamlit.app`) en el cuadro de enlaces verificables del informe.

Cada `git push` a la rama publicada actualiza la aplicación automáticamente.

## Datos y anonimización

- `data/encuesta_anonimizada.csv` es la única fuente que lee la aplicación. No contiene marcas temporales, correos ni
  nombres; cada registro tiene un identificador aleatorio (R001–R160) que no sigue el orden de llegada, y las respuestas
  escritas en «Otro» se reemplazaron por etiquetas genéricas.
- `scripts/anonimizar.py` reproduce ese archivo desde la exportación original de Google Forms:
  `python scripts/anonimizar.py ruta/al/export.csv`. **No suba la exportación original al repositorio.**

## Supuestos y límites

- El cuestionario se aplicó cuando el concepto incluía pelado y corte. Para la peladora automatizada se usan las
  respuestas sobre pelado, tiempo, desperdicio, limpieza, espacio, seguridad y precio; las referidas al corte se
  informan, pero no se trasladan a los requisitos.
- La simulación del lote es didáctica (modelo de primer orden con constantes supuestas); se reemplazará con ensayos.
  Representa la peladora del informe: cámara fija abrasiva, disco giratorio en el fondo y descarga con el disco en giro lento.
- Con sus valores iniciales, el simulador reproduce el escenario comercial del informe (132 máquinas, USD 31 424 de
  utilidad acumulada). El simulador de negocio no incluye impuestos, deuda, capital de trabajo ni valor residual. El tamaño del mercado,
  los costos y el precio son supuestos editables que deben justificarse con fuentes y cotizaciones.
- La muestra de negocios es pequeña (n = 16): cada respuesta equivale a 6,25 puntos porcentuales.

## Estructura

```
app.py                     Navegación y configuración de la página
secciones/                 Una página por sección
potalib/datos.py           Lectura de datos y catálogo de preguntas
potalib/modelos.py         Necesidades, QFD, simulación del lote y modelo de negocio
potalib/estilo.py          Tema visual y plantilla de Plotly
potalib/graficos.py        Gráficos reutilizables
assets/                    Diagrama del lazo y vista del modelo CAD
data/                      Encuesta anonimizada
scripts/anonimizar.py      Anonimización reproducible
.streamlit/config.toml     Tema claro
```
