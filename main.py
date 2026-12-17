# -*- coding: utf-8 -*-
"""
EdgeClasif - Gestor de eventos clasificados en el borde
Aplicacion de apoyo al prototipo IoT-Edge IA (Proyecto 3)
Grupo 3 - Arquitectura y Organizacion de Computadora - UPSE 2026-2

Componente F-01: Menu principal. Desde aqui se accede a las demas funciones
(F-02 a F-05). Al salir se guardan las tablas y se genera el respaldo (M005).
"""

import os
from datetime import datetime

from edgeclasif import almacenamiento as alm
from edgeclasif import registro
from edgeclasif import clasificacion
from edgeclasif import consultas
from edgeclasif import dashboard

BASE = os.path.dirname(os.path.abspath(__file__))
CARPETA_REPORTES = os.path.join(BASE, "reportes")
CARPETA_GRAFICOS = os.path.join(BASE, "graficos")


# --------------------------- utilidades de consola -------------------------

def limpiar():
    os.system("cls" if os.name == "nt" else "clear")


def pausa():
    input("\nPresione ENTER para continuar...")


def leer(texto):
    return input(texto).strip()


def leer_fecha_opcional(texto):
    valor = leer(texto)
    if not valor:
        return None
    for formato in ["%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"]:
        try:
            return datetime.strptime(valor, formato)
        except ValueError:
            continue
    print("  (Fecha ignorada: formato no valido)")
    return None


def titulo(texto):
    print("=" * 60)
    print("  " + texto)
    print("=" * 60)


# ------------------------------ tablas de apoyo ----------------------------

def mostrar_dispositivos(datos):
    print("\nDispositivos registrados:")
    for d in datos["DISPOSITIVO"]:
        print("  [%s] %s - %s (%s) - %s" % (d["id_dispositivo"], d["nombre"],
              d["tipo"], d["ubicacion"], d["estado"]))


def mostrar_clases(datos):
    print("\nClases disponibles:")
    for c in datos["CLASE"]:
        print("  [%s] %s" % (c["id_clase"], c["nombre_clase"]))


def mostrar_modelos(datos):
    print("\nModelos disponibles:")
    for m in datos["MODELO"]:
        print("  [%s] %s v%s (exactitud %s%%)" % (m["id_modelo"], m["nombre"],
              m["version"], m["exactitud"]))


# ------------------------- F-02 Registro y validacion ----------------------

def menu_registrar_dispositivo(datos):
    limpiar(); titulo("F-02  Registrar dispositivo")
    mostrar_dispositivos(datos)
    print("\nTipos admitidos: sensor, camara, microfono")
    nombre = leer("Nombre: ")
    tipo = leer("Tipo (sensor/camara/microfono): ")
    ubicacion = leer("Ubicacion: ")
    estado = leer("Estado (activo/inactivo): ")
    ok, msg, disp = registro.registrar_dispositivo(datos, nombre, tipo, ubicacion, estado)
    print("\n" + ("OK - " if ok else "ERROR - ") + msg)
    pausa()


def menu_registrar_evento(datos):
    limpiar(); titulo("F-02  Registrar evento (ALG-01 / ALG-02)")
    mostrar_dispositivos(datos)
    id_disp = leer("\nID del dispositivo de origen: ")
    fecha = leer("Fecha y hora (AAAA-MM-DD HH:MM): ")
    descriptor = leer("Descriptor del evento: ")
    ok, msg, ev = registro.registrar_evento(datos, id_disp, fecha, descriptor)
    print("\n" + ("OK - " if ok else "ERROR - ") + msg)
    if ok:
        print("  ID del evento: %s (estado: %s)" % (ev["id_evento"], ev["estado_validacion"]))
    pausa()


# ------------------------- F-03 Clasificacion ------------------------------

def menu_registrar_clasificacion(datos):
    limpiar(); titulo("F-03  Registrar clasificacion (ALG-03)")
    pendientes = [e for e in datos["EVENTO"] if e["estado_validacion"] != "valido"]
    print("\nEventos sin clasificar:")
    for e in pendientes:
        print("  [%s] %s - %s" % (e["id_evento"], e["fecha_hora"], e["descriptor"]))
    if not pendientes:
        print("  (no hay eventos pendientes)")
    mostrar_clases(datos)
    mostrar_modelos(datos)
    id_ev = leer("\nID del evento a clasificar: ")
    id_clase = leer("ID de la clase asignada: ")
    id_modelo = leer("ID del modelo utilizado: ")
    confianza = leer("Confianza (0 a 100, admite coma decimal): ")
    latencia = leer("Latencia en ms: ")
    ok, msg, cl = clasificacion.registrar_clasificacion(
        datos, id_ev, id_clase, id_modelo, confianza, latencia)
    print("\n" + ("OK - " if ok else "ERROR - ") + msg)
    pausa()


# ------------------------- F-04 Consultas y reportes -----------------------

def menu_consultas(datos):
    while True:
        limpiar(); titulo("F-04  Consultas y reportes")
        print("""
  1. Consultar eventos por periodo y dispositivo (C-01)
  2. Consultar clasificaciones por clase (C-02)
  3. Reporte por clase R-01 (con opcion de exportar a CSV - M004)
  4. Indicadores (latencia promedio I-01 / total I-02)
  0. Volver
""")
        op = leer("Opcion: ")
        if op == "1":
            _consulta_eventos(datos)
        elif op == "2":
            _consulta_por_clase(datos)
        elif op == "3":
            _reporte_por_clase(datos)
        elif op == "4":
            _indicadores(datos)
        elif op == "0":
            break


def _consulta_eventos(datos):
    limpiar(); titulo("C-01  Eventos por periodo y dispositivo")
    mostrar_dispositivos(datos)
    id_disp = leer("\nID dispositivo (ENTER = todos): ")
    desde = leer_fecha_opcional("Desde (AAAA-MM-DD, ENTER = sin limite): ")
    hasta = leer_fecha_opcional("Hasta (AAAA-MM-DD, ENTER = sin limite): ")
    res = consultas.consultar_eventos(datos, id_disp or None, desde, hasta)
    print("\nResultados: %d evento(s)" % len(res))
    for e in res:
        print("  [%s] %s - disp %s - %s (%s)" % (e["id_evento"], e["fecha_hora"],
              e["id_dispositivo"], e["descriptor"], e["estado_validacion"]))
    pausa()


def _consulta_por_clase(datos):
    limpiar(); titulo("C-02  Clasificaciones por clase")
    mostrar_clases(datos)
    id_clase = leer("\nID de la clase: ")
    res = consultas.consultar_clasificaciones_por_clase(datos, id_clase)
    print("\nResultados: %d clasificacion(es)" % len(res))
    for r in res:
        print("  Evento %s - %s | confianza %s%% | latencia %s ms" %
              (r["id_evento"], r["descriptor"], r["confianza"], r["latencia_ms"]))
    pausa()


def _reporte_por_clase(datos):
    limpiar(); titulo("R-01  Resumen por clase")
    desde = leer_fecha_opcional("Desde (ENTER = sin limite): ")
    hasta = leer_fecha_opcional("Hasta (ENTER = sin limite): ")
    reporte, total = consultas.reporte_por_clase(datos, desde, hasta)
    print("\n%-25s %-8s %-10s" % ("Clase", "Total", "Porcentaje"))
    print("-" * 45)
    for clase, n, pct in reporte:
        print("%-25s %-8s %s%%" % (clase, n, pct))
    print("-" * 45)
    print("%-25s %-8s" % ("TOTAL", total))
    if reporte and leer("\n?Exportar a CSV? (s/n): ").lower() == "s":
        ruta = os.path.join(CARPETA_REPORTES,
                            "Reporte_R-01_por_clase_%s.csv" % datetime.now().strftime("%Y%m%d_%H%M"))
        consultas.exportar_reporte_csv(reporte, ruta)
        print("OK - Reporte exportado en: %s" % ruta)
    pausa()


def _indicadores(datos):
    limpiar(); titulo("Indicadores")
    print("\n  I-01  Latencia promedio: %s ms" % consultas.latencia_promedio(datos))
    print("  I-02  Total de eventos clasificados: %s" %
          consultas.total_eventos_clasificados(datos))
    pausa()


# ------------------------- F-05 Dashboard ----------------------------------

def menu_dashboard(datos):
    limpiar(); titulo("F-05  Dashboard (5 graficos - ALG-05)")
    print("""
  1. Mostrar el dashboard en pantalla
  2. Exportar los 5 graficos como imagenes PNG
  0. Volver
""")
    op = leer("Opcion: ")
    if op == "1":
        print("\nGenerando graficos... (cierre las ventanas para volver)")
        try:
            dashboard.mostrar_dashboard(datos)
        except Exception as e:
            print("No se pudieron mostrar en pantalla (%s)." % e)
            print("Use la opcion 2 para exportarlos como imagenes.")
            pausa()
    elif op == "2":
        rutas = dashboard.exportar_graficos(datos, CARPETA_GRAFICOS)
        print("\nOK - %d graficos exportados en: %s" % (len(rutas), CARPETA_GRAFICOS))
        for r in rutas:
            print("  - " + os.path.basename(r))
        pausa()


# ------------------------- M005 Recuperacion -------------------------------

def menu_recuperar(datos):
    limpiar(); titulo("M005  Recuperar desde el respaldo")
    print("\nEsto reemplaza los datos actuales por la ultima copia de respaldo.")
    if leer("?Confirmar recuperacion? (s/n): ").lower() == "s":
        n = alm.recuperar()
        if n:
            datos.clear()
            datos.update(alm.cargar_todo())
            print("OK - Se recuperaron %d tablas desde el respaldo." % n)
        else:
            print("No existe respaldo para recuperar.")
    pausa()


# ------------------------------ Menu principal (F-01) ----------------------

def main():
    datos = alm.cargar_todo()
    while True:
        limpiar()
        titulo("EdgeClasif v2.0 - Gestor de eventos clasificados en el borde")
        print("""
  F-02   1. Registrar dispositivo
  F-02   2. Registrar evento
  F-03   3. Registrar clasificacion
  F-04   4. Consultas y reportes
  F-05   5. Dashboard (5 graficos)
  M005   6. Recuperar desde respaldo
         0. Salir (guarda y respalda)
""")
        op = leer("Opcion: ")
        if op == "1":
            menu_registrar_dispositivo(datos)
        elif op == "2":
            menu_registrar_evento(datos)
        elif op == "3":
            menu_registrar_clasificacion(datos)
        elif op == "4":
            menu_consultas(datos)
        elif op == "5":
            menu_dashboard(datos)
        elif op == "6":
            menu_recuperar(datos)
        elif op == "0":
            alm.guardar_todo(datos)        # conservar la informacion (RNF-04)
            n = alm.respaldar()            # M005 - respaldo automatico al cerrar
            print("\nDatos guardados. Respaldo generado (%d tablas)." % n)
            print("Hasta luego.")
            break
        else:
            print("Opcion no valida.")
            pausa()


if __name__ == "__main__":
    main()
