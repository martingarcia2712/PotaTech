"""PotaTech · Peladora de papas automatizada con lazo cerrado.

Aplicación del proyecto integrador de Diseño de Máquinas (EPN). Ejecutar con:
    streamlit run app.py
"""
import streamlit as st

from potalib import estilo

st.set_page_config(page_title="PotaTech · Peladora automatizada", page_icon="🥔", layout="wide",
                   initial_sidebar_state="collapsed")
estilo.aplicar()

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
