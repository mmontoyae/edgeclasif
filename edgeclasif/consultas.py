"""
Componente F-04: Consultas y reportes.

Implementa:
 - ALG-04 (Consultar registros) con la optimizacion M002: primero filtra por
   dispositivo y ordena por fecha, reduciendo las comparaciones.
 - Consultas C-01 (eventos por periodo y dispositivo) y C-02 (clasificaciones
   por clase).
 - Reporte R-01 (resumen por clase) y su exportacion a CSV (intervencion M004).
 - Indicadores I-01 (latencia promedio) e I-02 (total de eventos clasificados).
"""

import csv
import os
from datetime import datetime


def _fecha(texto):
    for formato in ["%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"]:
        try:
            return datetime.strptime(str(texto).strip(), formato)
        except ValueError:
            continue
    return None


def _en_periodo(fecha_hora, desde, hasta):
    f = _fecha(fecha_hora)
    if f is None:
        return False
    if desde and f < desde:
        return False
    if hasta and f > hasta:
        return False
    return True


# ---------------------------------------------------------------------------
# C-01 / ALG-04 (con optimizacion M002)
# ---------------------------------------------------------------------------

def consultar_eventos(datos, id_dispositivo=None, desde=None, hasta=None):
    """
    Consulta eventos por periodo y dispositivo.
    M002: se filtra primero por dispositivo y se ordena por fecha antes de
    recorrer, en lugar de evaluar todas las condiciones sobre cada registro.
    'desde' y 'hasta' son objetos datetime o None.
    """
    eventos = datos["EVENTO"]

    # 1) Filtrar por dispositivo primero (reduce el conjunto)
    if id_dispositivo:
        candidatos = [e for e in eventos
                      if e["id_dispositivo"] == str(id_dispositivo)]
    else:
        candidatos = list(eventos)

    # 2) Ordenar por fecha
    candidatos.sort(key=lambda e: _fecha(e["fecha_hora"]) or datetime.min)

    # 3) Filtrar por periodo
    resultado = [e for e in candidatos if _en_periodo(e["fecha_hora"], desde, hasta)]
    return resultado


# ---------------------------------------------------------------------------
# C-02 - Clasificaciones por clase
# ---------------------------------------------------------------------------

def consultar_clasificaciones_por_clase(datos, id_clase):
    """Devuelve las clasificaciones de una clase, con datos del evento asociado."""
    salida = []
    for c in datos["CLASIFICACION"]:
        if c["id_clase"] == str(id_clase):
            evento = next((e for e in datos["EVENTO"]
                           if e["id_evento"] == c["id_evento"]), {})
            salida.append({
                "id_evento": c["id_evento"],
                "descriptor": evento.get("descriptor", ""),
                "confianza": c["confianza"],
                "latencia_ms": c["latencia_ms"],
            })
    return salida


# ---------------------------------------------------------------------------
# R-01 - Resumen por clase  +  M004 (exportar a CSV)
# ---------------------------------------------------------------------------

def reporte_por_clase(datos, desde=None, hasta=None):
    """
    Genera el resumen por clase: (nombre_clase, total, porcentaje).
    Solo cuenta clasificaciones cuyo evento esta dentro del periodo.
    """
    eventos_periodo = {e["id_evento"] for e in datos["EVENTO"]
                       if _en_periodo(e["fecha_hora"], desde, hasta)}
    nombres = {c["id_clase"]: c["nombre_clase"] for c in datos["CLASE"]}

    conteo = {}
    total = 0
    for c in datos["CLASIFICACION"]:
        if c["id_evento"] in eventos_periodo:
            clase = nombres.get(c["id_clase"], c["id_clase"])
            conteo[clase] = conteo.get(clase, 0) + 1
            total += 1

    reporte = []
    for clase, n in sorted(conteo.items(), key=lambda x: -x[1]):
        porcentaje = round(100 * n / total, 2) if total else 0
        reporte.append([clase, n, porcentaje])
    return reporte, total


def exportar_reporte_csv(reporte, ruta):
    """M004: guarda el Reporte R-01 en un archivo CSV (clase, total, porcentaje)."""
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["clase", "total", "porcentaje"])
        w.writerows(reporte)
    return ruta


# ---------------------------------------------------------------------------
# Indicadores
# ---------------------------------------------------------------------------

def latencia_promedio(datos):
    """I-01: promedio de la latencia de las clasificaciones."""
    valores = []
    for c in datos["CLASIFICACION"]:
        try:
            valores.append(float(c["latencia_ms"]))
        except (ValueError, TypeError):
            pass
    return round(sum(valores) / len(valores), 2) if valores else 0


def total_eventos_clasificados(datos):
    """I-02: cantidad total de clasificaciones registradas."""
    return len(datos["CLASIFICACION"])
