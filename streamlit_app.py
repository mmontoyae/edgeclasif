# -*- coding: utf-8 -*-
"""
EdgeClasif v2.0 - Version web (Streamlit)
Gestor de eventos clasificados en el borde - Proyecto IoT-Edge IA
Grupo 3 - Arquitectura y Organizacion de Computadora - UPSE 2026-2

Reutiliza la misma logica de los modulos edgeclasif/ (la misma que usan la
version de escritorio y la de consola): registro y validacion (F-02),
clasificacion (F-03), consultas y reportes (F-04) y dashboard (F-05), con las
mejoras de la version 2.0 (M001 a M005).

Nota: en el entorno online el almacenamiento es temporal (los datos se
reinician al reiniciar la app); la logica de validacion y los calculos son
exactamente los mismos de la aplicacion local.
"""

import csv
import io
import datetime as dt

import streamlit as st
import matplotlib.pyplot as plt

from edgeclasif import almacenamiento as alm
from edgeclasif import registro
from edgeclasif import clasificacion
from edgeclasif import consultas
from edgeclasif import dashboard

NAVY = "#122447"
GOLD = "#FAC823"

st.set_page_config(page_title="EdgeClasif v2.0", page_icon="📡", layout="wide")

st.markdown(f"""
<style>
.block-container {{ padding-top: 1.2rem; }}
.ec-header {{ background:{NAVY}; padding:16px 22px; border-radius:10px; margin-bottom:14px;
             display:flex; align-items:center; gap:14px; }}
.ec-header h1 {{ color:#fff; margin:0; font-size:26px; }}
.ec-header span {{ color:#C7D2E8; font-size:14px; }}
.ec-badge {{ background:{GOLD}; color:{NAVY}; font-weight:700; padding:3px 10px;
             border-radius:6px; margin-left:auto; }}
div[data-testid="stMetricValue"] {{ color:{NAVY}; }}
</style>
<div class="ec-header">
  <h1>EdgeClasif</h1>
  <span>Gestor de eventos clasificados en el borde · IoT-Edge IA</span>
  <span class="ec-badge">v2.0</span>
</div>
""", unsafe_allow_html=True)

# --- estado (almacenamiento temporal en la sesion) ---
if "datos" not in st.session_state:
    st.session_state.datos = alm.cargar_todo()
datos = st.session_state.datos

tab_ini, tab_disp, tab_evt, tab_clf, tab_con, tab_dash = st.tabs(
    ["Inicio", "Dispositivos", "Eventos", "Clasificacion", "Consultas y reportes", "Dashboard"])

# ============================== INICIO ==============================
with tab_ini:
    st.subheader("Panel principal")
    st.write("EdgeClasif registra, valida, consulta y visualiza los eventos y los "
             "resultados de clasificacion del sistema IoT-Edge IA.")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Dispositivos", len(datos["DISPOSITIVO"]))
    c2.metric("Eventos", len(datos["EVENTO"]))
    c3.metric("Clasificaciones", consultas.total_eventos_clasificados(datos))
    c4.metric("Latencia prom. (ms)", consultas.latencia_promedio(datos))
    st.caption("Version web de demostracion. El almacenamiento es temporal: los registros "
               "nuevos se mantienen durante la sesion y se reinician al reiniciar la app.")

# ============================== DISPOSITIVOS ==============================
with tab_disp:
    st.subheader("Dispositivos (F-02)")
    st.dataframe(datos["DISPOSITIVO"], width="stretch", hide_index=True)
    with st.form("f_disp", clear_on_submit=True):
        st.markdown("**Registrar dispositivo**")
        a, b, c, d = st.columns(4)
        nombre = a.text_input("Nombre")
        tipo = b.selectbox("Tipo (M003)", registro.TIPOS_DISPOSITIVO)
        ubic = c.text_input("Ubicacion")
        estado = d.selectbox("Estado", ["activo", "inactivo"])
        if st.form_submit_button("Registrar"):
            ok, msg, _ = registro.registrar_dispositivo(datos, nombre, tipo, ubic, estado)
            (st.success if ok else st.error)(msg)
            if ok:
                st.rerun()

# ============================== EVENTOS ==============================
with tab_evt:
    st.subheader("Eventos (F-02 · ALG-01/02)")
    nombres = {d["id_dispositivo"]: d["nombre"] for d in datos["DISPOSITIVO"]}
    vista = [{"ID": e["id_evento"], "Dispositivo": nombres.get(e["id_dispositivo"], e["id_dispositivo"]),
              "Fecha/hora": e["fecha_hora"], "Descriptor": e["descriptor"],
              "Estado": e["estado_validacion"]} for e in datos["EVENTO"]]
    st.dataframe(vista, width="stretch", hide_index=True)
    with st.form("f_evt", clear_on_submit=True):
        st.markdown("**Registrar evento**")
        a, b, c = st.columns(3)
        opciones = {"%s - %s" % (d["id_dispositivo"], d["nombre"]): d["id_dispositivo"]
                    for d in datos["DISPOSITIVO"]}
        sel = a.selectbox("Dispositivo", list(opciones.keys()))
        fecha = b.text_input("Fecha/hora (AAAA-MM-DD HH:MM)",
                             value=dt.datetime.now().strftime("%Y-%m-%d %H:%M"))
        desc = c.text_input("Descriptor")
        if st.form_submit_button("Registrar"):
            ok, msg, ev = registro.registrar_evento(datos, opciones.get(sel, ""), fecha, desc)
            (st.success if ok else st.error)(msg if not ok else "%s (ID %s)" % (msg, ev["id_evento"]))
            if ok:
                st.rerun()

# ============================== CLASIFICACION ==============================
with tab_clf:
    st.subheader("Clasificacion (F-03 · ALG-03)")
    pend = [e for e in datos["EVENTO"] if e["estado_validacion"] != "valido"]
    st.markdown("**Eventos sin clasificar:**")
    st.dataframe([{"ID": e["id_evento"], "Fecha/hora": e["fecha_hora"], "Descriptor": e["descriptor"]}
                  for e in pend] or [{"ID": "", "Fecha/hora": "", "Descriptor": "(ninguno)"}],
                 width="stretch", hide_index=True)
    with st.form("f_clf", clear_on_submit=True):
        st.markdown("**Registrar clasificacion**")
        a, b, c = st.columns(3)
        ev_op = {e["id_evento"]: e["id_evento"] for e in pend}
        cl_op = {"%s - %s" % (x["id_clase"], x["nombre_clase"]): x["id_clase"] for x in datos["CLASE"]}
        mo_op = {"%s - %s" % (x["id_modelo"], x["nombre"]): x["id_modelo"] for x in datos["MODELO"]}
        sev = a.selectbox("Evento (ID)", list(ev_op.keys()) or ["(sin eventos pendientes)"])
        scl = b.selectbox("Clase", list(cl_op.keys()))
        smo = c.selectbox("Modelo", list(mo_op.keys()))
        d, e = st.columns(2)
        conf = d.text_input("Confianza 0-100 (admite coma)")
        lat = e.text_input("Latencia (ms)")
        st.caption("M001: la confianza admite coma decimal y se rechaza si sale de 0-100.")
        if st.form_submit_button("Clasificar"):
            ok, msg, _ = clasificacion.registrar_clasificacion(
                datos, ev_op.get(sev, ""), cl_op.get(scl, ""), mo_op.get(smo, ""), conf, lat)
            (st.success if ok else st.error)(msg)
            if ok:
                st.rerun()

# ============================== CONSULTAS Y REPORTES ==============================
with tab_con:
    st.subheader("Consultas y reportes (F-04)")
    rep, total = consultas.reporte_por_clase(datos)
    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown("**Reporte por clase (R-01)**")
        st.dataframe([{"Clase": r[0], "Total": r[1], "Porcentaje": "%s%%" % r[2]} for r in rep] +
                     [{"Clase": "TOTAL", "Total": total, "Porcentaje": ""}],
                     width="stretch", hide_index=True)
        # M004 - exportar a CSV (descarga)
        buf = io.StringIO(); w = csv.writer(buf)
        w.writerow(["clase", "total", "porcentaje"]); w.writerows(rep)
        st.download_button("Exportar R-01 a CSV (M004)", buf.getvalue(),
                           file_name="Reporte_R-01_por_clase.csv", mime="text/csv")
    with col2:
        st.metric("I-01 Latencia promedio (ms)", consultas.latencia_promedio(datos))
        st.metric("I-02 Total clasificados", consultas.total_eventos_clasificados(datos))
    st.divider()
    st.markdown("**Clasificaciones por clase (C-02)**")
    cl_op = {"%s - %s" % (x["id_clase"], x["nombre_clase"]): x["id_clase"] for x in datos["CLASE"]}
    sc = st.selectbox("Clase", list(cl_op.keys()), key="c02")
    res = consultas.consultar_clasificaciones_por_clase(datos, cl_op.get(sc, ""))
    st.dataframe([{"Evento": r["id_evento"], "Descriptor": r["descriptor"],
                   "Confianza": r["confianza"], "Latencia (ms)": r["latencia_ms"]} for r in res]
                 or [{"Evento": "", "Descriptor": "(sin resultados)", "Confianza": "", "Latencia (ms)": ""}],
                 width="stretch", hide_index=True)

# ============================== DASHBOARD ==============================
with tab_dash:
    st.subheader("Dashboard — 5 graficos (F-05)")
    figuras = dashboard.construir_figuras(datos)
    cols = st.columns(2)
    for i, (nombre, fig) in enumerate(figuras):
        cols[i % 2].pyplot(fig)
    plt.close("all")
