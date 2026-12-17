"""
Modulo de almacenamiento de EdgeClasif.

Maneja las cinco tablas del sistema en archivos CSV (almacenamiento local),
asi como el respaldo automatico al cerrar y la recuperacion (intervencion M005
del Manual de Mantenimiento).

Tablas: DISPOSITIVO, EVENTO, MODELO, CLASE, CLASIFICACION.
"""

import csv
import os
import shutil

# Rutas base (relativas a la carpeta del proyecto)
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARPETA_DATOS = os.path.join(BASE, "datos")
CARPETA_RESPALDO = os.path.join(BASE, "respaldo")

# Nombre de cada tabla y sus columnas (segun el Manual de Analisis y Diseno)
TABLAS = {
    "DISPOSITIVO": ["id_dispositivo", "nombre", "tipo", "ubicacion", "estado"],
    "EVENTO": ["id_evento", "id_dispositivo", "fecha_hora", "descriptor",
               "estado_validacion"],
    "MODELO": ["id_modelo", "nombre", "version", "tecnica_optim", "exactitud"],
    "CLASE": ["id_clase", "nombre_clase", "descripcion"],
    "CLASIFICACION": ["id_clasificacion", "id_evento", "id_clase", "id_modelo",
                      "confianza", "latencia_ms", "fecha_hora_proceso"],
}


def _ruta(nombre):
    return os.path.join(CARPETA_DATOS, nombre + ".csv")


def cargar_tabla(nombre):
    """Lee una tabla CSV y devuelve una lista de diccionarios."""
    ruta = _ruta(nombre)
    if not os.path.exists(ruta):
        return []
    with open(ruta, "r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def guardar_tabla(nombre, filas):
    """Guarda una lista de diccionarios en el CSV de la tabla."""
    os.makedirs(CARPETA_DATOS, exist_ok=True)
    columnas = TABLAS[nombre]
    with open(_ruta(nombre), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=columnas)
        w.writeheader()
        for fila in filas:
            w.writerow({c: fila.get(c, "") for c in columnas})


def cargar_todo():
    """Devuelve un diccionario con las cinco tablas cargadas."""
    return {nombre: cargar_tabla(nombre) for nombre in TABLAS}


def guardar_todo(datos):
    """Guarda las cinco tablas en disco."""
    for nombre, filas in datos.items():
        guardar_tabla(nombre, filas)


def siguiente_id(filas, campo):
    """Calcula el siguiente identificador autoincremental de una tabla."""
    maximo = 0
    for fila in filas:
        try:
            valor = int(fila.get(campo, 0))
            if valor > maximo:
                maximo = valor
        except (ValueError, TypeError):
            pass
    return maximo + 1


# ---------------------------------------------------------------------------
# M005 - Respaldo automatico y recuperacion (Manual de Mantenimiento)
# ---------------------------------------------------------------------------

def respaldar():
    """Copia las cinco tablas a la carpeta de respaldo (se llama al cerrar)."""
    os.makedirs(CARPETA_RESPALDO, exist_ok=True)
    copiadas = 0
    for nombre in TABLAS:
        origen = _ruta(nombre)
        if os.path.exists(origen):
            shutil.copy2(origen, os.path.join(CARPETA_RESPALDO, nombre + ".csv"))
            copiadas += 1
    return copiadas


def recuperar():
    """Restaura las cinco tablas desde la ultima copia de respaldo."""
    if not os.path.isdir(CARPETA_RESPALDO):
        return 0
    os.makedirs(CARPETA_DATOS, exist_ok=True)
    restauradas = 0
    for nombre in TABLAS:
        copia = os.path.join(CARPETA_RESPALDO, nombre + ".csv")
        if os.path.exists(copia):
            shutil.copy2(copia, _ruta(nombre))
            restauradas += 1
    return restauradas
