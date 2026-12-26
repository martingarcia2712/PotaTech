"""PotaTech · Peladora de papas automatizada con lazo cerrado.

Aplicación del proyecto integrador de Diseño de Máquinas (EPN). Ejecutar con:
    streamlit run app.py
"""
from pathlib import Path
import importlib
import os
import sys

import streamlit as st

import potalib.datos
import potalib.estilo
import potalib.graficos
import potalib.modelos

# Streamlit Community Cloud actualiza los archivos con cada «git push» sin reiniciar el proceso, de modo que los
# módulos de potalib ya importados quedarían en su versión anterior. Se recargan cuando su archivo cambia.
for _nombre in ("potalib.estilo", "potalib.datos", "potalib.graficos", "potalib.modelos"):
    _mod = sys.modules[_nombre]
    _mtime = os.path.getmtime(_mod.__file__)
    if getattr(_mod, "_mtime_cargado", None) != _mtime:
        _mod = importlib.reload(_mod)
        _mod._mtime_cargado = _mtime

from potalib import estilo  # noqa: E402

st.set_page_config(page_title="PotaTech · Peladora automatizada", page_icon="🥔", layout="wide",
                   initial_sidebar_state="collapsed")
estilo.aplicar()
st.logo(str(Path(__file__).parent / "assets" / "logo.svg"), size="large")

paginas = [
    st.Page("secciones/inicio.py", title="Proyecto", icon=":material/settings_motion_mode:", default=True),
    st.Page("secciones/cuestionario.py", title="Cuestionario", icon=":material/assignment:"),
    st.Page("secciones/resultados.py", title="Resultados", icon=":material/bar_chart:"),
    st.Page("secciones/necesidades.py", title="Necesidades", icon=":material/format_list_numbered:"),
    st.Page("secciones/qfd.py", title="QFD", icon=":material/grid_on:"),
    st.Page("secciones/negocio.py", title="Negocio", icon=":material/trending_up:"),
]
st.navigation(paginas, position="top").run()
estilo.pie()
